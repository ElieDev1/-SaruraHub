from rest_framework import serializers

from .models import Article, ArticleComment, CourseCategory


class CourseCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseCategory
        fields = ["id", "name", "slug", "kind", "description", "icon", "is_active"]


class ArticleCommentSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.get_full_name", read_only=True)

    class Meta:
        model = ArticleComment
        fields = ["id", "article", "user", "user_name", "body", "created_at"]
        read_only_fields = ["user", "created_at"]

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)


class ArticleSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    author_name = serializers.CharField(source="author.get_full_name", read_only=True)
    comments_count = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = [
            "id",
            "category",
            "category_name",
            "author",
            "author_name",
            "title",
            "slug",
            "summary",
            "content",
            "content_type",
            "level",
            "cover_image",
            "video_url",
            "video_file",
            "duration_minutes",
            "is_published",
            "is_featured",
            "views_count",
            "comments_count",
            "created_at",
            "published_at",
        ]
        read_only_fields = ["slug", "author", "views_count", "created_at"]

    def get_comments_count(self, obj):
        return obj.comments.count()
