from django.db import transaction
from rest_framework import serializers

from classes.models import Class, ClassSchedule
from .models import Attendance, Reservation


class ReservationSerializer(serializers.ModelSerializer):
    schedule_id = serializers.PrimaryKeyRelatedField(
        source='schedule', queryset=ClassSchedule.objects.select_related('class_obj').all(), write_only=True
    )
    class_title = serializers.CharField(source='class_obj.title', read_only=True)
    schedule_start_time = serializers.DateTimeField(source='schedule.start_time', read_only=True)
    schedule_end_time = serializers.DateTimeField(source='schedule.end_time', read_only=True)

    class Meta:
        model = Reservation
        fields = (
            'id',
            'schedule_id',
            'class_obj',
            'class_title',
            'schedule',
            'schedule_start_time',
            'schedule_end_time',
            'status',
            'reserved_at',
        )
        read_only_fields = (
            'id',
            'class_obj',
            'class_title',
            'schedule',
            'schedule_start_time',
            'schedule_end_time',
            'status',
            'reserved_at',
        )

    def validate_schedule(self, schedule):
        request = self.context['request']
        if schedule.class_obj.status != Class.Status.OPEN:
            raise serializers.ValidationError('모집 중인 클래스만 예약할 수 있습니다.')
        if schedule.current_participants >= schedule.max_participants:
            raise serializers.ValidationError('예약 가능한 잔여 인원이 없습니다.')
        if Reservation.objects.filter(user=request.user, schedule=schedule).exclude(status=Reservation.Status.CANCELED).exists():
            raise serializers.ValidationError('이미 예약한 일정입니다.')
        return schedule

    @transaction.atomic
    def create(self, validated_data):
        schedule = ClassSchedule.objects.select_for_update().get(pk=validated_data['schedule'].pk)
        self.validate_schedule(schedule)
        schedule.current_participants += 1
        schedule.save(update_fields=['current_participants'])

        reservation = Reservation.objects.create(
            user=self.context['request'].user,
            class_obj=schedule.class_obj,
            schedule=schedule,
            status=Reservation.Status.CONFIRMED,
        )
        Attendance.objects.create(reservation=reservation, status=Attendance.Status.ABSENT)
        return reservation


class ReservationStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = ('status',)


class AttendanceSerializer(serializers.ModelSerializer):
    reservation_user_nickname = serializers.CharField(source='reservation.user.nickname', read_only=True)
    class_title = serializers.CharField(source='reservation.class_obj.title', read_only=True)
    schedule_start_time = serializers.DateTimeField(source='reservation.schedule.start_time', read_only=True)

    class Meta:
        model = Attendance
        fields = (
            'id',
            'reservation',
            'reservation_user_nickname',
            'class_title',
            'schedule_start_time',
            'status',
            'checked_at',
        )
        read_only_fields = (
            'id',
            'reservation',
            'reservation_user_nickname',
            'class_title',
            'schedule_start_time',
            'checked_at',
        )
