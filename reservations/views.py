from django.db import transaction
from rest_framework import decorators, permissions, response, status, viewsets

from classes.permissions import IsClassHostOrAdmin
from .models import Attendance, Reservation
from .serializers import AttendanceSerializer, ReservationSerializer, ReservationStatusSerializer


class ReservationViewSet(viewsets.ModelViewSet):
    serializer_class = ReservationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Reservation.objects.none()
        queryset = Reservation.objects.select_related('user', 'class_obj', 'schedule')
        user = self.request.user
        if user.is_staff:
            return queryset
        return queryset.filter(user=user)

    def get_serializer_class(self):
        if self.action in ('partial_update', 'update'):
            return ReservationStatusSerializer
        return ReservationSerializer

    @decorators.action(detail=True, methods=['post'])
    @transaction.atomic
    def cancel(self, request, pk=None):
        reservation = self.get_object()
        if reservation.status == Reservation.Status.CANCELED:
            return response.Response({'detail': '이미 취소된 예약입니다.'}, status=status.HTTP_400_BAD_REQUEST)

        schedule = reservation.schedule
        reservation.status = Reservation.Status.CANCELED
        reservation.save(update_fields=['status'])
        if schedule.current_participants > 0:
            schedule.current_participants -= 1
            schedule.save(update_fields=['current_participants'])

        return response.Response(ReservationSerializer(reservation).data)


class AttendanceViewSet(viewsets.ModelViewSet):
    serializer_class = AttendanceSerializer
    permission_classes = [permissions.IsAuthenticated, IsClassHostOrAdmin]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Attendance.objects.none()
        queryset = Attendance.objects.select_related(
            'reservation',
            'reservation__user',
            'reservation__class_obj',
            'reservation__class_obj__host',
            'reservation__schedule',
        )
        user = self.request.user
        if user.is_staff:
            return queryset
        return queryset.filter(reservation__class_obj__host=user)
