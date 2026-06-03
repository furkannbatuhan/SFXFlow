import json
import uuid
from collections import defaultdict

from django.contrib import messages
from django.db.models import Count, Prefetch
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from library.models import Folder, AudioFile
from feedback.models import Comment, ContactMessage


def home_view(request):
    return render(request, 'index.html')


_superuser_required = user_passes_test(lambda u: u.is_active and u.is_superuser, login_url='/dashboard/')


@_superuser_required
def custom_admin_dashboard(request):
    users = User.objects.all().order_by('-date_joined')
    admin_count   = users.filter(is_superuser=True).count()
    regular_count = users.count() - admin_count
    deleted_logs  = (
        Comment.objects
        .filter(is_deleted=True)
        .select_related('user', 'deleted_by', 'audio_file')
        .order_by('-deleted_at')
    )
    contact_messages = ContactMessage.objects.select_related('sender').order_by('-created_at')
    return render(request, 'admin_dashboard.html', {
        'users':            users,
        'admin_count':      admin_count,
        'regular_count':    regular_count,
        'deleted_logs':     deleted_logs,
        'contact_messages': contact_messages,
    })


@_superuser_required
@require_POST
def toggle_user_role(request, user_id):
    try:
        target_user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Kullanıcı bulunamadı.'}, status=404)
    if target_user == request.user:
        return JsonResponse({'status': 'error', 'message': 'Kendi yetkilerinizi değiştiremezsiniz.'}, status=403)
    target_user.is_superuser = not target_user.is_superuser
    target_user.is_staff = target_user.is_superuser
    target_user.save(update_fields=['is_superuser', 'is_staff'])
    return JsonResponse({'status': 'success', 'is_superuser': target_user.is_superuser})


def contact_view(request):
    if request.user.is_superuser:
        return redirect(reverse('admin_panel'))
    submitted = request.GET.get('sent') == '1'
    return render(request, 'contact.html', {'submitted': submitted})


@login_required
@require_POST
def submit_contact_view(request):
    fullname = request.POST.get('fullname', '').strip()
    subject  = request.POST.get('subject', '').strip()
    message  = request.POST.get('message', '').strip()

    if not fullname or not subject or not message:
        return redirect(reverse('accounts:contact'))

    combined_text = f"Ad Soyad: {fullname}\n\nKonu: {subject}\n\nMesaj: {message}"
    ContactMessage.objects.create(sender=request.user, combined_text=combined_text)
    return redirect(reverse('accounts:contact') + '?sent=1')


@_superuser_required
@require_POST
def delete_contact_message_view(request):
    msg_id = request.POST.get('message_id', '').strip()
    try:
        msg = ContactMessage.objects.get(pk=int(msg_id))
    except (ContactMessage.DoesNotExist, ValueError, TypeError):
        return JsonResponse({'status': 'error', 'message': 'Mesaj bulunamadı.'}, status=404)
    msg.delete()
    return JsonResponse({'status': 'success'})


