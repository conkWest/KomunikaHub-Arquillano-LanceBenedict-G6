import io
import shutil

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

User = get_user_model()
TEST_MEDIA = settings.BASE_DIR / 'media_test_accounts'


def make_png(name='avatar.png'):
    buf = io.BytesIO()
    Image.new('RGB', (20, 20), 'blue').save(buf, 'PNG')
    return SimpleUploadedFile(name, buf.getvalue(), content_type='image/png')


@override_settings(MEDIA_ROOT=TEST_MEDIA)
class AccountHardeningTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.resident = User.objects.create_user(
            'res_std', 'res_std@komunikahub.test', 'StrongPass#2026',
            first_name='Juan', last_name='Dela Cruz', role='resident',
        )
        cls.staff = User.objects.create_user(
            'staff_std', 'staff_std@komunikahub.test', 'StrongPass#2026',
            first_name='Maria', last_name='Santos', role='staff', is_staff=True,
        )

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEST_MEDIA, ignore_errors=True)

    def test_register_always_creates_resident_even_with_role_tampering(self):
        """ISS-01: public registration must never allow creating a staff account."""
        r = self.client.post(reverse('register'), {
            'username': 'newuser1',
            'email': 'NewUser1@KomunikaHub.TEST',
            'first_name': 'Pedro',
            'last_name': 'Cruz',
            'contact_number': '0917-123-4567',
            'role': 'staff',  # tampered POST payload
            'password1': 'SafePass#2026',
            'password2': 'SafePass#2026',
        })
        self.assertRedirects(r, reverse('login'))
        created = User.objects.get(username='newuser1')
        self.assertEqual(created.role, 'resident')
        self.assertEqual(created.email, 'newuser1@komunikahub.test')

    def test_register_duplicate_email_case_insensitive_rejected(self):
        r = self.client.post(reverse('register'), {
            'username': 'dupemailuser',
            'email': 'RES_STD@KOMUNIKAHUB.TEST',
            'first_name': 'Dup',
            'last_name': 'User',
            'contact_number': '0917-111-2222',
            'password1': 'SafePass#2026',
            'password2': 'SafePass#2026',
        })
        self.assertEqual(r.status_code, 200)
        self.assertFalse(User.objects.filter(username='dupemailuser').exists())
        self.assertContains(r, 'already registered')

    def test_login_valid_invalid_and_role_redirect(self):
        bad = self.client.post(reverse('login'), {'username': 'res_std', 'password': 'wrong'}, follow=True)
        self.assertRedirects(bad, reverse('login'))
        self.assertContains(bad, 'Invalid username or password')

        ok_res = self.client.post(reverse('login'), {'username': 'res_std', 'password': 'StrongPass#2026'}, follow=True)
        self.assertRedirects(ok_res, reverse('resident_dashboard'))
        self.client.post(reverse('logout'))

        ok_staff = self.client.post(reverse('login'), {'username': 'staff_std', 'password': 'StrongPass#2026'}, follow=True)
        self.assertRedirects(ok_staff, reverse('staff_dashboard'))

    def test_login_blocks_external_next_redirect(self):
        r = self.client.post(
            f"{reverse('login')}?next=https://evil.example/phish",
            {'username': 'res_std', 'password': 'StrongPass#2026', 'next': 'https://evil.example/phish'},
            follow=True,
        )
        self.assertRedirects(r, reverse('resident_dashboard'))

    def test_logout_requires_post(self):
        self.client.login(username='res_std', password='StrongPass#2026')
        get_resp = self.client.get(reverse('logout'))
        self.assertEqual(get_resp.status_code, 405)
        self.assertIn('_auth_user_id', self.client.session)

        post_resp = self.client.post(reverse('logout'))
        self.assertRedirects(post_resp, reverse('login'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_profile_requires_login_and_updates_own_profile(self):
        anon = self.client.get(reverse('profile'))
        self.assertEqual(anon.status_code, 302)

        self.client.login(username='res_std', password='StrongPass#2026')
        r = self.client.post(reverse('profile'), {
            'first_name': 'Juanito',
            'last_name': 'Dela Cruz',
            'email': 'res_std@komunikahub.test',
            'contact_number': '0917-555-8888',
            'profile_photo': make_png(),
        })
        self.assertRedirects(r, reverse('profile'))
        self.resident.refresh_from_db()
        self.assertEqual(self.resident.first_name, 'Juanito')
        self.assertTrue(bool(self.resident.profile_photo))

    def test_profile_rejects_spoofed_photo_and_duplicate_email(self):
        self.client.login(username='res_std', password='StrongPass#2026')
        fake_img = SimpleUploadedFile('evil.png', b'not a real png', content_type='image/png')
        r = self.client.post(reverse('profile'), {
            'first_name': 'Juan',
            'last_name': 'Dela Cruz',
            'email': 'staff_std@komunikahub.test',
            'contact_number': 'bad!!phone',
            'profile_photo': fake_img,
        })
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'already in use')
        self.assertContains(r, 'Upload a valid image')
        self.assertContains(r, 'valid contact number')

    def test_dashboards_require_login_and_enforce_roles(self):
        self.assertEqual(self.client.get(reverse('resident_dashboard')).status_code, 302)
        self.assertEqual(self.client.get(reverse('staff_dashboard')).status_code, 302)

        self.client.login(username='res_std', password='StrongPass#2026')
        self.assertEqual(self.client.get(reverse('resident_dashboard')).status_code, 200)
        self.assertEqual(self.client.get(reverse('staff_dashboard')).status_code, 403)
        self.client.post(reverse('logout'))

        self.client.login(username='staff_std', password='StrongPass#2026')
        self.assertEqual(self.client.get(reverse('staff_dashboard')).status_code, 200)
        self.assertEqual(self.client.get(reverse('resident_dashboard')).status_code, 403)
