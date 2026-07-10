from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_http_methods

from config.api import admin_required, auth_required, error, json_body, model_errors
from reservations.models import Attendance
from .models import Class, ClassImage, ClassSchedule, Notice, Review, SavedClass, Sport


def sport_data(x):
    return {'id': x.id, 'name': x.name}


def image_data(x):
    return {
        'id': x.id,
        'class_id': x.class_obj_id,
        'image_url': x.image_url,
        'order': x.order,
    }


def schedule_data(x):
    return {
        'id': x.id,
        'class_id': x.class_obj_id,
        'start_time': x.start_time.isoformat(),
        'end_time': x.end_time.isoformat(),
        'max_participants': x.max_participants,
        'current_participants': x.current_participants,
        'remaining_participants': max(
            x.max_participants - x.current_participants, 0
        ),
    }


def class_list_data(x):
    schedule = x.schedules.first()
    image = x.images.first()
    return {
        'id': x.id,
        'title': x.title,
        'sport': sport_data(x.sport),
        'host_nickname': x.host.nickname,
        'level': x.level,
        'location': x.location,
        'price': x.price,
        'capacity': x.capacity,
        'status': x.status,
        'thumbnail': image.image_url if image else None,
        'next_schedule': schedule_data(schedule) if schedule else None,
        'remaining_participants': (
            max(schedule.max_participants - schedule.current_participants, 0)
            if schedule
            else x.capacity
        ),
        'created_at': x.created_at.isoformat(),
    }


def class_detail_data(x):
    data = class_list_data(x)
    data.update(
        {
            'host_career': getattr(
                getattr(x.host, 'athlete_verification', None),
                'career_description',
                '',
            ),
            'sport_id': x.sport_id,
            'description': x.description,
            'curriculum': x.curriculum,
            'target': x.target,
            'images': [image_data(v) for v in x.images.all()],
            'schedules': [schedule_data(v) for v in x.schedules.all()],
            'updated_at': x.updated_at.isoformat(),
        }
    )
    return data


def notice_data(x):
    return {
        'id': x.id,
        'class_id': x.class_obj_id,
        'title': x.title,
        'content': x.content,
        'created_at': x.created_at.isoformat(),
    }


def review_data(x):
    return {
        'id': x.id,
        'user_nickname': x.user.nickname,
        'class_id': x.class_obj_id,
        'rating': x.rating,
        'content': x.content,
        'created_at': x.created_at.isoformat(),
    }


def saved_data(x):
    return {
        'id': x.id,
        'class_id': x.class_obj_id,
        'class_info': class_list_data(x.class_obj),
        'created_at': x.created_at.isoformat(),
    }

def host_allowed(request, obj):
    if not request.user.is_authenticated:
        return error('로그인이 필요합니다.', 401)
    target = getattr(obj, 'class_obj', obj)
    return (
        None
        if request.user.is_staff or target.host_id == request.user.id
        else error('클래스 개설자만 관리할 수 있습니다.', 403)
    )


def save_model(obj, data, fields):
    for field in fields:
        if field in data:
            setattr(obj, field, data[field])
    obj.full_clean()
    obj.save()
    return obj

@require_http_methods(['GET', 'POST'])
def sports(request):
    if request.method == 'GET':
        qs = Sport.objects.order_by('name')
        q = request.GET.get('search') or request.GET.get('q')
        qs = qs.filter(name__icontains=q) if q else qs
        return JsonResponse([sport_data(x) for x in qs], safe=False)
    if denied := admin_required(request):
        return denied
    try:
        x = save_model(Sport(), json_body(request), ('name',))
        return JsonResponse(sport_data(x), status=201)
    except ValidationError as exc:
        return model_errors(exc)

@require_http_methods(['GET', 'PUT', 'PATCH', 'DELETE'])
def sport_detail(request, pk):
    x = get_object_or_404(Sport, pk=pk)
    if request.method == 'GET':
        return JsonResponse(sport_data(x))
    if denied := admin_required(request):
        return denied
    if request.method == 'DELETE':
        x.delete()
        return JsonResponse({}, status=204)
    try:
        save_model(x, json_body(request), ('name',))
        return JsonResponse(sport_data(x))
    except ValidationError as exc:
        return model_errors(exc)

