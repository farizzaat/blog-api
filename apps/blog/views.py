from django.core.cache import cache
from django.db.models import Count
from django.http import Http404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from settings.base import (
    CACHE_TTL_SECONDS,
    CATEGORIES_CACHE_KEY,
    POSTS_PAGE_SIZE,
    TAGS_CACHE_KEY,
)

from .models import Category, Comment, Post, Tag
from .permissions import PostWritePermission
from .serializers import (
    CategorySerializer,
    CommentCreateSerializer,
    CommentSerializer,
    PostDetailSerializer,
    PostListSerializer,
    PostWriteSerializer,
    TagSerializer,
)
from .tasks import send_new_comment_email


class StandardPostPagination(PageNumberPagination):
    page_size = POSTS_PAGE_SIZE
    page_size_query_param = None


class CategoryViewSet(viewsets.ViewSet):
    permission_classes = [AllowAny]

    def list(self, request):
        cached = cache.get(CATEGORIES_CACHE_KEY)
        if cached is not None:
            return Response(cached, status=status.HTTP_200_OK)

        queryset = Category.objects.order_by("name")
        data = CategorySerializer(queryset, many=True).data
        cache.set(CATEGORIES_CACHE_KEY, data, CACHE_TTL_SECONDS)
        return Response(data, status=status.HTTP_200_OK)


class TagViewSet(viewsets.ViewSet):
    permission_classes = [AllowAny]

    def list(self, request):
        cached = cache.get(TAGS_CACHE_KEY)
        if cached is not None:
            return Response(cached, status=status.HTTP_200_OK)

        queryset = Tag.objects.order_by("name")
        data = TagSerializer(queryset, many=True).data
        cache.set(TAGS_CACHE_KEY, data, CACHE_TTL_SECONDS)
        return Response(data, status=status.HTTP_200_OK)


class PostViewSet(viewsets.ViewSet):
    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        if self.action == "comments" and self.request.method == "GET":
            return [AllowAny()]
        if self.action in ("partial_update", "destroy"):
            return [IsAuthenticated(), PostWritePermission()]
        return [IsAuthenticated()]

    def _posts_queryset(self):
        return (
            Post.objects.select_related("author", "category")
            .prefetch_related("tags")
            .annotate(comments_count=Count("comment", distinct=True))
        )

    def _get_post_or_404(self, pk: str, *, allow_author_draft: bool = True) -> Post:
        if not str(pk).isdigit():
            raise Http404("Post not found.")
        post = self._posts_queryset().filter(pk=int(pk)).first()
        if not post:
            raise Http404("Post not found.")
        if post.status == Post.Status.DRAFT:
            user = self.request.user
            is_author = allow_author_draft and user.is_authenticated and post.author_id == user.id
            if not is_author:
                raise Http404("Post not found.")
        return post

    def list(self, request):
        queryset = (
            self._posts_queryset()
            .filter(status=Post.Status.PUBLISHED)
            .order_by("-created_at", "-id")
        )
        category_slug = request.query_params.get("category")
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)

        paginator = StandardPostPagination()
        page = paginator.paginate_queryset(queryset, request, view=self)
        serializer = PostListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def retrieve(self, request, pk=None):
        post = self._get_post_or_404(pk, allow_author_draft=True)
        return Response(PostDetailSerializer(post).data, status=status.HTTP_200_OK)

    def create(self, request):
        serializer = PostWriteSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        post = serializer.save()
        full_post = self._posts_queryset().get(pk=post.pk)
        return Response(PostDetailSerializer(full_post).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, pk=None):
        post = self._get_post_or_404(pk, allow_author_draft=True)
        self.check_object_permissions(request, post)

        serializer = PostWriteSerializer(
            post,
            data=request.data,
            partial=True,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        updated_post = self._posts_queryset().get(pk=post.pk)
        return Response(PostDetailSerializer(updated_post).data, status=status.HTTP_200_OK)

    def destroy(self, request, pk=None):
        post = self._get_post_or_404(pk, allow_author_draft=True)
        self.check_object_permissions(request, post)
        post.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["get", "post"], url_path="comments")
    def comments(self, request, pk=None):
        post = self._get_post_or_404(pk, allow_author_draft=False)

        if request.method == "GET":
            comments_qs = (
                Comment.objects.filter(post=post)
                .select_related("author")
                .order_by("created_at", "id")
            )
            return Response(CommentSerializer(comments_qs, many=True).data, status=status.HTTP_200_OK)

        serializer = CommentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        comment = Comment.objects.create(
            post=post,
            author=request.user,
            body=serializer.validated_data["body"],
        )
        send_new_comment_email.delay(comment.id)
        comment_with_author = Comment.objects.select_related("author").get(pk=comment.pk)
        return Response(CommentSerializer(comment_with_author).data, status=status.HTTP_201_CREATED)