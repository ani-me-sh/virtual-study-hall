from django.conf import settings
from django.test.runner import DiscoverRunner


class TestRunner(DiscoverRunner):
    """Test-only settings live here, so the real settings stay the same everywhere."""

    def setup_test_environment(self, **kwargs):
        super().setup_test_environment(**kwargs)
        # Real hashers are slow on purpose; tests create many users.
        settings.PASSWORD_HASHERS = ['django.contrib.auth.hashers.MD5PasswordHasher']
