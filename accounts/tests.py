from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.auth import HASH_SESSION_KEY
from django.urls import reverse


class ChangePasswordTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email="user@example.com",
            password="Original-Password-2026!",
        )
        self.url = reverse("accounts:change_password")

    def test_change_password_requires_authentication(self):
        response = self.client.get(self.url)

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={self.url}",
        )

    def test_successful_password_change_keeps_user_logged_in(self):
        self.client.force_login(self.user)

        response = self.client.post(
            self.url,
            {
                "old_password": "Original-Password-2026!",
                "new_password1": "Changed-Password-2026!",
                "new_password2": "Changed-Password-2026!",
            },
        )

        self.user.refresh_from_db()
        self.assertRedirects(response, reverse("accounts:settings"))
        self.assertTrue(self.user.check_password("Changed-Password-2026!"))
        self.assertEqual(
            self.client.session[HASH_SESSION_KEY],
            self.user.get_session_auth_hash(),
        )

    def test_invalid_current_password_does_not_change_password(self):
        self.client.force_login(self.user)

        response = self.client.post(
            self.url,
            {
                "old_password": "wrong-password",
                "new_password1": "Changed-Password-2026!",
                "new_password2": "Changed-Password-2026!",
            },
        )

        self.user.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertTrue(self.user.check_password("Original-Password-2026!"))
