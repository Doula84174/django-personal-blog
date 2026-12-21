from django.contrib import admin
from .models import Category, ContactMessage, Post


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "category", "is_published", "created_at")
    list_filter = ("is_published", "category", "created_at")
    search_fields = ("title", "content")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("sender_name", "sender_email", "recipient", "created_at")
    list_filter = ("recipient", "created_at")
    search_fields = ("sender_name", "sender_email", "message")
    readonly_fields = ("created_at",)