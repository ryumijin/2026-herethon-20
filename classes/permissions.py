from rest_framework import permissions


class IsVerifiedAthleteOrAdmin(permissions.BasePermission):
    message = '선수 인증 완료 사용자만 클래스 개설/관리가 가능합니다.'

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and (user.is_staff or getattr(user, 'is_verified_athlete', False))
        )


class IsClassHostOrAdmin(permissions.BasePermission):
    message = '클래스 개설자만 관리할 수 있습니다.'

    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.is_staff:
            return True
        if hasattr(obj, 'reservation'):
            class_obj = obj.reservation.class_obj
        else:
            class_obj = getattr(obj, 'class_obj', obj)
        return getattr(class_obj, 'host_id', None) == user.id
