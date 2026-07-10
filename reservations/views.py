from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_http_methods

from classes.models import Class, ClassSchedule
from config.api import auth_required, error, json_body, model_errors
from .models import Attendance, Reservation

def reservation_data(x):
    return {
        'id': x.id,
        'schedule_id': x.schedule_id,
        'class_obj': x.class_obj_id,
        'class_title': x.class_obj.title,
        'schedule': x.schedule_id,
        'schedule_start_time': x.schedule.start_time.isoformat(),
        'schedule_end_time': x.schedule.end_time.isoformat(),
        'status': x.status,
        'reserved_at': x.reserved_at.isoformat(),
    }


def attendance_data(x):
    return {
        'id': x.id,
        'reservation': x.reservation_id,
        'reservation_user_nickname': x.reservation.user.nickname,
        'class_title': x.reservation.class_obj.title,
        'schedule_start_time': x.reservation.schedule.start_time.isoformat(),
        'status': x.status,
        'checked_at': x.checked_at.isoformat(),
    }


def own_reservation(request, x):
    return request.user.is_staff or x.user_id == request.user.id


def host_allowed(request, x):
    return request.user.is_staff or x.reservation.class_obj.host_id == request.user.id

@require_http_methods(['GET', 'POST'])
def reservations(request):
    if denied := auth_required(request):
        return denied
    if request.method == 'GET':
        qs = Reservation.objects.select_related('user', 'class_obj', 'schedule')
        qs = qs if request.user.is_staff else qs.filter(user=request.user)
        return JsonResponse([reservation_data(x) for x in qs], safe=False)
    try:
        schedule_id = json_body(request).get('schedule_id')
        with transaction.atomic():
            schedule = get_object_or_404(
                ClassSchedule.objects.select_for_update().select_related('class_obj'),
                pk=schedule_id,
            )
            if schedule.class_obj.status != Class.Status.OPEN:
                return error('모집 중인 클래스만 예약할 수 있습니다.')
            if schedule.current_participants >= schedule.max_participants:
                return error('예약 가능한 잔여 인원이 없습니다.')
            if (
                Reservation.objects.filter(user=request.user, schedule=schedule)
                .exclude(status=Reservation.Status.CANCELED)
                .exists()
            ):
                return error('이미 예약한 일정입니다.')
            reservation = Reservation.objects.filter(
                user=request.user, schedule=schedule
            ).first()
            if reservation:
                reservation.status = Reservation.Status.CONFIRMED
                reservation.class_obj = schedule.class_obj
                reservation.save()
            else:
                reservation = Reservation.objects.create(
                    user=request.user,
                    class_obj=schedule.class_obj,
                    schedule=schedule,
                    status=Reservation.Status.CONFIRMED,
                )
            schedule.current_participants += 1
            schedule.save(update_fields=['current_participants'])
            Attendance.objects.get_or_create(
                reservation=reservation,
                defaults={'status': Attendance.Status.ABSENT},
            )
        return JsonResponse(reservation_data(reservation), status=201)
    except (ValidationError, IntegrityError) as exc:
        return (
            model_errors(exc)
            if isinstance(exc, ValidationError)
            else error('예약 처리 중 충돌이 발생했습니다.')
        )

@require_http_methods(['GET', 'PUT', 'PATCH', 'DELETE'])
def reservation_detail(request, pk):
    if denied := auth_required(request):
        return denied
    x = get_object_or_404(
        Reservation.objects.select_related('class_obj', 'schedule'), pk=pk
    )
    if not own_reservation(request, x):
        return error('권한이 없습니다.', 403)
    if request.method == 'GET':
        return JsonResponse(reservation_data(x))
    if request.method == 'DELETE':
        x.delete()
        return JsonResponse({}, status=204)
    status = json_body(request).get('status')
    if status not in Reservation.Status.values:
        return error('올바르지 않은 상태입니다.')
    x.status = status
    x.save(update_fields=['status'])
    return JsonResponse(reservation_data(x))

@require_http_methods(['POST'])
@transaction.atomic
def cancel_reservation(request, pk):
    if denied := auth_required(request):
        return denied
    x = get_object_or_404(
        Reservation.objects.select_for_update().select_related(
            'class_obj', 'schedule'
        ),
        pk=pk,
    )
    if not own_reservation(request, x):
        return error('권한이 없습니다.', 403)
    if x.status == Reservation.Status.CANCELED:
        return error('이미 취소된 예약입니다.')
    x.status = Reservation.Status.CANCELED
    x.save(update_fields=['status'])
    if x.schedule.current_participants > 0:
        x.schedule.current_participants -= 1
        x.schedule.save(update_fields=['current_participants'])
    return JsonResponse(reservation_data(x))

@require_http_methods(['GET'])
def attendances(request):
    if denied := auth_required(request):
        return denied
    qs = Attendance.objects.select_related(
        'reservation__user',
        'reservation__class_obj',
        'reservation__schedule',
    )
    qs = (
        qs
        if request.user.is_staff
        else qs.filter(reservation__class_obj__host=request.user)
    )
    return JsonResponse([attendance_data(x) for x in qs], safe=False)

@require_http_methods(['GET', 'PUT', 'PATCH', 'DELETE'])
def attendance_detail(request, pk):
    if denied := auth_required(request):
        return denied
    x = get_object_or_404(
        Attendance.objects.select_related(
            'reservation__user',
            'reservation__class_obj',
            'reservation__schedule',
        ),
        pk=pk,
    )
    if not host_allowed(request, x):
        return error('클래스 개설자만 관리할 수 있습니다.', 403)
    if request.method == 'GET':
        return JsonResponse(attendance_data(x))
    if request.method == 'DELETE':
        x.delete()
        return JsonResponse({}, status=204)
    status = json_body(request).get('status')
    if status not in Attendance.Status.values:
        return error('올바르지 않은 상태입니다.')
    x.status = status
    x.save()
    return JsonResponse(attendance_data(x))
