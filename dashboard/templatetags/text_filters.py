from django import template

register = template.Library()

_WEEKDAY_KR = ['월', '화', '수', '목', '금', '토', '일']


@register.simple_tag(takes_context=True)
def qs_replace(context, **kwargs):
    """
    현재 GET 쿼리스트링에서 kwargs로 넘긴 값만 바꾸고 나머지 필터는 그대로 유지한 채
    '?a=1&b=2' 형태의 링크를 만들어준다. 값이 빈 문자열이면 그 파라미터는 제거한다.
    """
    query = context['request'].GET.copy()
    for key, value in kwargs.items():
        if value in (None, ''):
            query.pop(key, None)
        else:
            query[key] = value
    return '?' + query.urlencode()


@register.filter
def split(value, arg):
    if value is None:
        return []
    return str(value).split(arg)


@register.filter
def mul(value, arg):
    try:
        return value * arg
    except TypeError:
        return ''


@register.filter
def weekday_kr(value):
    if not value:
        return ''
    return _WEEKDAY_KR[value.weekday()] + '요일'


@register.filter
def weeks_count(schedule):
    if not schedule or not schedule.start_time or not schedule.end_time:
        return 1
    days = (schedule.end_time.date() - schedule.start_time.date()).days
    return max(days // 7 + 1, 1)


@register.filter
def nth(value, index):
    try:
        return value[int(index) - 1]
    except (IndexError, TypeError, ValueError):
        return ''


@register.filter
def make_range(value):
    try:
        return range(1, int(value) + 1)
    except (TypeError, ValueError):
        return range(0)


@register.filter
def class_by_id(pk):
    if not pk:
        return None
    from classes.models import Class
    return Class.objects.filter(pk=pk).first()


@register.filter
def saved_class_id(class_obj, user):
    if not class_obj or not user or not getattr(user, 'is_authenticated', False):
        return None
    saved = class_obj.saved_by.filter(user=user).first()
    return saved.pk if saved else None


@register.filter
def attendance_for_session(reservation, session_number):
    return reservation.attendances.filter(session_number=session_number).first()


@register.filter
def session_dates(schedule, session_number):
    """schedule.start_time을 기준으로 session_number번째 주차의 날짜를 계산한다."""
    if not schedule or not schedule.start_time:
        return None
    from datetime import timedelta
    return schedule.start_time + timedelta(days=7 * (int(session_number) - 1))


@register.simple_tag
def session_attendance_counts(class_obj, session_number):
    attended = absent = unchecked = 0
    for reservation in class_obj.reservations.all():
        att = reservation.attendances.filter(session_number=session_number).first()
        if att is None:
            unchecked += 1
        elif att.status == 'ATTENDED':
            attended += 1
        else:
            absent += 1
    return {'attended': attended, 'absent': absent, 'unchecked': unchecked}
