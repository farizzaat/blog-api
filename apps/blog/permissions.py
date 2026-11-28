from rest_framework import permissions


class PostWritePermission(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.method == "DELETE":
            return bool(request.user.is_staff or obj.author == request.user)
        return bool(obj.author == request.user)