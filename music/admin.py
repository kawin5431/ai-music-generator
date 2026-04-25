from django.contrib import admin
from .models import (
    User, Library, Song, GenerationRequest,
    ContentFilterResult, ShareLink, Favorite, DownloadRecord,
    UserProfile,
)


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'display_name', 'email', 'created_at')
    search_fields = ('user_id', 'email', 'display_name')


@admin.register(Library)
class LibraryAdmin(admin.ModelAdmin):
    list_display = ('library_id', 'name', 'user', 'created_at')
    search_fields = ('name', 'user__display_name')
    filter_horizontal = ('songs',)


@admin.register(Song)
class SongAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'status', 'format', 'is_public', 'duration_sec', 'created_at')
    list_filter = ('status', 'format', 'is_public')
    search_fields = ('title', 'user__display_name')


@admin.register(GenerationRequest)
class GenerationRequestAdmin(admin.ModelAdmin):
    list_display = ('request_id', 'user', 'prompt_title', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('user__display_name', 'prompt_title')


@admin.register(ContentFilterResult)
class ContentFilterResultAdmin(admin.ModelAdmin):
    list_display = ('generation_request', 'is_safe', 'checked_at')
    list_filter = ('is_safe',)


@admin.register(ShareLink)
class ShareLinkAdmin(admin.ModelAdmin):
    list_display = ('song', 'url', 'created_at')


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'song', 'is_own', 'created_at')
    list_filter = ('is_own',)


@admin.register(DownloadRecord)
class DownloadRecordAdmin(admin.ModelAdmin):
    list_display = ('user', 'song', 'format', 'success', 'downloaded_at')
    list_filter = ('format', 'success')


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'created_at')
    list_filter = ('role',)
