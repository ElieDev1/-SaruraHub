from rest_framework import permissions, viewsets

from apps.accounts.permissions import IsAdminRole

from .models import Article, ArticleComment, CourseCategory
from .serializers import (
    ArticleCommentSerializer,
    ArticleSerializer,
    CourseCategorySerializer,
)


class CourseCategoryViewSet(viewsets.ModelViewSet):
    queryset = CourseCategory.objects.filter(is_active=True)
    serializer_class = CourseCategorySerializer
    lookup_field = "slug"

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [IsAdminRole()]


class ArticleViewSet(viewsets.ModelViewSet):
    queryset = Article.objects.select_related("category", "author")
    serializer_class = ArticleSerializer
    lookup_field = "slug"
    filterset_fields = ["category", "content_type", "level", "is_published", "is_featured"]
    search_fields = ["title", "summary", "content"]
    ordering_fields = ["published_at", "views_count"]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.action in ("list", "retrieve") and not (
            self.request.user.is_authenticated and self.request.user.is_staff
        ):
            qs = qs.filter(is_published=True)
        return qs

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [IsAdminRole()]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class ArticleCommentViewSet(viewsets.ModelViewSet):
    queryset = ArticleComment.objects.select_related("user", "article")
    serializer_class = ArticleCommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filterset_fields = ["article"]
