from secrets import token_urlsafe

from django.contrib.auth.models import User
from django.test import Client, TestCase


class LoginTests(TestCase):
    def setUp(self):
        admin = Client()
        admin.force_login(User.objects.create_superuser("manager", password=token_urlsafe()))
        self.password = token_urlsafe()
        response = admin.post("/admin/auth/user/add/", {
            "username": "reader1", "password1": self.password, "password2": self.password,
            "usable_password": "true", "_save": "1",
        })
        self.assertEqual(response.status_code, 302)
        self.user = User.objects.get(username="reader1")
        self.user.first_name = "Алексей"
        self.user.save()

    def test_guest_and_bad_password(self):
        self.assertRedirects(self.client.get("/profile/"), "/login/?next=/profile/")
        result = self.client.post("/login/", {"username": "reader1", "password": "wrong"})
        self.assertContains(result, "Неверный логин или пароль")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_session(self):
        client = Client(enforce_csrf_checks=True)
        client.get("/login/")
        data = {"username": "reader1", "password": self.password}
        self.assertEqual(client.post("/login/", data).status_code, 403)
        data["csrfmiddlewaretoken"] = client.cookies["csrftoken"].value
        self.assertRedirects(client.post("/login/", data), "/profile/")
        self.assertContains(client.get("/profile/"), "Привет, reader1!")
        self.assertEqual(client.get("/logout/").status_code, 405)
        self.assertEqual(client.post("/logout/").status_code, 403)
        token = client.cookies["csrftoken"].value
        self.assertRedirects(client.post("/logout/", {"csrfmiddlewaretoken": token}), "/login/")
        self.assertRedirects(client.get("/profile/"), "/login/?next=/profile/")

    def test_catalog(self):
        from .models import Author
        self.client.force_login(self.user)
        author = Author.objects.create(name="Лев Толстой")
        data = {"title": "Детство", "author": author.pk, "year": 1852}
        self.assertRedirects(self.client.post("/books/create/", data), "/books/")
        self.assertContains(self.client.get("/books/"), "Детство")
