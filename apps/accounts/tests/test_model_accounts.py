from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.accounts.models import CustomUser


class CustomUserTests(TestCase):
    def test_user_manager_creates_user_with_email(self):
        user = CustomUser.objects.create_user(
            username="google-user",
            email="user@example.com",
            password="secure-password",
        )

        self.assertEqual(user.email, "user@example.com")
        self.assertEqual(str(user), "user@example.com")
        self.assertTrue(user.check_password("secure-password"))

    def test_email_must_be_unique(self):
        CustomUser.objects.create_user(
            username="first-user",
            email="user@example.com",
            password="secure-password",
        )
        duplicate = CustomUser(
            username="second-user",
            email="user@example.com",
        )

        with self.assertRaises(ValidationError):
            duplicate.full_clean()
