"""Training Center: courses, articles, videos."""
from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class CourseCategory(models.Model):
    class Kind(models.TextChoices):
        AGRICULTURE = "agriculture", "Agriculture"
        LIVESTOCK = "livestock", "Livestock"
        BUSINESS = "business", "Agri-business"
        TECHNOLOGY = "technology", "Agri-technology"
        OTHER = "other", "Other"

    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.AGRICULTURE)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=64, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Course Categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Article(models.Model):
    class ContentType(models.TextChoices):
        ARTICLE = "article", "Article"
        VIDEO = "video", "Video"
        TUTORIAL = "tutorial", "Step-by-step Tutorial"

    class Level(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"

    category = models.ForeignKey(
        CourseCategory, on_delete=models.PROTECT, related_name="articles"
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="articles",
    )
    title = models.CharField(max_length=240)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    summary = models.TextField(help_text="Short summary for listings")
    content = models.TextField(help_text="Main article body (HTML/Markdown)")
    content_type = models.CharField(
        max_length=20, choices=ContentType.choices, default=ContentType.ARTICLE
    )
    level = models.CharField(
        max_length=16, choices=Level.choices, default=Level.BEGINNER
    )
    cover_image = models.ImageField(upload_to="training/covers/", blank=True, null=True)
    video_url = models.URLField(blank=True, help_text="YouTube/Vimeo URL")
    video_file = models.FileField(upload_to="training/videos/", blank=True, null=True)
    duration_minutes = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    views_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-published_at", "-created_at"]
        indexes = [
            models.Index(fields=["category", "is_published"]),
            models.Index(fields=["content_type"]),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:240]
            slug = base
            i = 1
            while Article.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                i += 1
                slug = f"{base}-{i}"
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("training:article_detail", kwargs={"slug": self.slug})


class ArticleComment(models.Model):
    article = models.ForeignKey(
        Article, on_delete=models.CASCADE, related_name="comments"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="article_comments"
    )
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Comment by {self.user} on {self.article}"
