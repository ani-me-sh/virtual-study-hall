from django.core import signing

from .models import User

SALT = 'accounts.verify-email'
MAX_AGE = 60 * 60 * 24 * 3  # 3 days


def make_token(user):
    # The email is inside the token, so changing the address kills old links.
    return signing.dumps({'user': user.pk, 'email': user.email}, salt=SALT)


def user_from_token(token):
    """Return the user the token was made for, or None if it's forged, expired or stale."""
    try:
        data = signing.loads(token, salt=SALT, max_age=MAX_AGE)
    except signing.BadSignature:  # SignatureExpired is a subclass
        return None
    return User.objects.filter(pk=data['user'], email=data['email']).first()
