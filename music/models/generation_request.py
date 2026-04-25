import uuid
from django.db import models
from .enums import GenStatus
from .user import User
from .song import Song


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
