from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.db import models


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('이메일은 필수입니다.')

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('role', User.Role.ADMIN)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('슈퍼유저는 is_staff=True여야 합니다.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('슈퍼유저는 is_superuser=True여야 합니다.')

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    class Role(models.TextChoices):
        USER = 'USER', '일반 사용자'
        ATHLETE = 'ATHLETE', '선수'
        ADMIN = 'ADMIN', '관리자'

    username = None
    email = models.EmailField('이메일', unique=True)
    nickname = models.CharField('닉네임', max_length=50, unique=True)
    profile_image = models.URLField('프로필 이미지', max_length=500, blank=True)
    region = models.CharField('활동 지역', max_length=100, blank=True)
    role = models.CharField(
        '역할', max_length=10, choices=Role.choices, default=Role.USER
    )
    is_verified_athlete = models.BooleanField('선수 인증 여부', default=False)
    created_at = models.DateTimeField('가입일', auto_now_add=True)
    updated_at = models.DateTimeField('수정일', auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nickname']

    def __str__(self):
        return self.nickname


class AthleteVerification(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', '검토 중'
        APPROVED = 'APPROVED', '승인'
        REJECTED = 'REJECTED', '반려'

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='athlete_verification'
    )
    sport = models.CharField('종목', max_length=100)
    organization = models.CharField('소속', max_length=200, blank=True)
    career_period = models.CharField('활동 기간', max_length=100)
    career_description = models.TextField('주요 경력')
    proof_file = models.FileField('증빙 자료', upload_to='athlete_proofs/')
    status = models.CharField(
        '상태', max_length=10, choices=Status.choices, default=Status.PENDING
    )
    submitted_at = models.DateTimeField('신청일', auto_now_add=True)
    reviewed_at = models.DateTimeField('검토일', null=True, blank=True)

    def __str__(self):
        return f'{self.user.nickname} - {self.get_status_display()}'

# Create your models here.
