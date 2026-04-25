class SunoOfflineError(Exception):
    """Raised when the Suno API cannot be reached (connection / timeout)."""
    pass


class SunoInsufficientCreditsError(Exception):
    """Raised when the Suno account has run out of credits / quota."""
    pass
