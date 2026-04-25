from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from music.services.browse_service import get_public_songs


@login_required
def browse(request):
    query = (request.GET.get('q') or '').strip()
    songs = list(get_public_songs(query))
    songs_json = [
        {
            'id': s.id,
            'song_id': str(s.song_id),
            'title': s.title,
            'creator_name': s.user.display_name,
            'audio_url': s.audio_url or '',
            'image_url': s.image_url or '',
            'duration_sec': s.duration_sec,
        }
        for s in songs
    ]
    return render(request, 'browse/index.html', {
        'songs': songs,
        'songs_json': songs_json,
        'query': query,
    })
