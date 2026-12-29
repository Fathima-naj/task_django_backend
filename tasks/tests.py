from django.contrib.auth.models import User
from django.test import Client, TestCase


class CookieJWTTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='cookie-user',
            password='test-password-123',
        )
        self.client = Client(enforce_csrf_checks=True)
        self.client.get('/api/csrf/')
        self.csrf_token = self.client.cookies['csrftoken'].value
        self.csrf_headers = {'HTTP_X_CSRFTOKEN': self.csrf_token}

    def test_login_refresh_and_logout_use_http_only_cookies(self):
        login_response = self.client.post(
            '/api/login/',
            {'username': 'cookie-user', 'password': 'test-password-123'},
            content_type='application/json',
            **self.csrf_headers,
        )

        self.assertEqual(login_response.status_code, 200)
        self.assertNotIn('access', login_response.json())
        self.assertTrue(login_response.cookies['access']['httponly'])
        self.assertTrue(login_response.cookies['refresh']['httponly'])

        tasks_response = self.client.get('/api/tasks/')
        self.assertEqual(tasks_response.status_code, 200)

        refresh_response = self.client.post(
            '/api/token/refresh/',
            content_type='application/json',
            **self.csrf_headers,
        )
        self.assertEqual(refresh_response.status_code, 200)
        self.assertTrue(refresh_response.cookies['access']['httponly'])

        logout_response = self.client.post(
            '/api/logout/',
            content_type='application/json',
            **self.csrf_headers,
        )
        self.assertEqual(logout_response.status_code, 200)
        self.assertEqual(logout_response.cookies['access']['max-age'], 0)
        self.assertEqual(logout_response.cookies['refresh']['max-age'], 0)

    def test_login_requires_csrf_token(self):
        response = self.client.post(
            '/api/login/',
            {'username': 'cookie-user', 'password': 'test-password-123'},
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 403)
