from django import template

register = template.Library()


@register.filter(name='duration_fmt')
def duration_fmt(seconds):
    """Render a duration in seconds as M:SS."""
    try:
        seconds = int(seconds or 0)
    except (TypeError, ValueError):
        return '0:00'
    minutes, secs = divmod(max(0, seconds), 60)
    return f'{minutes}:{secs:02d}'
