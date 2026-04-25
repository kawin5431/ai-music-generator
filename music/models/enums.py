from django.db import models


class GenStatus(models.TextChoices):
    QUEUED = 'QUEUED', 'Queued'
    GENERATING = 'GENERATING', 'Generating'
    SUCCESS = 'SUCCESS', 'Success'
    FAILED = 'FAILED', 'Failed'


class AudioFormat(models.TextChoices):
    MP3 = 'MP3', 'MP3'
    WAV = 'WAV', 'WAV'
