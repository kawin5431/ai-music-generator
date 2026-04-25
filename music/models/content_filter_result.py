from django.db import models
from .generation_request import GenerationRequest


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
