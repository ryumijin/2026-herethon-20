from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import AthleteVerification, User


# CustomUserAdmin: 기본 UserAdmin을 상속받아 커스텀 User 모델에 맞게 관리자 페이지를 설정하는 클래스
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    model = User
    
    # 1. 목록 화면(List View) 설정
    list_display = ('email', 'nickname', 'role', 'is_verified_athlete', 'is_staff') # 목록에 표시할 필드들
    list_filter = ('role', 'is_verified_athlete', 'is_staff', 'is_active')         # 우측 측면에 적용할 필터 조건들
    ordering = ('email',)                                                         # 기본 정렬 기준 (이메일 오름차순)
    search_fields = ('email', 'nickname')                                         # 검색창에서 검색 가능하게 할 필드들
    
    # 2. 상세 수정 화면(Detail View) 설정 (섹션별로 필드를 그룹화)
    fieldsets = (
        (None, {'fields': ('email', 'password')}), # 계정 기본 정보
        ('프로필', {'fields': ('nickname', 'profile_image', 'region')}), # 사용자 프로필 정보
        ('역할', {'fields': ('role', 'is_verified_athlete')}), # 서비스 내 역할 및 운동선수 인증 여부
        (
            '권한',
            {
                'fields': (
                    'is_active',
                    'is_staff',
                    'is_superuser',
                    'groups',
                    'user_permissions',
                )
            },
        ), # 관리자 권한 및 그룹 설정
        ('주요 일자', {'fields': ('last_login', 'date_joined')}), # 로그인 및 가입 일자 (읽기 전용/조회용)
    )
    
    # 3. 신규 생성 화면(Add View) 설정 (유저 등록 시 필수 입력할 필드들)
    add_fieldsets = (
        (
            None,
            {
                'classes': ('wide',),
                'fields': (
                    'email',
                    'nickname',
                    'password1', # 비밀번호 입력
                    'password2', # 비밀번호 확인
                    'role',
                    'is_staff',
                ),
            },
        ),
    )


# AthleteVerification 모델을 기본 설정으로 Admin에 등록
admin.site.register(AthleteVerification)

# Register your models here.