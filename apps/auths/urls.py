from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import HeaderTokenRefreshView, UserViewSet

router = DefaultRouter(trailing_slash=False)
router.register("users", UserViewSet, basename="user")

urlpatterns = [
    path("", include(router.urls)),
    path("token/refresh", HeaderTokenRefreshView.as_view(), name="token-refresh"),
]