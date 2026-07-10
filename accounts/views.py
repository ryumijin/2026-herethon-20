from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

from config.api import auth_required, error, json_body, model_errors
from .models import AthleteVerification

User = get_user_model()


def user_data(user):
    return {
        'id': user.id,
        'email': user.email,
        'nickname': user.nickname,
        'profile_image': user.profile_image,
        'region': user.region,
        'role': user.role,
        'is_verified_athlete': user.is_verified_athlete,
        'created_at': user.created_at.isoformat(),
        'updated_at': user.updated_at.isoformat(),
    }


def verification_data(item):
    return {
        'id': item.id,
        'user': str(item.user),
        'sport': item.sport,
        'organization': item.organization,
        'career_period': item.career_period,
        'career_description': item.career_description,
        'proof_file': item.proof_file.url if item.proof_file else None,
        'status': item.status,
        'submitted_at': item.submitted_at.isoformat(),
        'reviewed_at': item.reviewed_at.isoformat() if item.reviewed_at else None,
    }


@require_http_methods(['POST'])
def signup(request):
    try:
        data = json_body(request)
        password = data.get('password', '')
        if len(password) < 8:
            return error('비밀번호는 8자 이상이어야 합니다.')
        user = User(
            email=data.get('email', ''),
            nickname=data.get('nickname', ''),
            profile_image=data.get('profile_image', ''),
            region=data.get('region', ''),
        )
        user.full_clean(exclude=['password'])
        user.set_password(password)
        user.save()
        return JsonResponse(user_data(user), status=201)
    except (ValidationError, KeyError) as exc:
        return (
            model_errors(exc)
            if isinstance(exc, ValidationError)
            else error('필수 입력값이 없습니다.')
        )


@require_http_methods(['GET', 'PUT', 'PATCH'])
def me(request):
    if denied := auth_required(request):
        return denied
    if request.method != 'GET':
        try:
            data = json_body(request)
            for field in ('nickname', 'profile_image', 'region'):
                if field in data:
                    setattr(request.user, field, data[field])
            request.user.full_clean()
            request.user.save()
        except ValidationError as exc:
            return model_errors(exc)
    return JsonResponse(user_data(request.user))


@require_http_methods(['GET'])
def athlete_verification_guide(request):
    return JsonResponse({
        'required_fields': ['sport', 'career_period', 'career_description', 'proof_file'],
        'optional_fields': ['organization'],
        'statuses': [choice[0] for choice in AthleteVerification.Status.choices],
        'description': '종목, 활동 기간, 소속, 주요 경력과 증빙 자료를 제출하면 관리자가 검토합니다.',
    })


@require_http_methods(['GET', 'POST'])
def athlete_verification(request):
    if denied := auth_required(request):
        return denied
    if request.method == 'GET':
        return JsonResponse(
            [
                verification_data(x)
                for x in AthleteVerification.objects.filter(user=request.user)
            ],
            safe=False,
        )
    if hasattr(request.user, 'athlete_verification'):
        return error('이미 선수 인증 신청 내역이 있습니다.')
    data = request.POST
    proof = request.FILES.get('proof_file')
    if not proof:
        return error('proof_file은 필수입니다.')
    item = AthleteVerification(
        user=request.user,
        sport=data.get('sport', ''),
        organization=data.get('organization', ''),
        career_period=data.get('career_period', ''),
        career_description=data.get('career_description', ''),
        proof_file=proof,
    )
    try:
        item.full_clean()
        item.save()
    except ValidationError as exc:
        return model_errors(exc)
    return JsonResponse(verification_data(item), status=201)