def dashboard_view(request):
    # --- Folder tree (2 queries, handles any depth) ---
    all_folders = list(Folder.objects.order_by('name'))

    # Direct file count per folder id
    direct_counts = dict(
        AudioFile.objects.values('folder_id')
        .annotate(c=Count('id'))
        .values_list('folder_id', 'c')
    )

    # Map parent_id → list of child folders
    children_map = defaultdict(list)
    for folder in all_folders:
        children_map[folder.parent_id].append(folder)

    # Recursively compute total_file_count and attach as instance attribute.
    # cached_property is a non-data descriptor so the instance attr takes precedence.
    def compute_total(folder_id):
        total = direct_counts.get(folder_id, 0)
        for child in children_map[folder_id]:
            total += compute_total(child.id)
        return total

    for folder in all_folders:
        folder.total_file_count = compute_total(folder.id)

    # Flatten the full tree into [{folder, depth}, ...] for the template
    def flatten(parent_id=None, depth=0):
        result = []
        for folder in children_map[parent_id]:
            result.append({'folder': folder, 'depth': depth})
            result.extend(flatten(folder.id, depth + 1))
        return result

    folder_tree = flatten()

    # --- Folder filter from query param ---
    selected_folder = None
    folder_id_param = request.GET.get('folder')
    if folder_id_param:
        try:
            fid = int(folder_id_param)
            selected_folder = next((f for f in all_folders if f.id == fid), None)
        except ValueError:
            pass

    # --- Kanban QuerySets — prefetch comments to avoid N+1 ---
    audio_qs = AudioFile.objects.select_related(
        'folder',
        'folder__parent',
        'folder__parent__parent',
        'folder__parent__parent__parent',
    ).prefetch_related(
        Prefetch(
            'comments',
            queryset=Comment.objects.select_related('user').filter(is_deleted=False).order_by('created_at'),
        )
    )

    if selected_folder is not None:
        def get_descendant_ids(folder_id):
            ids = [folder_id]
            for child in children_map[folder_id]:
                ids.extend(get_descendant_ids(child.id))
            return ids
        audio_qs = audio_qs.filter(folder_id__in=get_descendant_ids(selected_folder.id))

    incelenecek = audio_qs.filter(status='incelenecek')
    revize = audio_qs.filter(status='revize')
    tamamlandi = audio_qs.filter(status='tamamlandi')

    context = {
        'folder_tree': folder_tree,
        'incelenecek': incelenecek,
        'revize': revize,
        'tamamlandi': tamamlandi,
        'total_files': sum(direct_counts.values()),
        'selected_folder': selected_folder,
    }
    return render(request, 'dashboard.html', context)


@login_required
@require_POST
def create_folder_view(request):
    name = request.POST.get('name', '').strip()
    parent_id = request.POST.get('parent_folder_id', '').strip()

    if not name:
        return redirect(request.META.get('HTTP_REFERER', reverse('dashboard')))

    parent = None
    if parent_id:
        try:
            parent = Folder.objects.get(pk=int(parent_id))
        except (Folder.DoesNotExist, ValueError):
            pass

    Folder.objects.create(name=name, owner=request.user, parent=parent)

    redirect_url = reverse('dashboard')
    if parent:
        redirect_url += f'?folder={parent.id}'
    return redirect(redirect_url)


@login_required
@require_POST
def upload_audio_view(request):
    title = request.POST.get('title', '').strip()
    folder_id = request.POST.get('folder_id', '').strip()
    audio_file = request.FILES.get('audio_file')

    # Build the redirect target up front so every exit uses it consistently
    redirect_url = reverse('dashboard')
    if folder_id:
        redirect_url += f'?folder={folder_id}'

    # A folder is required — AudioFile.folder is a non-nullable FK
    if not folder_id:
        messages.error(request, "Ses dosyası yüklemek için lütfen önce bir klasör seçin.")
        return redirect(redirect_url)

    if not title or not audio_file:
        messages.error(request, "Lütfen başlık ve ses dosyası alanlarını doldurun.")
        return redirect(redirect_url)

    # Backend extension validation (cannot rely on frontend accept= alone)
    ext = audio_file.name.rsplit('.', 1)[-1].lower() if '.' in audio_file.name else ''
    if ext not in ('mp3', 'wav'):
        messages.error(request, "İşleminiz iptal edilmiştir. Lütfen sadece mp3 ve waw uzantılı dosyalar yükleyin !")
        return redirect(redirect_url)

    try:
        folder = Folder.objects.get(pk=int(folder_id))
    except (Folder.DoesNotExist, ValueError):
        messages.error(request, "Geçersiz klasör.")
        return redirect(reverse('dashboard'))

    AudioFile.objects.create(
        title=title,
        file=audio_file,
        folder=folder,
        status='incelenecek',
    )
    return redirect(redirect_url)


_TR_MONTHS = {
    1:'Ocak', 2:'Şubat', 3:'Mart', 4:'Nisan', 5:'Mayıs', 6:'Haziran',
    7:'Temmuz', 8:'Ağustos', 9:'Eylül', 10:'Ekim', 11:'Kasım', 12:'Aralık',
}


