from zoneinfo import available_timezones

from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models


def validate_timezone(value):
    if value not in available_timezones():
        raise ValidationError(f'{value!r} is not a known time zone.')


class User(AbstractUser):
    email = models.EmailField(unique=True)
    timezone = models.CharField(
        max_length=64,
        default='Asia/Kathmandu',
        validators=[validate_timezone],
    )
    email_verified = models.BooleanField(default=False)
