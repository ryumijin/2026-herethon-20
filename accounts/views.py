from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout  # 이름 충돌 방지 임포트
from django.contrib.auth.forms import AuthenticationForm  # 로그인
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from classes.models import Sport
from classes.views import REGION_CHOICES

from .forms import AthleteVerificationForm, ProfileForm, SignupForm
from .models import AthleteVerification


@require_http_methods(['GET', 'POST'])
def signup(request):
    form = SignupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        auth_login(request, user)  # 회원가입 후 즉시 로그인 처리
        messages.success(request, '회원가입이 완료되었습니다.')
        return redirect('me')
    return render(request, 'accounts/signup.html', {'form': form, 'region_choices': REGION_CHOICES})


# 로그인 함수
@require_http_methods(['GET', 'POST'])
def login(request):
    if request.user.is_authenticated:
        return redirect('me')
    
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        auth_login(request, form.get_user())
        messages.success(request, '로그인되었습니다.')
        return redirect('me')
    return render(request, 'accounts/login.html', {'form': form})


# 로그아웃 함수
@login_required
def logout(request):
    auth_logout(request)
    messages.success(request, '로그아웃되었습니다.')
    return redirect('login')


@login_required
@require_http_methods(['GET', 'POST'])
def me(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, '프로필을 수정했습니다.')
        return redirect('me')
    return render(request, 'accounts/me.html', {'form': form})


def athlete_verification_guide(request):
    return render(request, 'accounts/athlete_verification_guide.html')


@login_required
@require_http_methods(['GET', 'POST'])
def athlete_verification(request):
    item = AthleteVerification.objects.filter(user=request.user).first()
    
    # 중복 신청 철벽 방어 및 흐름 제어
    if request.method == 'POST' and item:
        messages.error(request, '이미 선수 인증 신청 내역이 있습니다.')
        return redirect('athlete-verification')
        
    form = AthleteVerificationForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        item = form.save(commit=False)
        item.user = request.user
        item.save()
        messages.success(request, '선수 인증을 신청했습니다.')
        return redirect('athlete-verification')
        
    sports = Sport.objects.order_by('pk')
    return render(request, 'accounts/athlete_verification.html', {
        'form': form,
        'verification': item,
        'sports': sports,
        'sport_names': list(sports.values_list('name', flat=True)),
    })


@login_required
@require_http_methods(['POST'])
def athlete_verification_approve(request):
    """
    검토 중 화면에서 5초 뒤 자동으로 인증 완료 처리한다 (데모용 자동 승인).
    """
    item = get_object_or_404(
        AthleteVerification, user=request.user, status=AthleteVerification.Status.PENDING
    )
    item.status = AthleteVerification.Status.APPROVED
    item.reviewed_at = timezone.now()
    item.save(update_fields=['status', 'reviewed_at'])

    request.user.is_verified_athlete = True
    request.user.save(update_fields=['is_verified_athlete'])

    return redirect('athlete-verification')