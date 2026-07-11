from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import AthleteVerificationForm, ProfileForm, SignupForm
from .models import AthleteVerification


@require_http_methods(['GET', 'POST'])
def signup(request):
    form = SignupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, '회원가입이 완료되었습니다.')
        return redirect('me')
    return render(request, 'accounts/signup.html', {'form': form})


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
    return render(request, 'accounts/athlete_verification.html', {'form': form, 'verification': item})
