from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.urls import reverse

from .verification import make_token


def send_verification_email(request, user):
    url = request.build_absolute_uri(reverse('accounts:verify_email', args=[make_token(user)]))
    context = {'user': user, 'url': url}
    message = EmailMultiAlternatives(
        subject='Confirm your StudyHall email',
        body=render_to_string('accounts/emails/verify_email.txt', context),
        to=[user.email],
    )
    message.attach_alternative(render_to_string('accounts/emails/verify_email.html', context), 'text/html')
    message.send()
