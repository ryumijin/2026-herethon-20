import json
from datetime import date, datetime
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.http import JsonResponse


def json_body(request):
    if not request.body:
        return {}
    try:
        return json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ValidationError('올바른 JSON 형식이 아닙니다.')


def error(detail, status=400):
    return JsonResponse({'detail': detail}, status=status)


def method_not_allowed(methods):
    response = error('허용되지 않은 요청 방식입니다.', 405)
    response['Allow'] = ', '.join(methods)
    return response


def auth_required(request):
    return None if request.user.is_authenticated else error('로그인이 필요합니다.', 401)


def admin_required(request):
    if not request.user.is_authenticated:
        return error('로그인이 필요합니다.', 401)
    return None if request.user.is_staff else error('관리자 권한이 필요합니다.', 403)


def model_errors(exc):
    if hasattr(exc, 'message_dict'):
        return JsonResponse(exc.message_dict, status=400)
    return error('; '.join(exc.messages), 400)


def value(value):
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    return value
