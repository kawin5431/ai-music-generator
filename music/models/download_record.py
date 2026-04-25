from django.db import models
from .enums import AudioFormat
from .user import User
from .song import Song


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
