import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from django.views.decorators.http import require_http_methods

from music.models import Song, Library
from music.services.library_service import (
    get_user_songs,
    get_library_songs,
    create_library as svc_create_library,
)

from ._helpers import get_music_user


def _song_json(song: Song) -> dict:
    return {
        'id': song.id,
        'song_id': str(song.song_id),
        'title': song.title,
        'creator_name': song.user.display_name,
        'audio_url': song.audio_url or '',
        'image_url': song.image_url or '',
        'duration_sec': song.duration_sec,
        'status': song.status,
        'is_public': song.is_public,
        'created_at': song.created_at.isoformat() if song.created_at else None,
    }


def _library_json(library: Library, include_songs: bool = False) -> dict:
    payload = {
        'id': library.id,
        'library_id': str(library.library_id),
        'name': library.name,
        'song_count': library.songs.count(),
    }
    if include_songs:
        payload['songs'] = [_song_json(s) for s in library.songs.all().order_by('-created_at')]
    return payload


def _parse_json_body(request) -> dict:
    try:
        return json.loads((request.body or b'').decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        return {}


@login_required
def manager_home(request):
    return render(request, 'manager/index.html')


@login_required
@require_http_methods(['GET'])
def list_my_songs(request):
    music_user = get_music_user(request.user)
    songs = get_user_songs(music_user)
    return JsonResponse({'songs': [_song_json(s) for s in songs]})


@login_required
@require_http_methods(['GET'])
def list_libraries(request):
    music_user = get_music_user(request.user)
    libraries = Library.objects.filter(user=music_user).order_by('-created_at')
    return JsonResponse({
        'libraries': [_library_json(lib, include_songs=True) for lib in libraries],
    })


@login_required
@require_http_methods(['POST'])
def create_library(request):
    music_user = get_music_user(request.user)
    data = _parse_json_body(request)
    name = (data.get('name') or '').strip()
    if not name:
        return JsonResponse({'error': 'Library name is required.'}, status=400)
    library = svc_create_library(music_user, name)
    return JsonResponse({'library': _library_json(library, include_songs=True)}, status=201)


@login_required
@require_http_methods(['GET'])
def library_detail(request, library_id: int):
    music_user = get_music_user(request.user)
    library = get_object_or_404(Library, pk=library_id, user=music_user)
    return JsonResponse({
        'library': _library_json(library, include_songs=True),
        'songs': [_song_json(s) for s in get_library_songs(library)],
    })


@login_required
@require_http_methods(['POST'])
def delete_library(request, library_id: int):
    music_user = get_music_user(request.user)
    library = get_object_or_404(Library, pk=library_id, user=music_user)
    library.delete()
    return JsonResponse({'message': 'Library deleted.'})


@login_required
@require_http_methods(['POST'])
def add_song_to_library(request, library_id: int, song_id: int):
    music_user = get_music_user(request.user)
    library = get_object_or_404(Library, pk=library_id, user=music_user)
    song = get_object_or_404(Song, pk=song_id)
    library.songs.add(song)
    return JsonResponse({
        'message': 'Song added.',
        'library': _library_json(library, include_songs=True),
    })


@login_required
@require_http_methods(['POST'])
def remove_song_from_library(request, library_id: int, song_id: int):
    music_user = get_music_user(request.user)
    library = get_object_or_404(Library, pk=library_id, user=music_user)
    song = get_object_or_404(Song, pk=song_id)
    library.songs.remove(song)
    return JsonResponse({
        'message': 'Song removed.',
        'library': _library_json(library, include_songs=True),
    })


@login_required
@require_http_methods(['POST'])
def toggle_song_visibility(request, song_id: int):
    music_user = get_music_user(request.user)
    song = get_object_or_404(Song, pk=song_id)
    if song.user_id != music_user.id:
        return JsonResponse({'error': 'Not your song.'}, status=403)
    song.is_public = not song.is_public
    song.save(update_fields=['is_public'])
    return JsonResponse({'song': _song_json(song)})


@login_required
@require_http_methods(['POST'])
def update_song_duration(request, song_id: int):
    data = _parse_json_body(request)
    try:
        duration = int(data.get('duration', 0))
    except (TypeError, ValueError):
        return JsonResponse({'error': 'Invalid duration.'}, status=400)

    if not (0 < duration <= 3600):
        return JsonResponse({'error': 'Duration out of range.'}, status=400)

    song = get_object_or_404(Song, pk=song_id)
    song.duration_sec = duration
    song.save(update_fields=['duration_sec'])
    return JsonResponse({'song': _song_json(song)})
