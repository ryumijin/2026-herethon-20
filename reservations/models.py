from django.conf import settings
from django.db import models

from classes.models import Class, ClassSchedule


class Reservation(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', '대기'
        CONFIRMED = 'CONFIRMED', '예약 확정'
        CANCELED = 'CANCELED', '예약 취소'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reservations',
    )
    class_obj = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name='reservations',
        db_column='class_id',
    )
    schedule = models.ForeignKey(
        ClassSchedule, on_delete=models.CASCADE, related_name='reservations'
    )
    status = models.CharField(
        '상태', max_length=10, choices=Status.choices, default=Status.PENDING
    )
    reserved_at = models.DateTimeField('예약일', auto_now_add=True)

    class Meta:
        ordering = ['-reserved_at']
        constraints = [
            # 취소된 예약은 제외하고, 활성 상태(대기/확정) 예약만 사용자·일정별로 유일해야 한다.
            # (취소 후 재예약 시 새 Reservation 행을 만들기 때문에 CANCELED 행은 여러 개 남을 수 있다.)
            models.UniqueConstraint(
                fields=['user', 'schedule'],
                condition=~models.Q(status='CANCELED'),
                name='unique_active_user_schedule_reservation',
            )
        ]

    def __str__(self):
        return f'{self.user} - {self.class_obj}'


class Attendance(models.Model):
    class Status(models.TextChoices):
        ATTENDED = 'ATTENDED', '출석'
        ABSENT = 'ABSENT', '결석'

    reservation = models.ForeignKey(
        Reservation, on_delete=models.CASCADE, related_name='attendances'
    )
    session_number = models.PositiveIntegerField('회차', default=1)
    status = models.CharField('상태', max_length=10, choices=Status.choices)
    checked_at = models.DateTimeField('확인 시간', auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['reservation', 'session_number'], name='unique_reservation_session'
            )
        ]

    def __str__(self):
        return f'{self.reservation} - {self.get_status_display()}'

# Create your models here.
