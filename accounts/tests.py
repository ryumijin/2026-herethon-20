from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AccountViewTests(TestCase):
    def test_signup_page_renders_html(self):
        response = self.client.get(reverse('signup'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/signup.html')
        self.assertNotIn('application/json', response.headers.get('Content-Type', ''))

    def test_signup_uses_form_and_redirects_to_profile(self):
        response = self.client.post(reverse('signup'), {
            'email': 'user@example.com',
            'nickname': '사용자',
            'password': 'secure-pass-123',
            'profile_image': '',
            'region': '서울',
        })
        self.assertRedirects(response, reverse('me'))
        self.assertTrue(get_user_model().objects.filter(email='user@example.com').exists())

    def test_profile_requires_login(self):
        response = self.client.get(reverse('me'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('me')}")
