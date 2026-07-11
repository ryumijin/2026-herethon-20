from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from classes.models import Class, ClassSchedule
from .forms import AttendanceStatusForm, ReservationForm, ReservationStatusForm
from .models import Attendance, Reservation


def _own(user, obj):
    return user.is_staff or obj.user_id == user.id


def _host(user, attendance):
    return user.is_staff or attendance.reservation.class_obj.host_id == user.id


@login_required
@require_http_methods(['GET', 'POST'])
def reservations(request):
    form = ReservationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            schedule = get_object_or_404(ClassSchedule.objects.select_for_update().select_related('class_obj'), pk=form.cleaned_data['schedule_id'])
            if schedule.class_obj.status != Class.Status.OPEN:
                form.add_error(None, '모집 중인 클래스만 예약할 수 있습니다.')
            elif schedule.current_participants >= schedule.max_participants:
                form.add_error(None, '예약 가능한 잔여 인원이 없습니다.')
            elif Reservation.objects.filter(user=request.user, schedule=schedule).exclude(status=Reservation.Status.CANCELED).exists():
                form.add_error(None, '이미 예약한 일정입니다.')
            else:
                obj, _ = Reservation.objects.get_or_create(user=request.user, schedule=schedule, defaults={'class_obj': schedule.class_obj})
                obj.class_obj = schedule.class_obj
                obj.status = Reservation.Status.CONFIRMED
                obj.save()
                schedule.current_participants += 1
                schedule.save(update_fields=['current_participants'])
                Attendance.objects.get_or_create(reservation=obj, defaults={'status': Attendance.Status.ABSENT})
                messages.success(request, '예약이 완료되었습니다.')
                return redirect('reservation-detail', pk=obj.pk)
    qs = Reservation.objects.select_related('user', 'class_obj', 'schedule')
    if not request.user.is_staff:
        qs = qs.filter(user=request.user)
    return render(request, 'reservations/reservation_list.html', {'reservations': qs, 'form': form})


@login_required
@require_http_methods(['GET', 'POST'])
def reservation_detail(request, pk):
    obj = get_object_or_404(Reservation.objects.select_related('class_obj', 'schedule'), pk=pk)
    if not _own(request.user, obj):
        messages.error(request, '권한이 없습니다.')
        return redirect('reservation-list')
    if request.POST.get('_method') == 'DELETE':
        obj.delete()
        return redirect('reservation-list')
    form = ReservationStatusForm(request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('reservation-detail', pk=pk)
    return render(request, 'reservations/reservation_detail.html', {'reservation': obj, 'form': form})


@login_required
@require_http_methods(['POST'])
@transaction.atomic
def cancel_reservation(request, pk):
    obj = get_object_or_404(Reservation.objects.select_for_update().select_related('schedule'), pk=pk)
    if not _own(request.user, obj):
        messages.error(request, '권한이 없습니다.')
    elif obj.status == Reservation.Status.CANCELED:
        messages.info(request, '이미 취소된 예약입니다.')
    else:
        obj.status = Reservation.Status.CANCELED
        obj.save(update_fields=['status'])
        if obj.schedule.current_participants > 0:
            obj.schedule.current_participants -= 1
            obj.schedule.save(update_fields=['current_participants'])
        messages.success(request, '예약을 취소했습니다.')
    return redirect('reservation-list')


@login_required
def attendances(request):
    qs = Attendance.objects.select_related('reservation__user', 'reservation__class_obj', 'reservation__schedule')
    if not request.user.is_staff:
        qs = qs.filter(reservation__class_obj__host=request.user)
    return render(request, 'reservations/attendance_list.html', {'attendances': qs})


@login_required
@require_http_methods(['GET', 'POST'])
def attendance_detail(request, pk):
    obj = get_object_or_404(Attendance.objects.select_related('reservation__user', 'reservation__class_obj', 'reservation__schedule'), pk=pk)
    if not _host(request.user, obj):
        messages.error(request, '클래스 개설자만 관리할 수 있습니다.')
        return redirect('attendance-list')
    if request.POST.get('_method') == 'DELETE':
        obj.delete()
        return redirect('attendance-list')
    form = AttendanceStatusForm(request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('attendance-detail', pk=pk)
    return render(request, 'reservations/attendance_detail.html', {'attendance': obj, 'form': form})
