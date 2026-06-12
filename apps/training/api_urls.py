from rest_framework.routers import DefaultRouter

from .api_views import ArticleCommentViewSet, ArticleViewSet, CourseCategoryViewSet

router = DefaultRouter()
router.register("categories", CourseCategoryViewSet, basename="course_category")
router.register("articles", ArticleViewSet, basename="article")
router.register("comments", ArticleCommentViewSet, basename="article_comment")

urlpatterns = router.urls
