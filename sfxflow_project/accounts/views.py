import json
import uuid
from collections import defaultdict

from django.contrib import messages
from django.db.models import Count, Prefetch
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from library.models import Folder, AudioFile
from feedback.models import Comment


def home_view(request):
    return render(request, 'index.html')


def contact_view(request):
    return render(request, 'contact.html')


@login_required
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
    audio_qs = AudioFile.objects.select_related('folder').prefetch_related(
        Prefetch(
            'comments',
            queryset=Comment.objects.select_related('user').order_by('created_at'),
        )
    )

    if selected_folder is not None:
        audio_qs = audio_qs.filter(folder_id=selected_folder.id)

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
        )
    except (AudioFile.DoesNotExist, ValueError):
        return JsonResponse({'ok': False, 'error': 'Geçersiz ses dosyası'}, status=400)
    except Exception as exc:
        return JsonResponse({'ok': False, 'error': str(exc)}, status=500)

    dt = comment.created_at
    return JsonResponse({
        'ok': True,
        'author':     request.user.first_name or request.user.username,
        'initial':    (request.user.first_name or request.user.username)[0].upper(),
        'created_at': f"{dt.day} {_TR_MONTHS[dt.month]} {dt.year} Saat : {dt.strftime('%H.%M')}",
        'text':       text,
        'voice_url':  comment.voice_note.url if comment.voice_note else None,
    })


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
