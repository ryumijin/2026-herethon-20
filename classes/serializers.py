from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from reservations.models import Attendance, Reservation
from .models import Class, ClassImage, ClassSchedule, Notice, Review, SavedClass, Sport


class SportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sport
        fields = ('id', 'name')


class ClassImageSerializer(serializers.ModelSerializer):
    class_id = serializers.PrimaryKeyRelatedField(
        source='class_obj', queryset=Class.objects.all(), write_only=True
    )

    class Meta:
        model = ClassImage
        fields = ('id', 'class_id', 'image_url', 'order')
        read_only_fields = ('id',)


class ClassScheduleSerializer(serializers.ModelSerializer):
    class_id = serializers.PrimaryKeyRelatedField(
        source='class_obj', queryset=Class.objects.all(), write_only=True
    )
    remaining_participants = serializers.SerializerMethodField()

    class Meta:
        model = ClassSchedule
        fields = (
            'id',
            'class_id',
            'start_time',
            'end_time',
            'max_participants',
            'current_participants',
            'remaining_participants',
        )
        read_only_fields = ('id', 'current_participants', 'remaining_participants')

    def get_remaining_participants(self, obj) -> int:
        return max(obj.max_participants - obj.current_participants, 0)

    def validate(self, attrs):
        start_time = attrs.get('start_time', getattr(self.instance, 'start_time', None))
        end_time = attrs.get('end_time', getattr(self.instance, 'end_time', None))
        if start_time and end_time and end_time <= start_time:
            raise serializers.ValidationError('종료 시간은 시작 시간보다 늦어야 합니다.')
        return attrs


class ClassListSerializer(serializers.ModelSerializer):
    sport = SportSerializer(read_only=True)
    host_nickname = serializers.CharField(source='host.nickname', read_only=True)
    thumbnail = serializers.SerializerMethodField()
    next_schedule = serializers.SerializerMethodField()
    remaining_participants = serializers.SerializerMethodField()

    class Meta:
        model = Class
        fields = (
            'id',
            'title',
            'sport',
            'host_nickname',
            'level',
            'location',
            'price',
            'capacity',
            'status',
            'thumbnail',
            'next_schedule',
            'remaining_participants',
            'created_at',
        )

    def get_thumbnail(self, obj) -> str | None:
        image = obj.images.first()
        return image.image_url if image else None

    @extend_schema_field(ClassScheduleSerializer)
    def get_next_schedule(self, obj):
        schedule = obj.schedules.first()
        return ClassScheduleSerializer(schedule).data if schedule else None

    def get_remaining_participants(self, obj) -> int:
        schedule = obj.schedules.first()
        if not schedule:
            return obj.capacity
        return max(schedule.max_participants - schedule.current_participants, 0)


class ClassDetailSerializer(serializers.ModelSerializer):
    sport = SportSerializer(read_only=True)
    sport_id = serializers.PrimaryKeyRelatedField(
        source='sport', queryset=Sport.objects.all(), write_only=True
    )
    host_nickname = serializers.CharField(source='host.nickname', read_only=True)
    host_career = serializers.CharField(source='host.athlete_verification.career_description', read_only=True)
    images = ClassImageSerializer(many=True, read_only=True)
    schedules = ClassScheduleSerializer(many=True, read_only=True)

    class Meta:
        model = Class
        fields = (
            'id',
            'host_nickname',
            'host_career',
            'sport',
            'sport_id',
            'title',
            'description',
            'curriculum',
            'level',
            'target',
            'price',
            'location',
            'capacity',
            'status',
            'images',
            'schedules',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'host_nickname', 'host_career', 'sport', 'created_at', 'updated_at')


class NoticeSerializer(serializers.ModelSerializer):
    class_id = serializers.PrimaryKeyRelatedField(
        source='class_obj', queryset=Class.objects.all(), write_only=True
    )

    class Meta:
        model = Notice
        fields = ('id', 'class_id', 'title', 'content', 'created_at')
        read_only_fields = ('id', 'created_at')


class ReviewSerializer(serializers.ModelSerializer):
    user_nickname = serializers.CharField(source='user.nickname', read_only=True)
    class_id = serializers.PrimaryKeyRelatedField(
        source='class_obj', queryset=Class.objects.all(), write_only=True
    )

    class Meta:
        model = Review
        fields = ('id', 'user_nickname', 'class_id', 'rating', 'content', 'created_at')
        read_only_fields = ('id', 'user_nickname', 'created_at')

    def create(self, validated_data):
        return Review.objects.create(user=self.context['request'].user, **validated_data)


class SavedClassSerializer(serializers.ModelSerializer):
    class_id = serializers.PrimaryKeyRelatedField(
        source='class_obj', queryset=Class.objects.all(), write_only=True
    )
    class_info = ClassListSerializer(source='class_obj', read_only=True)

    class Meta:
        model = SavedClass
        fields = ('id', 'class_id', 'class_info', 'created_at')
        read_only_fields = ('id', 'class_info', 'created_at')

    def create(self, validated_data):
        return SavedClass.objects.create(user=self.context['request'].user, **validated_data)


class ClassReservationManageSerializer(serializers.ModelSerializer):
    user_nickname = serializers.CharField(source='user.nickname', read_only=True)
    schedule_start_time = serializers.DateTimeField(source='schedule.start_time', read_only=True)

    class Meta:
        model = Reservation
        fields = ('id', 'user_nickname', 'schedule', 'schedule_start_time', 'status', 'reserved_at')
        read_only_fields = ('id', 'user_nickname', 'schedule', 'schedule_start_time', 'reserved_at')


class AttendanceManageSerializer(serializers.ModelSerializer):
    reservation_user_nickname = serializers.CharField(source='reservation.user.nickname', read_only=True)
    class_title = serializers.CharField(source='reservation.class_obj.title', read_only=True)

    class Meta:
        model = Attendance
        fields = ('id', 'reservation', 'reservation_user_nickname', 'class_title', 'status', 'checked_at')
        read_only_fields = ('id', 'reservation_user_nickname', 'class_title', 'checked_at')
