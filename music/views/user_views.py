from django.shortcuts import redirect, render

from music.models import UserProfile
from music.services.library_service import get_or_create_default_library

from ._helpers import get_music_user


def home(request):
    if request.user.is_authenticated:
        return redirect('/browse/')
    return render(request, 'home.html')


def onboarding_view(request):
    if not request.user.is_authenticated:
        return redirect('/accounts/google/login/')

    if hasattr(request.user, 'profile'):
        profile = request.user.profile
        return redirect('/generation/' if profile.is_creator() else '/browse/')

    if request.method == 'POST':
        role_input = (request.POST.get('role') or '').strip().upper()
        role = UserProfile.CREATOR if role_input == 'CREATOR' else UserProfile.LISTENER

        UserProfile.objects.create(user=request.user, role=role)

        music_user = get_music_user(request.user)
        get_or_create_default_library(music_user)

        return redirect('/generation/' if role == UserProfile.CREATOR else '/browse/')

    return render(request, 'user/onboarding.html')
