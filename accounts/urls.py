from django.urls import path
from . import views

urlpatterns = [
    # 1. 인증 및 기본 계정 관련 기능
    path('signup/', views.signup, name='signup'),
    path('login/', views.login, name='login'),    # 로그인 주소
    path('logout/', views.logout, name='logout'),  # 로그아웃 주소
    path('me/', views.me, name='me'),
    
    # 2. 선수(강사) 자격 인증 관련 기능
    path(
        'athlete-verification/guide/',
        views.athlete_verification_guide,
        name='athlete-verification-guide',
    ),
    path(
        'athlete-verification/',
        views.athlete_verification,
        name='athlete-verification',
    ),
    path(
        'athlete-verification/approve/',
        views.athlete_verification_approve,
        name='athlete-verification-approve',
    ),
]