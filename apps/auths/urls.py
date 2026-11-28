from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import TokenRefreshViewSet, UserViewSet

router = DefaultRouter(trailing_slash=False)
router.register("users", UserViewSet, basename="user")
router.register("token/refresh", TokenRefreshViewSet, basename="token-refresh")

urlpatterns = [
    path("", include(router.urls)),
]