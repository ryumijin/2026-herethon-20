from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_http_methods

from reservations.models import Attendance, Reservation
from .forms import ClassForm, ClassImageForm, ClassScheduleForm, NoticeForm, ReviewForm, SportForm
from .models import Class, ClassImage, ClassSchedule, Notice, Review, SavedClass, Sport

# 클래스 목록 "지역" 필터 바텀시트에 쓰이는 지역 선택지
REGION_CHOICES = [
    "서울", "부산", "대구", "인천", "광주", "대전", "울산", "세종",
    "수원", "성남", "의정부", "안양", "부천", "광명", "평택", "동두천", "안산", "고양",
    "과천", "구리", "남양주", "오산", "시흥", "군포", "의왕", "하남", "용인", "파주",
    "이천", "김포", "화성", "광주", "양주", "포천", "여주",
    "춘천", "원주", "강릉", "동해", "태백", "속초", "삼척",
    "청주", "충주", "제천",
    "천안", "공주", "보령", "아산", "서산", "논산", "계룡", "당진",
    "전주", "군산", "익산", "정읍", "남원", "김제",
    "목포", "여수", "순천", "나주", "광양",
    "포항", "경주", "김천", "안동", "구미", "영주", "영천", "상주", "문경", "경산",
    "창원", "진주", "통영", "사천", "김해", "밀양", "거제", "양산",
    "제주", "서귀포",
]


def _host_allowed(user, obj):
    target = getattr(obj, 'class_obj', obj)
    return user.is_authenticated and (user.is_staff or target.host_id == user.id)


def _forbidden(request, text='권한이 없습니다.'):
    messages.error(request, text)
    # [팀 규칙 반영] 하이픈 스타일로 목록 리다이렉트
    return redirect('class-list')


def home(request):
    """
    홈 화면: 로그인하지 않았다면 기존처럼 클래스 목록으로 보내고,
    로그인한 사용자에게는 다가오는 수업(코치면 출석 체크 버튼 포함)과
    잔여석이 얼마 남지 않은 클래스를 보여준다.
    """
    if not request.user.is_authenticated:
        return redirect('class-list')

    user = request.user
    now = timezone.now()

    next_class_obj = None
    next_schedule = None
    is_host_view = False

    hosted_schedule = ClassSchedule.objects.filter(
        class_obj__host=user, start_time__gte=now
    ).select_related('class_obj').order_by('start_time').first()

    if hosted_schedule:
        next_class_obj = hosted_schedule.class_obj
        next_schedule = hosted_schedule
        is_host_view = True
    else:
        reservation = Reservation.objects.filter(
            user=user,
            status=Reservation.Status.CONFIRMED,
            schedule__start_time__gte=now,
        ).select_related('class_obj', 'schedule').order_by('schedule__start_time').first()
        if reservation:
            next_class_obj = reservation.class_obj
            next_schedule = reservation.schedule

    # 다가오는 수업이 "오늘"인지(한국 시간 기준) 아니면 그냥 예정된 미래 수업인지 구분
    next_class_is_today = False
    if next_schedule:
        next_class_is_today = timezone.localtime(next_schedule.start_time).date() == timezone.localdate()

    # 다가오는 수업이 하나도 없는데 선수 인증까지 마친 사용자에게는 첫 클래스 개설을 유도한다
    show_create_prompt = not next_class_obj and user.is_verified_athlete

    # 잔여석이 적은 순으로 정렬 (마감된 클래스는 제외)
    scored = []
    for c in Class.objects.select_related('host', 'sport').prefetch_related('images', 'schedules').filter(status=Class.Status.OPEN):
        schedule = c.schedules.first()
        if schedule:
            remaining = schedule.max_participants - schedule.current_participants
            if remaining > 0:
                scored.append((remaining, c))
    scored.sort(key=lambda pair: pair[0])
    low_seat_classes = [c for _, c in scored[:10]]

    return render(request, 'classes/home.html', {
        'next_class_obj': next_class_obj,
        'next_schedule': next_schedule,
        'is_host_view': is_host_view,
        'next_class_is_today': next_class_is_today,
        'show_create_prompt': show_create_prompt,
        'low_seat_classes': low_seat_classes,
    })


# ==========================================
# 1. 종목(Sport) 관리
# ==========================================

