from .user_views import home, onboarding_view
from .generation_views import (
    generation_home,
    create_song,
    get_song_status,
    suno_callback,
)
from .browse_views import browse
from .manager_views import (
    manager_home,
    list_my_songs,
    list_libraries,
    create_library,
    library_detail,
    delete_library,
    add_song_to_library,
    remove_song_from_library,
    toggle_song_visibility,
    update_song_duration,
)

__all__ = [
    'home',
    'onboarding_view',
    'generation_home',
    'create_song',
    'get_song_status',
    'suno_callback',
    'browse',
    'manager_home',
    'list_my_songs',
    'list_libraries',
    'create_library',
    'library_detail',
    'delete_library',
    'add_song_to_library',
    'remove_song_from_library',
    'toggle_song_visibility',
    'update_song_duration',
]
