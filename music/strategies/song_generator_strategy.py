from abc import ABC, abstractmethod
from music.models import Song


class SongGeneratorStrategy(ABC):
    """Abstract base Strategy for song generation backends."""

    @abstractmethod
    def generate(self, data: dict) -> Song:
        """
        Generate a song from a data dict.

        Expected keys:
            user        : music.models.User instance (owner of the song)
            title       : str
            occasion    : str
            mood        : str
            voice_style : str
            description : str
            is_public   : bool

        Returns:
            The persisted Song instance.
        """
        raise NotImplementedError
