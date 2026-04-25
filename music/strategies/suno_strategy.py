import time
import threading

import requests
from django.conf import settings

from music.models import Song, GenerationRequest, GenStatus
from .song_generator_strategy import SongGeneratorStrategy
from .exceptions import SunoOfflineError, SunoInsufficientCreditsError


class SunoSongGeneratorStrategy(SongGeneratorStrategy):
    """Strategy that delegates generation to the Suno API.

    The user's selected ``duration`` is stored on the Song. After polling,
    if Suno's actual audio length is within ``DURATION_TOLERANCE_SEC`` of
    the request, we keep the requested value as ``duration_sec`` (so the
    UI matches what the user asked for). If it deviates further, the
    actual length is recorded for honesty — the global player always caps
    playback at ``Song.duration_sec`` regardless.
    """

    BASE_URL = "https://api.sunoapi.org/api/v1"
    POLL_INTERVAL_SECONDS = 5
    MAX_POLLS = 60  # ~5 minutes total

    DURATION_TOLERANCE_SEC = 5

    CREDIT_KEYWORDS = ("credit", "insufficient", "balance", "quota")

    # ------------------------------------------------------------------ helpers
    def _headers(self):
        return {
            "Authorization": f"Bearer {settings.SUNO_API_KEY}",
            "Content-Type": "application/json",
        }

    # ------------------------------------------------------------------ public
    def generate(self, data: dict) -> Song:
        user = data['user']

        try:
            requested_duration = int(data.get('duration') or 60)
        except (TypeError, ValueError):
            requested_duration = 60
        requested_duration = max(10, min(requested_duration, 300))

        song = Song.objects.create(
            user=user,
            title=data.get('title') or 'Untitled Song',
            occasion=data.get('occasion', ''),
            mood=data.get('mood', ''),
            voice_style=data.get('voice_style', ''),
            description=data.get('description', ''),
            audio_url='',
            duration_sec=requested_duration,
            status=GenStatus.QUEUED,
            is_public=bool(data.get('is_public', True)),
        )

        gen_request = GenerationRequest.objects.create(
            user=user,
            song=song,
            prompt_title=data.get('title', ''),
            prompt_occasion=data.get('occasion', ''),
            prompt_mood=data.get('mood', ''),
            prompt_voice_style=data.get('voice_style', ''),
            prompt_description=data.get('description', ''),
            status=GenStatus.QUEUED,
        )

        try:
            task_id = self._create_task(data)
        except (SunoOfflineError, SunoInsufficientCreditsError):
            song.status = GenStatus.FAILED
            song.save()
            gen_request.status = GenStatus.FAILED
            gen_request.save()
            raise
        except Exception:
            song.status = GenStatus.FAILED
            song.save()
            gen_request.status = GenStatus.FAILED
            gen_request.save()
            raise

        song.task_id = task_id
        song.status = GenStatus.GENERATING
        song.save()
        gen_request.status = GenStatus.GENERATING
        gen_request.save()

        thread = threading.Thread(
            target=self._poll_until_done,
            args=(song.id,),
            daemon=True,
        )
        thread.start()

        return song

    # ------------------------------------------------------------------ private
    def _create_task(self, data: dict) -> str:
        callback_url = getattr(settings, 'SUNO_CALLBACK_URL', '') or ''
        payload = {
            "prompt": data.get('description', ''),
            "style": f"{data.get('occasion', '')} {data.get('mood', '')}".strip(),
            "title": data.get('title') or 'Untitled Song',
            "model": "V4_5ALL",
            "customMode": True,
            "instrumental": True,
            "callBackUrl": callback_url,
            "negativeTags": "Heavy Metal, Upbeat Drums",
            "vocalGender": "m",
            "styleWeight": 0.65,
            "weirdnessConstraint": 0.65,
            "audioWeight": 0.65,
        }

        try:
            response = requests.post(
                f"{self.BASE_URL}/generate",
                json=payload,
                headers=self._headers(),
                timeout=30,
            )
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
            raise SunoOfflineError("Cannot reach Suno API — check your internet connection.")
        except requests.exceptions.RequestException as e:
            raise ValueError(f"Suno API request failed: {e}")

        if response.status_code == 402:
            raise SunoInsufficientCreditsError("Suno API credits are exhausted.")

        try:
            body = response.json()
        except ValueError:
            body = {}

        combined_msg = " ".join(
            str(body.get(k) or '') for k in ('msg', 'message', 'error')
        ).lower()
        if body.get('code') == 429 or any(k in combined_msg for k in self.CREDIT_KEYWORDS):
            raise SunoInsufficientCreditsError("Suno API credits are exhausted.")

        if not response.ok:
            raise ValueError(
                f"Suno API request failed: status={response.status_code} body={body}"
            )

        task_id = (body.get('data') or {}).get('taskId') or body.get('taskId')
        if not task_id:
            raise ValueError(f"No taskId in Suno response: {body}")
        return task_id

    def _reconcile_duration(self, requested: int, actual) -> int:
        """Keep the user's requested duration when actual is within tolerance.

        Returns the value to persist on Song.duration_sec.
        """
        try:
            actual_int = int(float(actual)) if actual is not None else None
        except (TypeError, ValueError):
            actual_int = None
        if not actual_int or actual_int <= 0:
            return requested
        if abs(actual_int - requested) <= self.DURATION_TOLERANCE_SEC:
            return requested
        return actual_int

    def _poll_until_done(self, song_pk: int):
        try:
            song = Song.objects.get(pk=song_pk)
        except Song.DoesNotExist:
            return
        requested_duration = song.duration_sec or 60

        for _ in range(self.MAX_POLLS):
            time.sleep(self.POLL_INTERVAL_SECONDS)
            try:
                song = Song.objects.get(pk=song_pk)
            except Song.DoesNotExist:
                return

            if not song.task_id:
                return

            try:
                status, audio_url, image_url, duration = self._fetch_status(song.task_id)
            except Exception as e:
                print(f"[Suno poll] task={song.task_id} warning: {e}")
                continue

            if audio_url:
                song.audio_url = audio_url
            if image_url:
                song.image_url = image_url

            song.duration_sec = self._reconcile_duration(requested_duration, duration)

            if status in ('SUCCESS', 'FAILED'):
                song.status = status
                song.save()
                try:
                    gr = song.generation_request
                    if gr:
                        gr.status = status
                        gr.save()
                except GenerationRequest.DoesNotExist:
                    pass
                return

            song.save()

        song.status = GenStatus.FAILED
        song.save()
        try:
            gr = song.generation_request
            if gr:
                gr.status = GenStatus.FAILED
                gr.save()
        except GenerationRequest.DoesNotExist:
            pass
        print(f"[Suno poll] task={song.task_id} max polls reached — marked FAILED")

    def _fetch_status(self, task_id: str):
        response = requests.get(
            f"{self.BASE_URL}/generate/record-info",
            params={"taskId": task_id},
            headers=self._headers(),
            timeout=30,
        )
        response.raise_for_status()
        data = response.json() or {}

        record = data.get('data') or {}
        if isinstance(record, list):
            record = record[0] if record else {}

        status = record.get('status', 'GENERATING') if isinstance(record, dict) else 'GENERATING'

        audio_url = None
        image_url = None
        duration = None

        if isinstance(record, dict):
            resp_obj = record.get('response')
            if isinstance(resp_obj, dict):
                suno_data = resp_obj.get('sunoData') or []
                if isinstance(suno_data, list) and suno_data:
                    first = suno_data[0] or {}
                    audio_url = first.get('audioUrl') or first.get('audio_url')
                    image_url = first.get('imageUrl') or first.get('image_url')
                    duration = first.get('duration') or first.get('audio_duration')

            if not audio_url:
                clips = record.get('data') or record.get('clips') or record.get('songs') or []
                if isinstance(clips, list) and clips:
                    first = clips[0] or {}
                    audio_url = first.get('audioUrl') or first.get('audio_url')
                    image_url = image_url or first.get('imageUrl') or first.get('image_url')
                    duration = duration or first.get('duration') or first.get('audio_duration')

        return status, audio_url, image_url, duration
