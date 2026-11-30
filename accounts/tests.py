"""Automated tests for resident signup, login, logout, and avatar validation."""

import io
import shutil
import tempfile
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image
from .models import UserProfile


def create_test_image(filename='avatar.png', fmt='PNG', size=(40, 40)):
    """Create a valid in-memory test image."""
    buffer = io.BytesIO()
    Image.new('RGB', size, color=(15, 118, 110)).save(buffer, format=fmt)
    buffer.seek(0)
    return SimpleUploadedFile(filename, buffer.read(), content_type=f'image/{fmt.lower()}')


class ResidentAuthAndAvatarTests(TestCase):
    """Test signup, login/logout, avatar upload/replacement, and validation."""

    def setUp(self):
        self.temp_media = tempfile.mkdtemp()
        self.media_override = override_settings(MEDIA_ROOT=self.temp_media)
        self.media_override.enable()

    def tearDown(self):
        self.media_override.disable()
        shutil.rmtree(self.temp_media, ignore_errors=True)

    def test_signup_with_valid_avatar_and_duplicate_checks(self):
        avatar = create_test_image('resident.jpg', fmt='JPEG')
        resp = self.client.post(
            reverse('accounts:register'),
            {
                'username': 'riya',
                'first_name': 'Riya',
                'last_name': 'Patel',
                'email': 'riya@campus.edu',
                'housing_block': 'Block B-12',
                'password1': 'StrongPass#2026',
                'password2': 'StrongPass#2026',
                'profile_image': avatar,
            },
        )
        self.assertRedirects(resp, reverse('accounts:login'))
        user = User.objects.get(username='riya')
        self.assertTrue(UserProfile.objects.filter(user=user).exists())
        self.assertTrue(bool(user.profile.profile_image.name))

        dup_resp = self.client.post(
            reverse('accounts:register'),
            {
                'username': 'riya',
                'first_name': 'Riya',
                'last_name': 'Patel',
                'email': 'RIYA@campus.edu',
                'housing_block': 'Block B-12',
                'password1': 'StrongPass#2026',
                'password2': 'StrongPass#2026',
            },
        )
        self.assertEqual(dup_resp.status_code, 200)
        self.assertFormError(dup_resp.context['form'], 'username', 'A user with that username already exists.')
        self.assertFormError(dup_resp.context['form'], 'email', 'An account with this email address already exists.')

    def test_login_logout_and_avatar_validation(self):
        user = User.objects.create_user(username='kabir', email='kabir@campus.edu', password='Password#123')

        bad_login = self.client.post(
            reverse('accounts:login'),
            {'username': 'kabir', 'password': 'wrong'},
        )
        self.assertEqual(bad_login.status_code, 200)
        self.assertTrue(bad_login.context['form'].errors)

        self.assertEqual(self.client.get(reverse('accounts:profile')).status_code, 302)

        self.client.login(username='kabir', password='Password#123')
        webp_img = create_test_image('avatar.webp', fmt='WEBP')
        up1 = self.client.post(
            reverse('accounts:profile'),
            {'first_name': 'Kabir', 'last_name': 'Sen', 'email': 'kabir@campus.edu', 'housing_block': 'A-101', 'profile_image': webp_img},
        )
        self.assertRedirects(up1, reverse('accounts:profile'))
        user.profile.refresh_from_db()
        first_avatar = user.profile.profile_image.name

        # Replace with PNG
        png_img = create_test_image('new.png', fmt='PNG')
        self.client.post(
            reverse('accounts:profile'),
            {'first_name': 'Kabir', 'last_name': 'Sen', 'email': 'kabir@campus.edu', 'housing_block': 'A-101', 'profile_image': png_img},
        )
        user.profile.refresh_from_db()
        self.assertNotEqual(first_avatar, user.profile.profile_image.name)

        # Reject invalid extension & oversized upload
        bad_ext = self.client.post(
            reverse('accounts:profile'),
            {
                'first_name': 'Kabir',
                'last_name': 'Sen',
                'email': 'kabir@campus.edu',
                'housing_block': 'A-101',
                'profile_image': SimpleUploadedFile('doc.pdf', b'%PDF-1.4', content_type='application/pdf'),
            },
        )
        self.assertEqual(bad_ext.status_code, 200)
        self.assertTrue(bad_ext.context['profile_form'].errors['profile_image'])

        oversized = self.client.post(
            reverse('accounts:profile'),
            {
                'first_name': 'Kabir',
                'last_name': 'Sen',
                'email': 'kabir@campus.edu',
                'housing_block': 'A-101',
                'profile_image': SimpleUploadedFile('big.png', b'x' * (2 * 1024 * 1024 + 50), content_type='image/png'),
            },
        )
        self.assertEqual(oversized.status_code, 200)
        self.assertTrue(oversized.context['profile_form'].errors['profile_image'])

        logout_resp = self.client.post(reverse('accounts:logout'))
        self.assertRedirects(logout_resp, reverse('books:book_list'))
