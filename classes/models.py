from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Sport(models.Model):
    name = models.CharField('종목명', max_length=100, unique=True)

    def __str__(self):
        return self.name


class Class(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'DRAFT', '작성 중'
        OPEN = 'OPEN', '모집 중'
        CLOSED = 'CLOSED', '모집 마감'
        FINISHED = 'FINISHED', '진행 완료'

    host = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='hosted_classes',
    )
    sport = models.ForeignKey(
        Sport, on_delete=models.PROTECT, related_name='classes'
    )
    title = models.CharField('제목', max_length=200)
    one_line_intro = models.CharField('한 줄 소개', max_length=255, blank=True, default='')
    description = models.TextField('소개')
    curriculum = models.TextField('커리큘럼')
    level = models.CharField('난이도', max_length=50)
    target = models.CharField('참여 대상', max_length=200, blank=True, default='')
    price = models.PositiveIntegerField('가격')
    location = models.CharField('장소', max_length=255)
    capacity = models.PositiveIntegerField(
        '정원', validators=[MinValueValidator(1)]
    )
    status = models.CharField(
        '상태', max_length=10, choices=Status.choices, default=Status.DRAFT
    )
    created_at = models.DateTimeField('생성일', auto_now_add=True)
    updated_at = models.DateTimeField('수정일', auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class ClassImage(models.Model):
    class_obj = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name='images',
        db_column='class_id',
    )
    image_url = models.URLField('이미지 URL', max_length=500, blank=True, default='')
    image = models.ImageField('업로드한 이미지', upload_to='class_images/', blank=True, null=True)
    order = models.PositiveIntegerField('노출 순서', default=0)

    class Meta:
        ordering = ['order', 'id']
        constraints = [
            models.UniqueConstraint(
                fields=['class_obj', 'order'], name='unique_class_image_order'
            )
        ]

    @property
    def display_url(self):
        """직접 업로드한 이미지가 있으면 그걸, 없으면 기존 image_url을 사용한다."""
        if self.image:
            return self.image.url
        return self.image_url


class ClassSchedule(models.Model):
    class_obj = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name='schedules',
        db_column='class_id',
    )
    start_time = models.DateTimeField('시작 시간')
    end_time = models.DateTimeField('종료 시간')
    max_participants = models.PositiveIntegerField(
        '최대 참여 인원', validators=[MinValueValidator(1)]
    )
    current_participants = models.PositiveIntegerField('현재 참여 인원', default=0)

    class Meta:
        ordering = ['start_time']
        constraints = [
            models.CheckConstraint(
                condition=models.Q(end_time__gt=models.F('start_time')),
                name='schedule_end_after_start',
            ),
            models.CheckConstraint(
                condition=models.Q(
                    current_participants__lte=models.F('max_participants')
                ),
                name='schedule_participants_within_limit',
            ),
        ]

    def __str__(self):
        return f'{self.class_obj.title} ({self.start_time:%Y-%m-%d %H:%M})'


class Review(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews',
    )
    class_obj = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name='reviews',
        db_column='class_id',
    )
    rating = models.PositiveSmallIntegerField(
        '평점', validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    content = models.TextField('내용')
    created_at = models.DateTimeField('작성일', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'class_obj'], name='unique_user_class_review'
            )
        ]


class SavedClass(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='saved_classes',
    )
    class_obj = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name='saved_by',
        db_column='class_id',
    )
    created_at = models.DateTimeField('저장일', auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'class_obj'], name='unique_saved_class'
            )
        ]


class Notice(models.Model):
    class_obj = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name='notices',
        db_column='class_id',
    )
    title = models.CharField('제목', max_length=200)
    content = models.TextField('내용')
    created_at = models.DateTimeField('작성일', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

# Create your models here.
