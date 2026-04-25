from music.models import Song, Library


def get_user_songs(music_user):
    """Return all songs owned by a music.models.User, newest first."""
    return Song.objects.filter(user=music_user).order_by('-created_at')


def get_library_songs(library: Library):
    """Return all songs belonging to a Library (M2M membership)."""
    return library.songs.all().order_by('-created_at')


def create_library(music_user, name: str) -> Library:
    """Create a new named Library owned by the given music.models.User."""
    return Library.objects.create(user=music_user, name=name or 'My Library')


def get_or_create_default_library(music_user) -> Library:
    """Return the user's first library, creating one if none exists."""
    library = Library.objects.filter(user=music_user).order_by('created_at').first()
    if library is None:
        library = create_library(music_user, 'My Library')
    return library