@login_required
@require_POST
def post_comment_view(request):
    audio_id   = request.POST.get('audio_id', '').strip()
    text       = request.POST.get('text', '').strip()
    voice_note = request.FILES.get('voice_note')

    if not audio_id or (not text and not voice_note):
        return JsonResponse({'ok': False, 'error': 'İçerik gerekli'}, status=400)

    try:
        audio = AudioFile.objects.get(pk=int(audio_id))
        comment = Comment.objects.create(
            audio_file=audio,
            user=request.user,
            text=text,
            voice_note=voice_note,
            comment_type=Comment.TYPE_VOICE if voice_note else Comment.TYPE_TEXT,
        )
    except (AudioFile.DoesNotExist, ValueError):
        return JsonResponse({'ok': False, 'error': 'Geçersiz ses dosyası'}, status=400)
    except Exception as exc:
        return JsonResponse({'ok': False, 'error': str(exc)}, status=500)

    dt = comment.created_at
    return JsonResponse({
        'ok':         True,
        'comment_id': comment.pk,
        'author':     request.user.first_name or request.user.username,
        'initial':    (request.user.first_name or request.user.username)[0].upper(),
        'created_at': f"{dt.day} {_TR_MONTHS[dt.month]} {dt.year} Saat : {dt.strftime('%H.%M')}",
        'text':       text,
        'voice_url':  comment.voice_note.url if comment.voice_note else None,
    })


@login_required
@require_POST
def delete_comment_view(request):
    comment_id = request.POST.get('comment_id', '').strip()
    try:
        comment = Comment.objects.get(pk=int(comment_id), is_deleted=False)
    except (Comment.DoesNotExist, ValueError, TypeError):
        return JsonResponse({'status': 'error', 'message': 'Yorum bulunamadı veya yetkiniz yok.'}, status=403)
    if comment.user != request.user and not request.user.is_superuser:
        return JsonResponse({'status': 'error', 'message': 'Bu yorumu silme yetkiniz yok.'}, status=403)
    comment.is_deleted = True
    comment.deleted_by = request.user
    comment.deleted_at = timezone.now()
    comment.save(update_fields=['is_deleted', 'deleted_by', 'deleted_at'])
    return JsonResponse({'status': 'success'})


@_superuser_required
@require_POST
def empty_trash(request):
    comments = list(Comment.objects.filter(is_deleted=True))
    count = len(comments)
    for comment in comments:
        if comment.voice_note:
            try:
                comment.voice_note.delete(save=False)
            except Exception:
                pass
    Comment.objects.filter(is_deleted=True).delete()
    return JsonResponse({'status': 'success', 'count': count})


def register_view(request):
    if request.method == 'POST':
        first_name = request.POST.get('fullname', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        if User.objects.filter(email=email).exists():
            return render(request, 'register.html', {'error': 'Bu e-posta adresi zaten kayıtlı.'})

        username = f"{email.split('@')[0]}_{uuid.uuid4().hex[:8]}"
        User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            is_active=False,
        )
        return redirect('accounts:login')

    return render(request, 'register.html')


def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return render(request, 'login.html', {'error': 'Bu e-posta adresiyle kayıtlı hesap bulunamadı.'})

        if not user.is_active:
            return render(request, 'login.html', {'error': 'Hesabınız henüz admin onayı bekliyor.'})

        auth_user = authenticate(request, username=user.username, password=password)
        if auth_user is None:
            return render(request, 'login.html', {'error': 'Hatalı şifre.'})

        login(request, auth_user)
        return redirect('/dashboard/')

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('accounts:login')


@login_required
@require_POST
def update_audio_status(request):
    try:
        data = json.loads(request.body)
        audio_id = data['audio_id']
        new_status = data['status']
    except (json.JSONDecodeError, KeyError, TypeError):
        return JsonResponse({'error': 'Invalid request'}, status=400)

    valid_statuses = {choice[0] for choice in AudioFile.STATUS_CHOICES}
    if new_status not in valid_statuses:
        return JsonResponse({'error': 'Invalid status'}, status=400)

    try:
        audio = AudioFile.objects.get(pk=audio_id)
    except AudioFile.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    audio.status = new_status
    audio.save(update_fields=['status'])
    return JsonResponse({'ok': True})
