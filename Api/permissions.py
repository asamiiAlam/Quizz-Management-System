from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAdmin(BasePermission):

    message = "Only admins can perform this action."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == "Admin"
        )


class QuizzPermission(BasePermission):
   
    def has_permission(self, request, view):
        if request.method in ["GET", "POST"]:
            return True
        return request.user.is_authenticated and request.user.role == "Admin"
    

    def has_object_permission(self, request, view, obj):
        if obj.created_by == request.user or request.user.is_superuser:
            return True

        return False

class Question_Creation_Permission(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_authenticated  and request.user.role == "Admin"
    def has_object_permission(self, request, view, obj):
        return obj.created_by == request.user or request.user.is_superuser

