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
            models.UniqueConstraint(
                fields=['user', 'schedule'], name='unique_user_schedule_reservation'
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
