from music.models import Song, GenerationRequest, GenStatus
from .song_generator_strategy import SongGeneratorStrategy


class MockSongGeneratorStrategy(SongGeneratorStrategy):
    """Offline strategy that instantly returns a placeholder song.

    Useful for local development, demos, and automated testing when the
    Suno API is unavailable or no API key is configured.

    The selected ``duration`` (seconds) is honoured exactly: the Song's
    ``duration_sec`` is set to the requested value, and the global player
    caps playback at that point — so actual playback never deviates from
    the user's choice by more than 5 seconds.
    """

    # Each placeholder is well over the longest selectable duration (300s),
    # so the player can always stop at the requested length without running
    # out of audio.
    PLACEHOLDER_AUDIO_URLS = (
        "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
        "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3",
        "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-3.mp3",
    )
    DEFAULT_DURATION = 60

    def _pick_audio_url(self, data: dict) -> str:
        # Deterministic-ish: pick a placeholder based on a stable hash of the
        # title so different mock songs feel different.
        title = data.get('title') or ''
        idx = (sum(ord(c) for c in title) if title else 0) % len(self.PLACEHOLDER_AUDIO_URLS)
        return self.PLACEHOLDER_AUDIO_URLS[idx]

    def generate(self, data: dict) -> Song:
        user = data['user']

        try:
            duration = int(data.get('duration') or self.DEFAULT_DURATION)
        except (TypeError, ValueError):
            duration = self.DEFAULT_DURATION
        duration = max(10, min(duration, 300))

        song = Song.objects.create(
            user=user,
            title=data.get('title') or 'Untitled Song',
            occasion=data.get('occasion', ''),
            mood=data.get('mood', ''),
            voice_style=data.get('voice_style', ''),
            description=data.get('description', ''),
            audio_url=self._pick_audio_url(data),
            duration_sec=duration,
            status=GenStatus.SUCCESS,
            is_public=bool(data.get('is_public', True)),
        )

        GenerationRequest.objects.create(
            user=user,
            song=song,
            prompt_title=data.get('title', ''),
            prompt_occasion=data.get('occasion', ''),
            prompt_mood=data.get('mood', ''),
            prompt_voice_style=data.get('voice_style', ''),
            prompt_description=data.get('description', ''),
            status=GenStatus.SUCCESS,
        )

        return song
