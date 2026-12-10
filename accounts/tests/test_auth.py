from django.test import TestCase
from django.urls import reverse

from accounts.models import User

PASSWORD = 'a-long-test-password-1'


class SignUpTests(TestCase):
    def post_signup(self, **overrides):
        data = {
            'username': 'ana',
            'email': 'Ana@Example.com',
            'password1': PASSWORD,
            'password2': PASSWORD,
        }
        data.update(overrides)
        return self.client.post(reverse('accounts:signup'), data)

    def test_signup_creates_user_and_logs_in(self):
        response = self.post_signup()

        self.assertRedirects(response, reverse('home'))
        user = User.objects.get(username='ana')
        self.assertEqual(user.email, 'ana@example.com')
        self.assertEqual(int(self.client.session['_auth_user_id']), user.pk)

    def test_password_is_hashed(self):
        self.post_signup()

        user = User.objects.get(username='ana')
        self.assertNotEqual(user.password, PASSWORD)
        self.assertTrue(user.check_password(PASSWORD))

    def test_duplicate_email_is_rejected_in_any_case(self):
        User.objects.create_user('bea', 'ana@example.com', PASSWORD)

        response = self.post_signup(email='ANA@example.com')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'An account with this email already exists.')
        self.assertFalse(User.objects.filter(username='ana').exists())

    def test_weak_password_is_rejected(self):
        response = self.post_signup(password1='12345678', password2='12345678')

        self.assertContains(response, 'This password is entirely numeric.')


class LoginLogoutTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('ana', 'ana@example.com', PASSWORD)

    def test_login_sets_session(self):
        response = self.client.post(reverse('login'), {'username': 'ana', 'password': PASSWORD})

        self.assertRedirects(response, reverse('home'))
        self.assertIn('_auth_user_id', self.client.session)

    def test_wrong_password_stays_on_page(self):
        response = self.client.post(reverse('login'), {'username': 'ana', 'password': 'wrong'})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_logout_needs_post(self):
        self.client.force_login(self.user)

        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)
        self.client.post(reverse('logout'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_create_room_requires_login(self):
        response = self.client.get(reverse('rooms:create'))

        self.assertRedirects(response, f"{reverse('login')}?next={reverse('rooms:create')}")
