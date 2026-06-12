from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import Article, ArticleComment, CourseCategory


def article_list(request):
    qs = Article.objects.select_related("category").filter(is_published=True)
    category_slug = request.GET.get("category")
    content_type = request.GET.get("type")
    if category_slug:
        qs = qs.filter(category__slug=category_slug)
    if content_type:
        qs = qs.filter(content_type=content_type)
    return render(
        request,
        "training/article_list.html",
        {
            "articles": qs,
            "categories": CourseCategory.objects.filter(is_active=True),
            "selected_category": category_slug,
            "selected_type": content_type,
        },
    )


def article_detail(request, slug):
    article = get_object_or_404(
        Article.objects.select_related("category", "author"),
        slug=slug,
        is_published=True,
    )
    Article.objects.filter(pk=article.pk).update(views_count=article.views_count + 1)
    comments = article.comments.select_related("user")
    related = (
        Article.objects.filter(category=article.category, is_published=True)
        .exclude(pk=article.pk)[:4]
    )
    return render(
        request,
        "training/article_detail.html",
        {"article": article, "comments": comments, "related": related},
    )


@login_required
def add_comment(request, slug):
    article = get_object_or_404(Article, slug=slug, is_published=True)
    if request.method == "POST":
        body = request.POST.get("body", "").strip()
        if body:
            ArticleComment.objects.create(article=article, user=request.user, body=body)
    return redirect("training:article_detail", slug=article.slug)


def category_view(request, slug):
    category = get_object_or_404(CourseCategory, slug=slug, is_active=True)
    articles = category.articles.filter(is_published=True)
    return render(
        request,
        "training/category.html",
        {"category": category, "articles": articles},
    )
