from django.shortcuts import redirect


class OnboardingMiddleware:
    """Force authenticated users without a profile (role) into onboarding."""

    ALLOWED_PREFIXES = (
        '/user/onboarding',
        '/accounts/',
        '/admin/',
        '/static/',
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, 'user', None)
        if (
            user is not None
            and user.is_authenticated
            and not hasattr(user, 'profile')
            and not any(request.path.startswith(p) for p in self.ALLOWED_PREFIXES)
        ):
            return redirect('/user/onboarding/')
        return self.get_response(request)
