from django.conf import settings


def get_generator_strategy():
    """Return the configured song-generation Strategy instance."""
    strategy_name = getattr(settings, 'GENERATOR_STRATEGY', 'mock') or 'mock'
    if strategy_name.lower() == 'suno':
        from .suno_strategy import SunoSongGeneratorStrategy
        return SunoSongGeneratorStrategy()
    from .mock_strategy import MockSongGeneratorStrategy
    return MockSongGeneratorStrategy()
