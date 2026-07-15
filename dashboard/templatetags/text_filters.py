from django import template

register = template.Library()

_WEEKDAY_KR = ['월', '화', '수', '목', '금', '토', '일']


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
def saved_class_id(class_obj, user):
    if not class_obj or not user or not getattr(user, 'is_authenticated', False):
        return None
    saved = class_obj.saved_by.filter(user=user).first()
    return saved.pk if saved else None