@require_http_methods(['GET', 'POST'])
def sports(request):
    qs = Sport.objects.order_by('name')
    q = request.GET.get('search') or request.GET.get('q')
    if q:
        qs = qs.filter(name__icontains=q)
    form = SportForm(request.POST or None)
    if request.method == 'POST':
        if not request.user.is_staff:
            return _forbidden(request, '관리자 권한이 필요합니다.')
        if form.is_valid():
            form.save()
            messages.success(request, '종목을 등록했습니다.')
            return redirect('sport-list')
    return render(request, 'classes/sport_list.html', {'sports': qs, 'form': form})


@login_required
@require_http_methods(['POST'])
def sport_quick_create(request):
    """
    클래스 개설 마법사의 "기타(직접 입력)" 종목 선택용: 로그인한 사용자 누구나
    새 종목명을 입력하면 있으면 재사용하고 없으면 즉시 만들어 pk를 돌려준다.
    """
    name = (request.POST.get('name') or '').strip()
    if not name:
        return JsonResponse({'error': '종목명을 입력해 주세요.'}, status=400)
    sport, _ = Sport.objects.get_or_create(name=name)
    return JsonResponse({'id': sport.pk, 'name': sport.name})


@require_http_methods(['GET', 'POST'])
def sport_detail(request, pk):
    sport = get_object_or_404(Sport, pk=pk)
    if request.method == 'POST' and not request.user.is_staff:
        return _forbidden(request, '관리자 권한이 필요합니다.')
    if request.POST.get('_method') == 'DELETE':
        sport.delete()
        return redirect('sport-list')
    form = SportForm(request.POST or None, instance=sport)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('sport-list')
    return render(request, 'classes/sport_detail.html', {'sport': sport, 'form': form})


# ==========================================
# 2. 클래스(Class) 탐색 및 조회
# ==========================================

@require_http_methods(['GET', 'POST'])
def classes(request):
    # ?edit=<pk> 로 들어오면 개설 마법사를 기존 클래스 수정용으로 재사용한다
    edit_pk = request.GET.get('edit')
    instance = None
    if edit_pk:
        instance = get_object_or_404(Class, pk=edit_pk)
        if not _host_allowed(request.user, instance):
            return _forbidden(request)

    if request.method == 'POST':
        if instance is None:
            if not request.user.is_authenticated:
                return redirect('login')
            if not (request.user.is_staff or getattr(request.user, 'is_verified_athlete', False)):
                return _forbidden(request, '선수 인증 완료 사용자만 클래스를 개설할 수 있습니다.')

        form = ClassForm(request.POST, instance=instance)
        if form.is_valid():
            obj = form.save(commit=False)
            if instance is None:
                obj.host = request.user
                # 처음 생성 시에는 DRAFT(작성 중) 상태로 저장
                obj.status = Class.Status.DRAFT
            obj.save()

            # 대표 이미지가 첨부됐으면 0번 순서 이미지로 등록(수정 시에는 기존 대표 이미지를 교체)
            cover_image = request.FILES.get('cover_image')
            if cover_image:
                ClassImage.objects.update_or_create(
                    class_obj=obj, order=0, defaults={'image': cover_image}
                )

            if instance is None:
                messages.success(request, '클래스가 임시 저장되었습니다! 미리보기에서 최종 게시를 해주세요.')
            else:
                messages.success(request, '클래스를 수정했습니다.')

            # 아직 게시 전(DRAFT)인 클래스는 미리보기로, 이미 공개된 클래스는 상세로 돌아간다
            if obj.status == Class.Status.DRAFT:
                return redirect('class-preview', pk=obj.pk)
            return redirect('class-detail', pk=obj.pk)

        return render(request, 'classes/class_form.html', {
            'form': form, 'is_edit': instance is not None, 'edit_pk': edit_pk,
            'region_choices': REGION_CHOICES,
            'cover_image_url': instance.images.first().display_url if instance and instance.images.first() else None,
        })

    if edit_pk:
        return render(request, 'classes/class_form.html', {
            'form': ClassForm(instance=instance), 'is_edit': True, 'edit_pk': edit_pk,
            'region_choices': REGION_CHOICES,
            'cover_image_url': instance.images.first().display_url if instance.images.first() else None,
        })

    if request.GET.get('create') == '1' and request.user.is_authenticated:
        return render(request, 'classes/class_form.html', {'form': ClassForm(), 'region_choices': REGION_CHOICES})

    # --- GET: 목록 조회 파트 ---
    # 메인 목록에는 오직 공개된('OPEN') 클래스만 노출
    qs = Class.objects.select_related('host', 'sport').prefetch_related('images', 'schedules').filter(status=Class.Status.OPEN)
    
    for key in ('sport', 'level', 'status'):
        if request.GET.get(key):
            qs = qs.filter(**{key: request.GET[key]})

    # 종목 필터의 "기타(직접입력)" - 등록된 종목 목록에 없는 이름으로도 검색할 수 있게
    sport_name = request.GET.get('sport_name')
    if sport_name:
        qs = qs.filter(sport__name__icontains=sport_name)

    q = request.GET.get('q') or request.GET.get('search')
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(location__icontains=q) | Q(sport__name__icontains=q))
        
    if request.GET.get('region'):
        qs = qs.filter(location__icontains=request.GET['region'])

    start_after = request.GET.get('start_after')
    if start_after:
        parsed_date = parse_date(start_after)
        if parsed_date:
            qs = qs.filter(schedules__start_time__date__gte=parsed_date).distinct()

    ordering = request.GET.get('ordering', '-created_at')
    qs = qs.order_by(ordering if ordering.lstrip('-') in ('created_at', 'price', 'capacity') else '-created_at')

    selected_sport = None
    if request.GET.get('sport'):
        selected_sport = Sport.objects.filter(pk=request.GET['sport']).first()

    return render(request, 'classes/class_list.html', {
        'classes': qs,
        'region_choices': REGION_CHOICES,
        'sports_all': Sport.objects.order_by('pk'),
        'selected_sport': selected_sport,
        'sport_name': sport_name,
        'level_choices': ['입문', '중급', '고급'],
    })


