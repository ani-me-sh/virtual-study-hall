import re
from unittest import mock

from django.core import mail
from django.test import TestCase
from django.urls import reverse

from accounts import verification
from accounts.models import User

PASSWORD = 'a-long-test-password-1'


class VerificationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('ana', 'ana@example.com', PASSWORD)

    def verify_url(self):
        return reverse('accounts:verify_email', args=[verification.make_token(self.user)])

    def test_signup_sends_a_verification_link(self):
        self.client.post(reverse('accounts:signup'), {
            'username': 'bea', 'email': 'bea@example.com', 'password1': PASSWORD, 'password2': PASSWORD,
        })

        self.assertEqual(len(mail.outbox), 1)
        self.assertRegex(mail.outbox[0].body, r'http://testserver/accounts/verify/\S+/')

    def test_get_shows_a_button_and_changes_nothing(self):
        response = self.client.get(self.verify_url())

        self.assertContains(response, 'Confirm email')
        self.user.refresh_from_db()
        self.assertFalse(self.user.email_verified)

    def test_post_verifies(self):
        self.client.post(self.verify_url())

        self.user.refresh_from_db()
        self.assertTrue(self.user.email_verified)

    def test_tampered_token_is_rejected(self):
        token = verification.make_token(self.user)

        response = self.client.post(reverse('accounts:verify_email', args=[token[:-2] + 'xx']))

        self.assertEqual(response.status_code, 400)

    def test_expired_token_is_rejected(self):
        token = verification.make_token(self.user)

        with mock.patch.object(verification, 'MAX_AGE', -1):
            self.assertIsNone(verification.user_from_token(token))

    def test_token_dies_when_email_changes(self):
        token = verification.make_token(self.user)
        self.user.email = 'new@example.com'
        self.user.save()

        self.assertIsNone(verification.user_from_token(token))

    def test_resend_needs_post(self):
        self.client.force_login(self.user)

        self.assertEqual(self.client.get(reverse('accounts:resend_verification')).status_code, 405)
        self.client.post(reverse('accounts:resend_verification'))
        self.assertEqual(len(mail.outbox), 1)
        link = re.search(r'http://testserver(\S+)', mail.outbox[0].body).group(1)
        self.client.post(link)
        self.user.refresh_from_db()
        self.assertTrue(self.user.email_verified)


class RoomCreationGateTests(TestCase):
    def test_unverified_user_is_sent_to_profile(self):
        user = User.objects.create_user('ana', 'ana@example.com', PASSWORD)
        self.client.force_login(user)

        response = self.client.post(reverse('rooms:create'), {'name': 'Calculus'})

        self.assertRedirects(response, reverse('accounts:profile'))

    def test_verified_user_can_create(self):
        user = User.objects.create_user('ana', 'ana@example.com', PASSWORD, email_verified=True)
        self.client.force_login(user)

        response = self.client.post(reverse('rooms:create'), {'name': 'Calculus'})

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith('/rooms/calculus-'))
