from zoneinfo import ZoneInfo

from django.utils import timezone


def user_timezone_middleware(get_response):
    """Render dates in the logged-in user's time zone. Must run after AuthenticationMiddleware."""

    def middleware(request):
        if request.user.is_authenticated:
            timezone.activate(ZoneInfo(request.user.timezone))
        else:
            timezone.deactivate()
        return get_response(request)

    return middleware
