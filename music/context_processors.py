def user_role(request):
    """Expose `is_creator_user` and `user_credits` to every template."""
    user = getattr(request, 'user', None)
    is_creator = False
    if user is not None and user.is_authenticated and hasattr(user, 'profile'):
        is_creator = user.profile.is_creator()
    return {
        'is_creator_user': is_creator,
        'user_credits': 10,
    }
