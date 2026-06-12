from django.contrib import admin
from django.utils import timezone

from .models import Article, ArticleComment, CourseCategory


@admin.register(CourseCategory)
class CourseCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "is_active")
    list_filter = ("kind", "is_active")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.action(description="Publish selected articles")
def publish_articles(modeladmin, request, queryset):
    queryset.update(is_published=True, published_at=timezone.now())


@admin.action(description="Unpublish selected articles")
def unpublish_articles(modeladmin, request, queryset):
    queryset.update(is_published=False)


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "content_type",
        "level",
        "author",
        "is_published",
        "is_featured",
        "views_count",
        "published_at",
    )
    list_filter = ("category", "content_type", "level", "is_published", "is_featured")
    search_fields = ("title", "summary", "content")
    prepopulated_fields = {"slug": ("title",)}
    actions = [publish_articles, unpublish_articles]
    raw_id_fields = ("author",)


@admin.register(ArticleComment)
class ArticleCommentAdmin(admin.ModelAdmin):
    list_display = ("article", "user", "created_at")
    search_fields = ("article__title", "user__username", "body")
