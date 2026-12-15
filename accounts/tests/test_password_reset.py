import re

from django.core import mail
from django.test import TestCase
from django.urls import reverse

from accounts.models import User

PASSWORD = 'a-long-test-password-1'
NEW_PASSWORD = 'another-long-password-2'


class PasswordResetTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('ana', 'ana@example.com', PASSWORD)

    def request_reset(self, email):
        return self.client.post(reverse('password_reset'), {'email': email})

    def reset_link(self):
        return re.search(r'http://testserver(/accounts/reset/\S+/)', mail.outbox[0].body).group(1)

    def test_known_email_gets_text_and_html_mail(self):
        response = self.request_reset('ana@example.com')

        self.assertRedirects(response, reverse('password_reset_done'))
        self.assertEqual(len(mail.outbox), 1)
        message = mail.outbox[0]
        self.assertEqual(message.to, ['ana@example.com'])
        self.assertEqual(message.subject, 'Reset your StudyHall password')
        self.assertIn('/accounts/reset/', message.body)
        self.assertEqual(message.alternatives[0].mimetype, 'text/html')

    def test_unknown_email_looks_the_same_but_sends_nothing(self):
        response = self.request_reset('nobody@example.com')

        self.assertRedirects(response, reverse('password_reset_done'))
        self.assertEqual(len(mail.outbox), 0)

    def test_link_sets_new_password_and_dies_after_use(self):
        self.request_reset('ana@example.com')
        link = self.reset_link()

        # Django swaps the token for a session marker, then redirects to a 'set-password' URL.
        form_url = self.client.get(link).url
        response = self.client.post(form_url, {'new_password1': NEW_PASSWORD, 'new_password2': NEW_PASSWORD})

        self.assertRedirects(response, reverse('password_reset_complete'))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(NEW_PASSWORD))
        self.assertContains(self.client.get(link), 'Link not valid')
