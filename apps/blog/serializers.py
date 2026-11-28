from django.utils.text import slugify
from rest_framework import serializers

from apps.auths.models import User

from .models import Category, Comment, Post, Tag


class AuthorPublicSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "first_name", "last_name")
        read_only_fields = fields


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug")
        read_only_fields = fields


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ("id", "name", "slug")
        read_only_fields = fields


class PostListSerializer(serializers.ModelSerializer):
    author = AuthorPublicSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    comments_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Post
        fields = (
            "id",
            "title",
            "slug",
            "author",
            "category",
            "tags",
            "comments_count",
            "created_at",
        )
        read_only_fields = fields


class PostDetailSerializer(serializers.ModelSerializer):
    author = AuthorPublicSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    comments_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Post
        fields = (
            "id",
            "title",
            "slug",
            "body",
            "author",
            "category",
            "tags",
            "status",
            "comments_count",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class PostWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ("title", "body", "category", "tags", "status")

    def _generate_unique_slug(self, title: str) -> str:
        base_slug = slugify(title) or "post"
        slug = base_slug
        counter = 2
        while Post.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        return slug

    def create(self, validated_data: dict) -> Post:
        tags = validated_data.pop("tags", [])
        validated_data["author"] = self.context["request"].user
        validated_data["slug"] = self._generate_unique_slug(validated_data["title"])
        post = Post.objects.create(**validated_data)
        if tags:
            post.tags.set(tags)
        return post


class CommentSerializer(serializers.ModelSerializer):
    author = AuthorPublicSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ("id", "author", "body", "created_at")
        read_only_fields = ("id", "author", "created_at")


class CommentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ("body",)