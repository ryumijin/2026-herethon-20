from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from classes.models import Class, ClassSchedule
from .forms import AttendanceStatusForm, ReservationForm, ReservationStatusForm
from .models import Attendance, Reservation


# 본인 예약 또는 관리자(Staff)인지 확인
def _own(user, obj):
    return user.is_staff or obj.user_id == user.id


# 클래스 개설자(Host) 또는 관리자(Staff)인지 확인
def _host(user, attendance):
    return user.is_staff or attendance.reservation.class_obj.host_id == user.id


@login_required
@require_http_methods(['GET', 'POST'])
def reservations(request):
    form = ReservationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            # select_for_update()로 동시성 버그 완벽 제어
            schedule = get_object_or_404(
                ClassSchedule.objects.select_for_update().select_related('class_obj'), 
                pk=form.cleaned_data['schedule_id']
            )
            
            # 비즈니스 로직 및 예외 처리 검증
            if schedule.class_obj.status != Class.Status.OPEN:
                form.add_error(None, '모집 중인 클래스만 예약할 수 있습니다.')
            elif schedule.current_participants >= schedule.max_participants:
                form.add_error(None, '예약 가능한 잔여 인원이 없습니다.')
            elif Reservation.objects.filter(user=request.user, schedule=schedule).exclude(status=Reservation.Status.CANCELED).exists():
                form.add_error(None, '이미 예약한 일정입니다.')
            else:
                # 취소 후 재예약 시 기존 객체를 재활용하지 않고 새 객체로 깔끔하게 생성
                obj = Reservation.objects.create(
                    user=request.user,
                    schedule=schedule,
                    class_obj=schedule.class_obj,
                    status=Reservation.Status.CONFIRMED
                )
                
                # 참여 인원수 1 증가 및 반영
                schedule.current_participants += 1
                schedule.save(update_fields=['current_participants'])
                
                # 출석부 데이터 초기 생성 (기본값: 결석)
                Attendance.objects.create(reservation=obj, status=Attendance.Status.ABSENT)
                
                messages.success(request, '예약이 완료되었습니다.')
                return redirect('reservation-detail', pk=obj.pk)
                
    qs = Reservation.objects.select_related('user', 'class_obj', 'schedule')
    if not request.user.is_staff:
        # 내 예약 목록에서는 취소한 예약은 보이지 않는다
        qs = qs.filter(user=request.user).exclude(status=Reservation.Status.CANCELED)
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
        
        # 인원수 차감
        if obj.schedule.current_participants > 0:
            obj.schedule.current_participants -= 1
            obj.schedule.save(update_fields=['current_participants'])
        messages.success(request, '예약을 취소했습니다.')
    return redirect('reservation-list')


@login_required
def attendances(request):
    # 강사(선수) 권한이나 관리자가 아니면 내 정보(마이페이지)로 튕겨내기
    if not (request.user.is_verified_athlete or request.user.is_staff):
        messages.error(request, '강사 전용 메뉴입니다.')
        return redirect('me')
        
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


@login_required
@require_http_methods(['POST'])
def attendance_mark(request):
    """
    회차별 출석 체크: 회차(session_number)에 해당하는 Attendance가 없으면 생성하고, 있으면 상태만 갱신한다.
    """
    reservation = get_object_or_404(Reservation.objects.select_related('class_obj'), pk=request.POST.get('reservation_id'))
    if not (request.user.is_staff or reservation.class_obj.host_id == request.user.id):
        messages.error(request, '클래스 개설자만 관리할 수 있습니다.')
        return redirect('class-attendance', pk=reservation.class_obj_id)

    session_number = request.POST.get('session_number') or 1

    if request.POST.get('_method') == 'DELETE':
        # 미체크로 되돌리기: 기록 자체를 삭제한다 (미체크 = 레코드 없음)
        Attendance.objects.filter(reservation=reservation, session_number=session_number).delete()
    else:
        status = request.POST.get('status')
        if status not in Attendance.Status.values:
            messages.error(request, '잘못된 요청입니다.')
            return redirect('class-attendance', pk=reservation.class_obj_id)
        Attendance.objects.update_or_create(
            reservation=reservation,
            session_number=session_number,
            defaults={'status': status},
        )

    url = reverse('class-attendance', kwargs={'pk': reservation.class_obj_id})
    return redirect(f'{url}?session={session_number}')