@require_http_methods(['GET', 'POST'])
def class_detail(request, pk):
    obj = get_object_or_404(Class.objects.select_related('host', 'sport').prefetch_related('images', 'schedules', 'notices', 'reviews__user'), pk=pk)
    
    # 현재 로그인 유저의 북마크(찜) 여부를 체크해서 템플릿에 전달
    is_bookmarked = False
    is_reserved = False
    if request.user.is_authenticated:
        is_bookmarked = SavedClass.objects.filter(user=request.user, class_obj=obj).exists()
        schedule = obj.schedules.first()
        if schedule:
            is_reserved = Reservation.objects.filter(user=request.user, schedule=schedule).exclude(status=Reservation.Status.CANCELED).exists()

    editing = request.GET.get('edit') == '1'
    if request.method == 'POST':
        if not _host_allowed(request.user, obj):
            return _forbidden(request)
            
        form = ClassForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, '클래스를 수정했습니다.')
            return redirect('class-detail', pk=pk)
        editing = True
    else:
        form = ClassForm(instance=obj)
        
    return render(request, 'classes/class_detail.html', {
        'class_obj': obj,
        'form': form,
        'editing': editing,
        'is_bookmarked': is_bookmarked,
        'is_reserved': is_reserved,
    })



@login_required
@require_http_methods(['POST'])
def class_delete(request, pk):
    """
    클래스 삭제 전용 뷰 (POST 단독 처리, hidden 우회 방식 없음)
    """
    obj = get_object_or_404(Class, pk=pk)
    
    if not _host_allowed(request.user, obj):
        return _forbidden(request, '삭제 권한이 없습니다.')
        
    obj.delete()
    messages.success(request, '클래스가 성공적으로 삭제되었습니다.')
    return redirect('class-list')


# ==========================================
# 4. 강사 관리 기능 (미리보기, 내 클래스, 예약, 출석)
# ==========================================

@login_required
def class_preview(request, pk):
    """
    4.1.2 클래스 개설 전 미리보기 및 최종 공개 처리
    """
    obj = get_object_or_404(Class, pk=pk)
    if not _host_allowed(request.user, obj):
        return _forbidden(request)
        
    if request.method == 'POST':
        # 미리보기 화면에서 [게시하기] 버튼을 누르면 정식 OPEN 상태로 변환
        obj.status = Class.Status.OPEN
        obj.save(update_fields=['status', 'updated_at'])
        messages.success(request, '클래스가 성공적으로 공개되었습니다! 🎉')
        return redirect('class-detail', pk=obj.pk)
        
    return render(request, 'classes/class_preview.html', {'class_obj': obj})


