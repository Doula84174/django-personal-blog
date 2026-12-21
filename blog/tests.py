from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Category, ContactMessage, Post


class BlogTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_superuser(
            username="author_test",
            email="author@example.com",
            password="testpassword123",
        )
        self.category = Category.objects.create(name="Разработка ПО")
        self.long_text = (
            "Это длинный текст тестовой статьи для проверки обрезки "
            "до пятидесяти символов на главной странице персонального блога."
        )
        self.post = Post.objects.create(
            title="Тестовая запись",
            content=self.long_text,
            is_published=True,
            author=self.author,
            category=self.category,
        )

    def test_post_preview_truncates_to_50_chars(self):
        self.assertEqual(self.post.get_preview(), self.long_text[:50] + "...")

    def test_post_list_page(self):
        response = self.client.get(reverse("blog:post_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.post.title)
        self.assertContains(response, self.post.get_preview())

    def test_post_detail_page(self):
        response = self.client.get(
            reverse("blog:post_detail", kwargs={"pk": self.post.pk})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.long_text)

    def test_about_page(self):
        response = self.client.get(reverse("blog:about"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Об авторе")

    def test_contact_form_creates_message_with_recipient(self):
        response = self.client.post(
            reverse("blog:contact"),
            {
                "sender_name": "Иван",
                "sender_email": "ivan@example.com",
                "message": "Отличный блог!",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(ContactMessage.objects.count(), 1)
        saved_msg = ContactMessage.objects.first()
        self.assertEqual(saved_msg.recipient, self.author)

    def test_post_create_requires_login(self):
        response = self.client.get(reverse("blog:post_create"))
        self.assertEqual(response.status_code, 302)

        self.client.login(username="author_test", password="testpassword123")
        response = self.client.post(
            reverse("blog:post_create"),
            {
                "title": "Новая публикация",
                "category": self.category.pk,
                "content": "Полный текст новой публикации для проверки формы.",
                "is_published": True,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Post.objects.count(), 2)