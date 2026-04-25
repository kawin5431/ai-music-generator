import uuid
from django.db import models
from .user import User
from .song import Song


class Library(models.Model):
    library_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='libraries')
    name = models.CharField(max_length=255, default='My Library')
    songs = models.ManyToManyField(Song, related_name='libraries', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.user.display_name})"

    class Meta:
        verbose_name = 'Library'
        verbose_name_plural = 'Libraries'
        ordering = ['-created_at']
