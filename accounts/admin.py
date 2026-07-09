from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import AthleteVerification, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    model = User
    list_display = ('email', 'nickname', 'role', 'is_verified_athlete', 'is_staff')
    list_filter = ('role', 'is_verified_athlete', 'is_staff', 'is_active')
    ordering = ('email',)
    search_fields = ('email', 'nickname')
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('프로필', {'fields': ('nickname', 'profile_image', 'region')}),
        ('역할', {'fields': ('role', 'is_verified_athlete')}),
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
        ),
        ('주요 일자', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (
            None,
            {
                'classes': ('wide',),
                'fields': (
                    'email',
                    'nickname',
                    'password1',
                    'password2',
                    'role',
                    'is_staff',
                ),
            },
        ),
    )


admin.site.register(AthleteVerification)

# Register your models here.
