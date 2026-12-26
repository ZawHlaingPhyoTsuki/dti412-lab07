from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsStudentOrReadOnly(BasePermission):
    """Read for any authenticated user; write only on the student's own requests."""

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in SAFE_METHODS:
            return True
        # staff can manage; students can manage their own requests
        return request.user.is_staff or hasattr(request.user, 'student_profile')

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        if request.user.is_staff:
            return True
        profile = getattr(request.user, 'student_profile', None)
        return profile is not None and obj.student_id == profile.id
