from functools import wraps

from django.http import JsonResponse
from django.shortcuts import render

from music.models import User as MusicUser


def get_music_user(django_user):
    """Get-or-create the `music.models.User` that mirrors a Django auth user."""
    lookup_user_id = str(django_user.id)
    display_name = (
        django_user.get_full_name()
        or django_user.username
        or (django_user.email.split('@')[0] if django_user.email else 'User')
    )
    email = django_user.email or f"user{django_user.id}@local.invalid"

    user = (
        MusicUser.objects.filter(user_id=lookup_user_id).first()
        or (MusicUser.objects.filter(email=email).first() if email else None)
    )
    if user is not None:
        updated = False
        if user.user_id != lookup_user_id:
            user.user_id = lookup_user_id
            updated = True
        if email and user.email != email:
            user.email = email
            updated = True
        if display_name and user.display_name != display_name:
            user.display_name = display_name
            updated = True
        if updated:
            user.save()
        return user

    return MusicUser.objects.create(
        user_id=lookup_user_id,
        email=email,
        display_name=display_name,
    )


def creator_required(view_func):
    """Gate a view to users whose UserProfile.role == CREATOR."""

    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        user = request.user
        if not user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
                    request.content_type == 'application/json':
                return JsonResponse({'error': 'Authentication required.'}, status=401)
            return render(request, 'errors/not_creator.html', status=403)

        if not hasattr(user, 'profile') or not user.profile.is_creator():
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
                    request.content_type == 'application/json':
                return JsonResponse({'error': 'Creator role required.'}, status=403)
            return render(request, 'errors/not_creator.html', status=403)

        return view_func(request, *args, **kwargs)

    return _wrapped
