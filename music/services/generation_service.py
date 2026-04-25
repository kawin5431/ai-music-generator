from music.strategies.factory import get_generator_strategy
from music.strategies.mock_strategy import MockSongGeneratorStrategy


def generate_song(data: dict, use_mock: bool = False):
    """Generate a song via the configured strategy, or force mock mode.

    Args:
        data:      Dict of generation inputs (see Strategy.generate docstring).
        use_mock:  If True, bypass the configured strategy and use Mock.
    """
    if use_mock:
        return MockSongGeneratorStrategy().generate(data)
    return get_generator_strategy().generate(data)
