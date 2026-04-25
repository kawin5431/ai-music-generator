from django.urls import path

from .views import (
    home,
    onboarding_view,
    generation_home,
    create_song,
    get_song_status,
    suno_callback,
    browse,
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

urlpatterns = [
    path('', home, name='home'),

    path('user/onboarding/', onboarding_view, name='onboarding'),

    path('generation/', generation_home, name='generation_home'),
    path('generation/create/', create_song, name='generation_create'),
    path('generation/status/<int:song_id>/', get_song_status, name='generation_status'),
    path('generation/suno/callback/', suno_callback, name='generation_suno_callback'),

    path('browse/', browse, name='browse'),

    path('manager/', manager_home, name='manager_home'),
    path('manager/songs/', list_my_songs, name='manager_songs'),
    path('manager/libraries/', list_libraries, name='manager_libraries'),
    path('manager/libraries/create/', create_library, name='manager_library_create'),
    path('manager/libraries/<int:library_id>/', library_detail, name='manager_library_detail'),
    path('manager/libraries/<int:library_id>/delete/', delete_library, name='manager_library_delete'),
    path('manager/libraries/<int:library_id>/songs/<int:song_id>/add/', add_song_to_library, name='manager_library_add_song'),
    path('manager/libraries/<int:library_id>/songs/<int:song_id>/remove/', remove_song_from_library, name='manager_library_remove_song'),
    path('manager/songs/<int:song_id>/toggle-visibility/', toggle_song_visibility, name='manager_toggle_visibility'),
    path('manager/songs/<int:song_id>/update-duration/', update_song_duration, name='manager_update_duration'),
]
