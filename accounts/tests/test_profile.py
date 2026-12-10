from datetime import datetime, timezone

from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from rooms.models import Room

PASSWORD = 'a-long-test-password-1'


class ProfileTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('ana', 'ana@example.com', PASSWORD)
        self.client.force_login(self.user)

    def test_profile_requires_login(self):
        self.client.logout()

        response = self.client.get(reverse('accounts:profile'))

        self.assertEqual(response.status_code, 302)

    def test_change_time_zone(self):
        response = self.client.post(
            reverse('accounts:profile'), {'first_name': 'Ana', 'timezone': 'Europe/London'}
        )

        self.assertRedirects(response, reverse('accounts:profile'))
        self.user.refresh_from_db()
        self.assertEqual(self.user.timezone, 'Europe/London')

    def test_unknown_time_zone_is_rejected(self):
        response = self.client.post(
            reverse('accounts:profile'), {'first_name': 'Ana', 'timezone': 'Mars/Base'}
        )

        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.timezone, 'Asia/Kathmandu')

    def test_pages_render_in_the_users_time_zone(self):
        room = Room.objects.create(name='Calculus', slug='calculus', owner=self.user)
        Room.objects.filter(pk=room.pk).update(created_at=datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc))

        self.assertContains(self.client.get(room.get_absolute_url()), '1 Jan 2026, 17:45')

        self.user.timezone = 'America/New_York'
        self.user.save()
        self.assertContains(self.client.get(room.get_absolute_url()), '1 Jan 2026, 07:00')


class PasswordChangeTests(TestCase):
    def test_change_password_keeps_you_logged_in(self):
        user = User.objects.create_user('ana', 'ana@example.com', PASSWORD)
        self.client.force_login(user)

        response = self.client.post(reverse('password_change'), {
            'old_password': PASSWORD,
            'new_password1': 'another-long-password-2',
            'new_password2': 'another-long-password-2',
        })

        self.assertRedirects(response, reverse('password_change_done'))
        user.refresh_from_db()
        self.assertTrue(user.check_password('another-long-password-2'))
        self.assertEqual(self.client.get(reverse('accounts:profile')).status_code, 200)
