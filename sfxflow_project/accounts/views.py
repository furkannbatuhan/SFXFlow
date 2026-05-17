import json
import uuid
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from library.models import Folder, AudioFile


def home_view(request):
    return render(request, 'index.html')


def contact_view(request):
    return render(request, 'contact.html')


@login_required
def dashboard_view(request):
    root_folders = Folder.objects.filter(parent=None).prefetch_related('subfolders', 'files')
    audio_files = AudioFile.objects.select_related('folder')
    incelenecek = audio_files.filter(status='incelenecek')
    revize = audio_files.filter(status='revize')
    tamamlandi = audio_files.filter(status='tamamlandi')
    context = {
        'root_folders': root_folders,
        'incelenecek': incelenecek,
        'revize': revize,
        'tamamlandi': tamamlandi,
        'total_files': audio_files.count(),
    }
    return render(request, 'dashboard.html', context)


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
