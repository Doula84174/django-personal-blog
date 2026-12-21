from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ContactMessageForm, PostForm
from .models import Category, Post


def post_list(request):
    """Display published posts with category filtering, search, and pagination."""
    posts_qs = (
        Post.objects.filter(is_published=True)
        .select_related("author", "category")
    )
    categories = Category.objects.all()

    category_id = request.GET.get("category")
    search_query = request.GET.get("q", "").strip()
    active_category = None

    if category_id and category_id.isdigit():
        active_category = get_object_or_404(Category, pk=int(category_id))
        posts_qs = posts_qs.filter(category=active_category)

    if search_query:
        posts_qs = posts_qs.filter(
            Q(title__icontains=search_query) | Q(content__icontains=search_query)
        )

    paginator = Paginator(posts_qs, 6)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj,
        "categories": categories,
        "active_category": active_category,
        "search_query": search_query,
    }
    return render(request, "blog/post_list.html", context)


def post_detail(request, pk):
    """Display the full text of a single published post."""
    post = get_object_or_404(
        Post.objects.select_related("author", "category"),
        pk=pk,
        is_published=True,
    )
    return render(request, "blog/post_detail.html", {"post": post})


def about(request):
    """Display information about the blog author."""
    total_posts = Post.objects.filter(is_published=True).count()
    total_categories = Category.objects.count()
    context = {
        "total_posts": total_posts,
        "total_categories": total_categories,
    }
    return render(request, "blog/about.html", context)


def contact(request):
    """Display contact info and save incoming visitor messages."""
    if request.method == "POST":
        form = ContactMessageForm(request.POST)
        if form.is_valid():
            contact_message = form.save(commit=False)
            recipient = (
                User.objects.filter(is_superuser=True).first()
                or User.objects.first()
            )
            if recipient is None:
                messages.error(
                    request,
                    "Не найден получатель сообщения. Создайте администратора.",
                )
                return redirect("blog:contact")

            contact_message.recipient = recipient
            contact_message.save()
            messages.success(
                request,
                "Спасибо! Ваше сообщение успешно отправлено.",
            )
            return redirect("blog:contact")
    else:
        form = ContactMessageForm()

    return render(request, "blog/contact.html", {"form": form})


@login_required
def post_create(request):
    """Allow an authenticated author to publish a new post."""
    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, "Запись успешно опубликована!")
            if post.is_published:
                return redirect("blog:post_detail", pk=post.pk)
            return redirect("blog:post_list")
    else:
        form = PostForm()

    return render(
        request,
        "blog/post_form.html",
        {"form": form, "page_title": "Новая запись"},
    )


@login_required
def post_edit(request, pk):
    """Allow the post author or superuser to edit an existing post."""
    post = get_object_or_404(Post, pk=pk)
    if post.author != request.user and not request.user.is_superuser:
        raise PermissionDenied

    if request.method == "POST":
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            updated_post = form.save()
            messages.success(request, "Запись успешно обновлена!")
            if updated_post.is_published:
                return redirect("blog:post_detail", pk=updated_post.pk)
            return redirect("blog:post_list")
    else:
        form = PostForm(instance=post)

    return render(
        request,
        "blog/post_form.html",
        {"form": form, "page_title": "Редактирование записи", "post": post},
    )


@login_required
def post_delete(request, pk):
    """Allow the post author or superuser to delete a post."""
    post = get_object_or_404(Post, pk=pk)
    if post.author != request.user and not request.user.is_superuser:
        raise PermissionDenied

    if request.method == "POST":
        post.delete()
        messages.success(request, "Запись удалена.")
        return redirect("blog:post_list")

    return render(request, "blog/post_confirm_delete.html", {"post": post})