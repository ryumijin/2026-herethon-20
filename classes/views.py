from django.db.models import Q
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import decorators, permissions, response, status, viewsets

from reservations.models import Attendance, Reservation
from .models import Class, ClassImage, ClassSchedule, Notice, Review, SavedClass, Sport
from .permissions import IsClassHostOrAdmin, IsVerifiedAthleteOrAdmin
from .serializers import (
    AttendanceManageSerializer,
    ClassDetailSerializer,
    ClassImageSerializer,
    ClassListSerializer,
    ClassReservationManageSerializer,
    ClassScheduleSerializer,
    NoticeSerializer,
    ReviewSerializer,
    SavedClassSerializer,
    SportSerializer,
)


class SportViewSet(viewsets.ModelViewSet):
    queryset = Sport.objects.all().order_by('name')
    serializer_class = SportSerializer
    search_fields = ('name',)

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [permissions.AllowAny()]
        return [permissions.IsAdminUser()]


@extend_schema_view(
    list=extend_schema(summary='모집 중 클래스 목록/검색/필터'),
    retrieve=extend_schema(summary='클래스 상세 조회'),
    create=extend_schema(summary='선수 인증 완료 사용자 클래스 개설'),
)
class ClassViewSet(viewsets.ModelViewSet):
    queryset = (
        Class.objects.select_related('host', 'sport')
        .prefetch_related('images', 'schedules')
        .all()
    )
    filterset_fields = ('sport', 'level', 'status')
    search_fields = ('title', 'description', 'location', 'sport__name')
    ordering_fields = ('created_at', 'price', 'capacity')
    ordering = ('-created_at',)

    def get_serializer_class(self):
        if self.action == 'list':
            return ClassListSerializer
        return ClassDetailSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [permissions.AllowAny()]
        if self.action in ('create',):
            return [IsVerifiedAthleteOrAdmin()]
        return [permissions.IsAuthenticated(), IsClassHostOrAdmin()]

    def get_queryset(self):
        queryset = super().get_queryset()

        if self.action == 'list':
            queryset = queryset.filter(status=Class.Status.OPEN)

        mine = self.request.query_params.get('mine')
        if mine == 'true' and self.request.user.is_authenticated:
            queryset = queryset.filter(host=self.request.user)

        q = self.request.query_params.get('q')
        if q:
            queryset = queryset.filter(
                Q(title__icontains=q)
                | Q(description__icontains=q)
                | Q(location__icontains=q)
                | Q(sport__name__icontains=q)
            )

        region = self.request.query_params.get('region')
        if region:
            queryset = queryset.filter(location__icontains=region)

        return queryset

    def perform_create(self, serializer):
        serializer.save(host=self.request.user)

    @decorators.action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def mine(self, request):
        queryset = self.filter_queryset(self.get_queryset().filter(host=request.user))
        serializer = ClassListSerializer(queryset, many=True)
        return response.Response(serializer.data)

    @decorators.action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated, IsClassHostOrAdmin])
    def publish(self, request, pk=None):
        class_obj = self.get_object()
        class_obj.status = Class.Status.OPEN
        class_obj.save(update_fields=['status', 'updated_at'])
        return response.Response(ClassDetailSerializer(class_obj).data)

    @decorators.action(detail=True, methods=['get'], permission_classes=[permissions.IsAuthenticated, IsClassHostOrAdmin])
    def reservations(self, request, pk=None):
        class_obj = self.get_object()
        queryset = class_obj.reservations.select_related('user', 'schedule')
        serializer = ClassReservationManageSerializer(queryset, many=True)
        return response.Response(serializer.data)

    @decorators.action(detail=True, methods=['get'], permission_classes=[permissions.IsAuthenticated, IsClassHostOrAdmin])
    def attendance(self, request, pk=None):
        class_obj = self.get_object()
        queryset = Attendance.objects.select_related('reservation__user', 'reservation__class_obj').filter(
            reservation__class_obj=class_obj
        )
        serializer = AttendanceManageSerializer(queryset, many=True)
        return response.Response(serializer.data)


class ClassImageViewSet(viewsets.ModelViewSet):
    serializer_class = ClassImageSerializer
    queryset = ClassImage.objects.select_related('class_obj', 'class_obj__host').all()

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsClassHostOrAdmin()]

    def get_queryset(self):
        queryset = super().get_queryset()
        class_id = self.request.query_params.get('class_id')
        if class_id:
            queryset = queryset.filter(class_obj_id=class_id)
        return queryset

    def perform_create(self, serializer):
        self.check_object_permissions(self.request, serializer.validated_data['class_obj'])
        serializer.save()


class ClassScheduleViewSet(viewsets.ModelViewSet):
    serializer_class = ClassScheduleSerializer
    queryset = ClassSchedule.objects.select_related('class_obj', 'class_obj__host').all()

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsClassHostOrAdmin()]

    def get_queryset(self):
        queryset = super().get_queryset()
        class_id = self.request.query_params.get('class_id')
        if class_id:
            queryset = queryset.filter(class_obj_id=class_id)
        return queryset

    def perform_create(self, serializer):
        self.check_object_permissions(self.request, serializer.validated_data['class_obj'])
        serializer.save()


class NoticeViewSet(viewsets.ModelViewSet):
    serializer_class = NoticeSerializer
    queryset = Notice.objects.select_related('class_obj', 'class_obj__host').all()

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsClassHostOrAdmin()]

    def get_queryset(self):
        queryset = super().get_queryset()
        class_id = self.request.query_params.get('class_id')
        if class_id:
            queryset = queryset.filter(class_obj_id=class_id)
        return queryset

    def perform_create(self, serializer):
        self.check_object_permissions(self.request, serializer.validated_data['class_obj'])
        serializer.save()


class ReviewViewSet(viewsets.ModelViewSet):
    serializer_class = ReviewSerializer
    queryset = Review.objects.select_related('user', 'class_obj').all()
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        queryset = super().get_queryset()
        class_id = self.request.query_params.get('class_id')
        if class_id:
            queryset = queryset.filter(class_obj_id=class_id)
        return queryset


class SavedClassViewSet(viewsets.ModelViewSet):
    serializer_class = SavedClassSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return SavedClass.objects.none()
        return SavedClass.objects.select_related('class_obj', 'class_obj__sport', 'class_obj__host').filter(
            user=self.request.user
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return response.Response(status=status.HTTP_204_NO_CONTENT)
