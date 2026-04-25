from music.models import Song, GenStatus


def get_public_songs(query: str = ''):
    """Return successful public songs, optionally filtered by title."""
    qs = Song.objects.filter(is_public=True, status=GenStatus.SUCCESS)
    if query:
        qs = qs.filter(title__icontains=query)
    return qs.select_related('user').order_by('-created_at')
