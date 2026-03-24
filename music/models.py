import uuid
from django.db import models


class GenStatus(models.TextChoices):
    QUEUED = 'QUEUED', 'Queued'
    GENERATING = 'GENERATING', 'Generating'
    SUCCESS = 'SUCCESS', 'Success'
    FAILED = 'FAILED', 'Failed'


class AudioFormat(models.TextChoices):
    MP3 = 'MP3', 'MP3'
    WAV = 'WAV', 'WAV'


class User(models.Model):
    user_id = models.CharField(max_length=255, unique=True)
    email = models.EmailField(unique=True)
    display_name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.display_name} ({self.email})"

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'


class Library(models.Model):
    library_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='library')

    def __str__(self):
        return f"Library of {self.user.display_name}"

    class Meta:
        verbose_name = 'Library'
        verbose_name_plural = 'Libraries'


class Song(models.Model):
    song_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='songs')
    library = models.ForeignKey(Library, on_delete=models.CASCADE, related_name='songs')

    title = models.CharField(max_length=255)
    occasion = models.CharField(max_length=255)
    mood = models.CharField(max_length=255)
    voice_style = models.CharField(max_length=255)
    description = models.TextField()
    audio_url = models.URLField(max_length=500)
    duration_sec = models.IntegerField(default=0)
    status = models.CharField(max_length=20, choices=GenStatus.choices, default=GenStatus.QUEUED)
    format = models.CharField(max_length=10, choices=AudioFormat.choices, default=AudioFormat.MP3)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} by {self.user.display_name}"

    class Meta:
        verbose_name = 'Song'
        verbose_name_plural = 'Songs'


class GenerationRequest(models.Model):
    request_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='generation_requests')
    song = models.OneToOneField(Song, null=True, blank=True, on_delete=models.SET_NULL, related_name='generation_request')

    prompt_title = models.CharField(max_length=255)
    prompt_occasion = models.CharField(max_length=255)
    prompt_mood = models.CharField(max_length=255)
    prompt_voice_style = models.CharField(max_length=255)
    prompt_description = models.TextField()

    status = models.CharField(max_length=20, choices=GenStatus.choices, default=GenStatus.QUEUED)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Request {self.request_id} [{self.status}] by {self.user.display_name}"

    class Meta:
        verbose_name = 'Generation Request'
        verbose_name_plural = 'Generation Requests'


class ContentFilterResult(models.Model):
    generation_request = models.OneToOneField(
        GenerationRequest, on_delete=models.CASCADE, related_name='content_filter_result'
    )
    is_safe = models.BooleanField(default=True)
    reason = models.TextField(blank=True, default='')
    checked_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Filter for {self.generation_request.request_id}: {'Safe' if self.is_safe else 'Flagged'}"

    class Meta:
        verbose_name = 'Content Filter Result'
        verbose_name_plural = 'Content Filter Results'


class ShareLink(models.Model):
    song = models.ForeignKey(Song, on_delete=models.CASCADE, related_name='share_links')
    url = models.URLField(max_length=500, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"ShareLink for {self.song.title}"

    class Meta:
        verbose_name = 'Share Link'
        verbose_name_plural = 'Share Links'


class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    song = models.ForeignKey(Song, on_delete=models.CASCADE, related_name='favorited_by')
    is_own = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.display_name} ♥ {self.song.title}"

    class Meta:
        verbose_name = 'Favorite'
        verbose_name_plural = 'Favorites'
        unique_together = ('user', 'song')


class DownloadRecord(models.Model):
    song = models.ForeignKey(Song, on_delete=models.CASCADE, related_name='downloads')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='downloads')
    format = models.CharField(max_length=10, choices=AudioFormat.choices)
    success = models.BooleanField(default=True)
    error_message = models.TextField(blank=True, default='')
    downloaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.display_name} downloaded {self.song.title} [{self.format}]"

    class Meta:
        verbose_name = 'Download Record'
        verbose_name_plural = 'Download Records'
