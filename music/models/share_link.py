from django.db import models
from .song import Song


class ShareLink(models.Model):
    song = models.ForeignKey(Song, on_delete=models.CASCADE, related_name='share_links')
    url = models.URLField(max_length=500, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"ShareLink for {self.song.title}"

    class Meta:
        verbose_name = 'Share Link'
        verbose_name_plural = 'Share Links'
