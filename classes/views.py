from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import IntegrityError
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from reservations.models import Attendance
from .forms import ClassForm, ClassImageForm, ClassScheduleForm, NoticeForm, ReviewForm, SportForm
from .models import Class, ClassImage, ClassSchedule, Notice, Review, SavedClass, Sport


def _host_allowed(user, obj):
    target = getattr(obj, 'class_obj', obj)
    return user.is_authenticated and (user.is_staff or target.host_id == user.id)


def _forbidden(request, text='권한이 없습니다.'):
    messages.error(request, text)
    return redirect('class-list')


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


@require_http_methods(['GET', 'POST'])
def classes(request):
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')
        if not (request.user.is_staff or request.user.is_verified_athlete):
            return _forbidden(request, '선수 인증 완료 사용자만 클래스를 개설할 수 있습니다.')
        form = ClassForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.host = request.user
            obj.save()
            messages.success(request, '클래스를 만들었습니다.')
            return redirect('class-detail', pk=obj.pk)
        return render(request, 'classes/class_form.html', {'form': form})
    if request.GET.get('create') == '1' and request.user.is_authenticated:
        return render(request, 'classes/class_form.html', {'form': ClassForm()})
    qs = Class.objects.select_related('host', 'sport').prefetch_related('images', 'schedules').filter(status=Class.Status.OPEN)
    for key in ('sport', 'level', 'status'):
        if request.GET.get(key):
            qs = qs.filter(**{key: request.GET[key]})
    q = request.GET.get('q') or request.GET.get('search')
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(location__icontains=q) | Q(sport__name__icontains=q))
    if request.GET.get('region'):
        qs = qs.filter(location__icontains=request.GET['region'])
    ordering = request.GET.get('ordering', '-created_at')
    qs = qs.order_by(ordering if ordering.lstrip('-') in ('created_at', 'price', 'capacity') else '-created_at')
    return render(request, 'classes/class_list.html', {'classes': qs})


@require_http_methods(['GET', 'POST'])
def class_detail(request, pk):
    obj = get_object_or_404(Class.objects.select_related('host', 'sport').prefetch_related('images', 'schedules', 'notices', 'reviews__user'), pk=pk)
    editing = request.GET.get('edit') == '1'
    if request.method == 'POST':
        if not _host_allowed(request.user, obj):
            return _forbidden(request)
        if request.POST.get('_method') == 'DELETE':
            obj.delete()
            return redirect('class-list')
        form = ClassForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, '클래스를 수정했습니다.')
            return redirect('class-detail', pk=pk)
        editing = True
    else:
        form = ClassForm(instance=obj)
    return render(request, 'classes/class_detail.html', {'class_obj': obj, 'form': form, 'editing': editing})


@login_required
def my_classes(request):
    qs = Class.objects.select_related('sport').prefetch_related('images', 'schedules').filter(host=request.user)
    return render(request, 'classes/my_classes.html', {'classes': qs})


@login_required
@require_http_methods(['POST'])
def publish_class(request, pk):
    obj = get_object_or_404(Class, pk=pk)
    if not _host_allowed(request.user, obj):
        return _forbidden(request)
    obj.status = Class.Status.OPEN
    obj.save(update_fields=['status', 'updated_at'])
    return redirect('class-detail', pk=pk)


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


@login_required
@require_http_methods(['GET', 'POST'])
def saved_classes(request, pk=None):
    if request.method == 'POST':
        if pk and request.POST.get('_method') == 'DELETE':
            get_object_or_404(SavedClass, pk=pk, user=request.user).delete()
        else:
            try:
                SavedClass.objects.create(user=request.user, class_obj_id=request.POST.get('class_id'))
            except IntegrityError:
                messages.info(request, '이미 저장한 클래스입니다.')
        return redirect('saved-class-list')
    qs = SavedClass.objects.select_related('class_obj__sport', 'class_obj__host').filter(user=request.user)
    return render(request, 'classes/saved_list.html', {'saved_classes': qs})