@require_http_methods(['GET', 'POST'])
def classes(request):
    if request.method == 'POST':
        if denied := auth_required(request):
            return denied
        if not (request.user.is_staff or request.user.is_verified_athlete):
            return error(
                '선수 인증 완료 사용자만 클래스 개설/관리가 가능합니다.', 403
            )
        try:
            d = json_body(request)
            x = Class(host=request.user, sport_id=d.get('sport_id'))
            save_model(
                x,
                d,
                (
                    'title', 'description', 'curriculum', 'level', 'target',
                    'price', 'location', 'capacity', 'status',
                ),
            )
            return JsonResponse(class_detail_data(x), status=201)
        except ValidationError as exc:
            return model_errors(exc)
    qs = (
        Class.objects.select_related('host', 'sport')
        .prefetch_related('images', 'schedules')
        .filter(status=Class.Status.OPEN)
    )
    for key in ('sport', 'level', 'status'):
        if request.GET.get(key):
            qs = qs.filter(**{key: request.GET[key]})
    q = request.GET.get('q') or request.GET.get('search')
    if q:
        qs = qs.filter(
            Q(title__icontains=q)
            | Q(description__icontains=q)
            | Q(location__icontains=q)
            | Q(sport__name__icontains=q)
        )
    if request.GET.get('region'):
        qs = qs.filter(location__icontains=request.GET['region'])
    ordering = request.GET.get('ordering', '-created_at')
    qs = qs.order_by(
        ordering
        if ordering.lstrip('-') in ('created_at', 'price', 'capacity')
        else '-created_at'
    )
    return JsonResponse([class_list_data(x) for x in qs], safe=False)

@require_http_methods(['GET', 'PUT', 'PATCH', 'DELETE'])
def class_detail(request, pk):
    x = get_object_or_404(
        Class.objects.select_related('host', 'sport').prefetch_related(
            'images', 'schedules'
        ),
        pk=pk,
    )
    if request.method == 'GET':
        return JsonResponse(class_detail_data(x))
    if denied := host_allowed(request, x):
        return denied
    if request.method == 'DELETE':
        x.delete()
        return JsonResponse({}, status=204)
    try:
        d = json_body(request)
        if 'sport_id' in d:
            x.sport_id = d['sport_id']
        save_model(
            x,
            d,
            (
                'title', 'description', 'curriculum', 'level', 'target',
                'price', 'location', 'capacity', 'status',
            ),
        )
        return JsonResponse(class_detail_data(x))
    except ValidationError as exc:
        return model_errors(exc)

@require_http_methods(['GET'])
def my_classes(request):
    if denied := auth_required(request):
        return denied
    qs = (
        Class.objects.select_related('host', 'sport')
        .prefetch_related('images', 'schedules')
        .filter(host=request.user)
    )
    return JsonResponse([class_list_data(x) for x in qs], safe=False)

@require_http_methods(['POST'])
def publish_class(request, pk):
    x = get_object_or_404(Class, pk=pk)
    if denied := host_allowed(request, x):
        return denied
    x.status = Class.Status.OPEN
    x.save(update_fields=['status', 'updated_at'])
    return JsonResponse(class_detail_data(x))

@require_http_methods(['GET'])
def class_reservations(request, pk):
    x = get_object_or_404(Class, pk=pk)
    if denied := host_allowed(request, x):
        return denied
    reservations = x.reservations.select_related('user', 'schedule')
    return JsonResponse(
        [
            {
                'id': r.id,
                'user_nickname': r.user.nickname,
                'schedule': r.schedule_id,
                'schedule_start_time': r.schedule.start_time.isoformat(),
                'status': r.status,
                'reserved_at': r.reserved_at.isoformat(),
            }
            for r in reservations
        ],
        safe=False,
    )

