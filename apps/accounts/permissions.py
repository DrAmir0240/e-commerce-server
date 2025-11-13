from rest_framework import permissions


class IsAdminUser(permissions.BasePermission):
    """Permission check for admin users"""
    
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.is_admin_user
        )

