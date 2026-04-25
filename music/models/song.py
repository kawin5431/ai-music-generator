import uuid
from django.db import models
from .enums import GenStatus, AudioFormat
from .user import User


class Song(models.Model):
    song_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='songs')

    title = models.CharField(max_length=255)
    occasion = models.CharField(max_length=255, blank=True, default='')
    mood = models.CharField(max_length=255, blank=True, default='')
    voice_style = models.CharField(max_length=255, blank=True, default='')
    description = models.TextField(blank=True, default='')

    audio_url = models.URLField(max_length=500, blank=True, default='')
    image_url = models.URLField(max_length=500, blank=True, default='')
    duration_sec = models.IntegerField(default=0)

    status = models.CharField(max_length=20, choices=GenStatus.choices, default=GenStatus.QUEUED)
    format = models.CharField(max_length=10, choices=AudioFormat.choices, default=AudioFormat.MP3)

    task_id = models.CharField(max_length=100, blank=True, default='')
    is_public = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} by {self.user.display_name}"

    class Meta:
        verbose_name = 'Song'
        verbose_name_plural = 'Songs'
        ordering = ['-created_at']