@require_http_methods(['GET'])
def class_attendance(request, pk):
    x = get_object_or_404(Class, pk=pk)
    if denied := host_allowed(request, x):
        return denied
    qs = Attendance.objects.select_related(
        'reservation__user', 'reservation__class_obj'
    ).filter(reservation__class_obj=x)
    return JsonResponse(
        [
            {
                'id': a.id,
                'reservation': a.reservation_id,
                'reservation_user_nickname': a.reservation.user.nickname,
                'class_title': x.title,
                'status': a.status,
                'checked_at': a.checked_at.isoformat(),
            }
            for a in qs
        ],
        safe=False,
    )

def related_api(request, pk, model, serializer, fields):
    if pk is None:
        if request.method == 'GET':
            qs = model.objects.select_related('class_obj')
            class_id = request.GET.get('class_id')
            qs = qs.filter(class_obj_id=class_id) if class_id else qs
            return JsonResponse([serializer(x) for x in qs], safe=False)
        if denied := auth_required(request):
            return denied
        d = json_body(request)
        parent = get_object_or_404(Class, pk=d.get('class_id'))
        if denied := host_allowed(request, parent):
            return denied
        x = model(class_obj=parent)
    else:
        x = get_object_or_404(model, pk=pk)
        if request.method == 'GET':
            return JsonResponse(serializer(x))
        if denied := host_allowed(request, x):
            return denied
        if request.method == 'DELETE':
            x.delete()
            return JsonResponse({}, status=204)
        d = json_body(request)
    try:
        save_model(x, d, fields)
        return JsonResponse(serializer(x), status=201 if pk is None else 200)
    except ValidationError as exc:
        return model_errors(exc)

def class_images(request, pk=None):
    return related_api(
        request, pk, ClassImage, image_data, ('image_url', 'order')
    )


def class_schedules(request, pk=None):
    return related_api(
        request,
        pk,
        ClassSchedule,
        schedule_data,
        ('start_time', 'end_time', 'max_participants'),
    )


def notices(request, pk=None):
    return related_api(request, pk, Notice, notice_data, ('title', 'content'))

def reviews(request, pk=None):
    if request.method == 'GET':
        qs = Review.objects.select_related('user', 'class_obj')
        if pk:
            qs = qs.filter(pk=pk)
        elif request.GET.get('class_id'):
            qs = qs.filter(class_obj_id=request.GET['class_id'])
        data = review_data(qs.get()) if pk else [review_data(x) for x in qs]
        return JsonResponse(data, safe=bool(pk))
    if denied := auth_required(request):
        return denied
    if pk:
        x = get_object_or_404(Review, pk=pk)
        if not (request.user.is_staff or x.user_id == request.user.id):
            return error('권한이 없습니다.', 403)
        if request.method == 'DELETE':
            x.delete()
            return JsonResponse({}, status=204)
        d = json_body(request)
    else:
        d = json_body(request)
        x = Review(user=request.user, class_obj_id=d.get('class_id'))
    try:
        save_model(x, d, ('rating', 'content'))
        return JsonResponse(
            review_data(x), status=201 if pk is None else 200
        )
    except (ValidationError, IntegrityError) as exc:
        return (
            model_errors(exc)
            if isinstance(exc, ValidationError)
            else error('이미 리뷰를 작성했습니다.')
        )

def saved_classes(request, pk=None):
    if denied := auth_required(request):
        return denied
    if request.method == 'GET':
        qs = SavedClass.objects.select_related(
            'class_obj__sport', 'class_obj__host'
        ).filter(user=request.user)
        qs = qs.filter(pk=pk) if pk else qs
        data = saved_data(qs.get()) if pk else [saved_data(x) for x in qs]
        return JsonResponse(data, safe=bool(pk))
    if pk:
        x = get_object_or_404(SavedClass, pk=pk, user=request.user)
        if request.method == 'DELETE':
            x.delete()
            return JsonResponse({}, status=204)
    try:
        x = SavedClass.objects.create(
            user=request.user,
            class_obj_id=json_body(request).get('class_id'),
        )
        return JsonResponse(saved_data(x), status=201)
    except IntegrityError:
        return error('이미 저장한 클래스입니다.')
