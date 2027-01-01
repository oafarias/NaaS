from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings


class HomeViewTests(TestCase):
    @override_settings(
        ALLOWED_HOSTS=["localhost"],
        CSRF_TRUSTED_ORIGINS=["https://localhost:8000"],
    )
    def test_login_accepts_csrf_from_local_https_origin(self):
        get_user_model().objects.create_user(
            username="test-user",
            password="test-password",
        )
        client = Client(enforce_csrf_checks=True)
        client.get("/accounts/login/", HTTP_HOST="localhost:8000")
        csrf_token = client.cookies["csrftoken"].value

        response = client.post(
            "/accounts/login/",
            {
                "username": "test-user",
                "password": "test-password",
                "csrfmiddlewaretoken": csrf_token,
            },
            HTTP_HOST="localhost:8000",
            HTTP_ORIGIN="https://localhost:8000",
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/")

    def test_login_page_uses_django_admin_style(self):
        response = self.client.get("/accounts/login/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "/static/admin/css/login.css")

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get("/")

        self.assertRedirects(response, "/accounts/login/?next=/")

    def test_authenticated_user_can_access_home(self):
        user = get_user_model().objects.create_user(
            username="test-user",
            password="test-password",
        )
        self.client.force_login(user)

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Página principal")

    def test_user_can_log_in_from_login_page(self):
        get_user_model().objects.create_user(
            username="test-user",
            password="test-password",
        )

        response = self.client.post(
            "/accounts/login/",
            {"username": "test-user", "password": "test-password"},
        )

        self.assertRedirects(response, "/")