@login_required
def my_classes(request):
    qs = Class.objects.select_related('sport').prefetch_related('images', 'schedules').filter(host=request.user)
    return render(request, 'classes/my_classes.html', {'classes': qs})


@login_required
def class_reservations(request, pk):
    obj = get_object_or_404(Class, pk=pk)
    if not _host_allowed(request.user, obj):
        return _forbidden(request)
    return render(request, 'classes/class_reservations.html', {'class_obj': obj, 'reservations': obj.reservations.select_related('user', 'schedule')})


@login_required
def class_attendance(request, pk):
    obj = get_object_or_404(Class, pk=pk)
    if not _host_allowed(request.user, obj):
        return _forbidden(request)
    qs = Attendance.objects.select_related('reservation__user').filter(reservation__class_obj=obj)
    return render(request, 'classes/class_attendance.html', {'class_obj': obj, 'attendances': qs})


# ==========================================
# 5. 연관 객체 관리 공통 로직 및 리뷰
# ==========================================

def _related(request, pk, model, form_class, template, list_name):
    obj = get_object_or_404(model, pk=pk) if pk else None
    if request.method == 'POST':
        parent = obj.class_obj if obj else get_object_or_404(Class, pk=request.POST.get('class_id'))
        if not _host_allowed(request.user, parent):
            return _forbidden(request)
        if obj and request.POST.get('_method') == 'DELETE':
            obj.delete()
            return redirect(list_name)
        form = form_class(request.POST, instance=obj)
        if form.is_valid():
            saved = form.save(commit=False)
            if not obj:
                saved.class_obj = parent
            saved.save()
            return redirect(list_name)
    else:
        form = form_class(instance=obj)
    qs = model.objects.select_related('class_obj')
    if request.GET.get('class_id'):
        qs = qs.filter(class_obj_id=request.GET['class_id'])
    return render(request, template, {'objects': qs, 'object': obj, 'form': form})


def class_images(request, pk=None):
    return _related(request, pk, ClassImage, ClassImageForm, 'classes/related_list.html', 'class-image-list')


def class_schedules(request, pk=None):
    return _related(request, pk, ClassSchedule, ClassScheduleForm, 'classes/related_list.html', 'class-schedule-list')


def notices(request, pk=None):
    return _related(request, pk, Notice, NoticeForm, 'classes/related_list.html', 'notice-list')


@require_http_methods(['GET', 'POST'])
def reviews(request, pk=None):
    obj = get_object_or_404(Review, pk=pk) if pk else None
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')
        if obj and not (request.user.is_staff or obj.user_id == request.user.id):
            return _forbidden(request)
        if obj and request.POST.get('_method') == 'DELETE':
            obj.delete()
            return redirect('review-list')
        form = ReviewForm(request.POST, instance=obj)
        if form.is_valid():
            review = form.save(commit=False)
            if not obj:
                review.user = request.user
                review.class_obj = get_object_or_404(Class, pk=request.POST.get('class_id'))
            try:
                review.save()
                return redirect('review-list')
            except IntegrityError:
                form.add_error(None, '이미 리뷰를 작성했습니다.')
    else:
        form = ReviewForm(instance=obj)
    qs = Review.objects.select_related('user', 'class_obj')
    if request.GET.get('class_id'):
        qs = qs.filter(class_obj_id=request.GET['class_id'])
    return render(request, 'classes/review_list.html', {'reviews': qs, 'review': obj, 'form': form})


# ==========================================
# 6. 북마크(찜) 처리 - 유저 보던 화면 유지형 갱신
# ==========================================

@login_required
@require_http_methods(['POST'])
def saved_classes(request, pk=None):
    """
    3.2.2 북마크 처리 후 유저가 보던 상세 페이지로 복귀 (팀 규칙 하이픈 반영)
    """
    class_id = request.POST.get('class_id')
    
    if pk and request.POST.get('_method') == 'DELETE':
        get_object_or_404(SavedClass, pk=pk, user=request.user).delete()
        messages.success(request, '북마크가 취소되었습니다.')
    else:
        try:
            SavedClass.objects.create(user=request.user, class_obj_id=class_id)
            messages.success(request, '북마크에 등록되었습니다! ⭐')
        except IntegrityError:
            messages.info(request, '이미 저장한 클래스입니다.')

    return redirect(request.META.get('HTTP_REFERER') or 'class-list')
    #