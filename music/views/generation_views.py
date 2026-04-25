import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from music.models import Song, GenStatus
from music.services.generation_service import generate_song
from music.strategies.exceptions import SunoOfflineError, SunoInsufficientCreditsError

from ._helpers import get_music_user, creator_required


def _song_payload(song: Song) -> dict:
    return {
        'id': song.id,
        'song_id': str(song.song_id),
        'title': song.title,
        'creator_name': song.user.display_name,
        'audio_url': song.audio_url or '',
        'image_url': song.image_url or '',
        'duration_sec': song.duration_sec,
        'status': song.status,
        'task_id': song.task_id or '',
        'is_public': song.is_public,
    }


@login_required
@creator_required
def generation_home(request):
    return render(request, 'generation/index.html')


@login_required
@creator_required
@require_http_methods(['POST'])
def create_song(request):
    music_user = get_music_user(request.user)

    title = (request.POST.get('title') or '').strip()
    occasion = (request.POST.get('occasion') or '').strip()
    mood = (request.POST.get('mood') or '').strip()
    voice_style = (request.POST.get('voice_style') or '').strip()
    description = (request.POST.get('description') or '').strip()
    is_public_raw = (request.POST.get('is_public') or 'true').strip().lower()
    is_public = is_public_raw in ('true', '1', 'yes', 'on')
    force_mock = (request.POST.get('force_mock') or '').strip().lower() in ('true', '1', 'yes', 'on')

    try:
        duration = int(request.POST.get('duration') or 60)
    except (TypeError, ValueError):
        duration = 60
    duration = max(10, min(duration, 300))

    if not description:
        return JsonResponse({'error': 'Description is required.'}, status=400)
    if not title:
        title = 'Untitled Song'

    data = {
        'user': music_user,
        'title': title,
        'occasion': occasion,
        'mood': mood,
        'voice_style': voice_style,
        'description': description,
        'is_public': is_public,
        'duration': duration,
    }

    try:
        song = generate_song(data, use_mock=force_mock)
    except SunoOfflineError:
        return JsonResponse({
            'status': 'suno_offline',
            'message': 'Suno API is offline. You can retry or use Mock mode.',
        }, status=200)
    except SunoInsufficientCreditsError:
        return JsonResponse({
            'status': 'suno_no_credits',
            'message': 'Suno credits exhausted. You can use Mock mode instead.',
        }, status=200)
    except Exception as e:  # noqa: BLE001
        return JsonResponse({
            'status': 'suno_error',
            'message': f'Generation failed: {e}',
        }, status=200)

    payload = _song_payload(song)
    payload['message'] = 'Song generation started.' \
        if song.status in (GenStatus.QUEUED, GenStatus.GENERATING) \
        else 'Song generated successfully.'
    return JsonResponse(payload, status=200)


@login_required
def get_song_status(request, song_id: int):
    song = get_object_or_404(Song, pk=song_id)
    return JsonResponse(_song_payload(song))


@csrf_exempt
@require_http_methods(['POST'])
def suno_callback(request):
    try:
        body = json.loads(request.body.decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({'error': 'Invalid JSON body.'}, status=400)

    data = body.get('data') or body
    task_id = data.get('task_id') or data.get('taskId') or body.get('task_id') or body.get('taskId')
    if not task_id:
        return JsonResponse({'error': 'Missing task_id.'}, status=400)

    try:
        song = Song.objects.get(task_id=task_id)
    except Song.DoesNotExist:
        return JsonResponse({'error': 'Song for task not found.'}, status=404)

    audio_url = None
    image_url = None
    duration = None

    resp_obj = data.get('response') if isinstance(data, dict) else None
    if isinstance(resp_obj, dict):
        suno_data = resp_obj.get('sunoData') or []
        if isinstance(suno_data, list) and suno_data:
            first = suno_data[0] or {}
            audio_url = first.get('audioUrl') or first.get('audio_url')
            image_url = first.get('imageUrl') or first.get('image_url')
            duration = first.get('duration') or first.get('audio_duration')

    if not audio_url:
        clips = (data.get('data') if isinstance(data, dict) else None) or []
        if isinstance(clips, list) and clips:
            first = clips[0] or {}
            audio_url = first.get('audio_url') or first.get('audioUrl')
            image_url = image_url or first.get('image_url') or first.get('imageUrl')
            duration = duration or first.get('duration') or first.get('audio_duration')

    if audio_url:
        song.audio_url = audio_url
    if image_url:
        song.image_url = image_url

    # Reconcile actual vs requested duration: keep the user's choice if it's
    # within the ±5s tolerance, otherwise record the actual length.
    if duration is not None:
        try:
            actual_int = int(float(duration))
        except (TypeError, ValueError):
            actual_int = None
        if actual_int and actual_int > 0:
            requested = song.duration_sec or 0
            if requested and abs(actual_int - requested) <= 5:
                song.duration_sec = requested
            else:
                song.duration_sec = actual_int

    if audio_url:
        song.status = GenStatus.SUCCESS
    song.save()

    try:
        gr = song.generation_request
        if gr is not None:
            gr.status = song.status
            gr.save()
    except Exception:
        pass

    return JsonResponse({'message': 'ok'})
