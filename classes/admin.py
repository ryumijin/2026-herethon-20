from django.contrib import admin

from .models import (
    Class,
    ClassImage,
    ClassSchedule,
    Notice,
    Review,
    SavedClass,
    Sport,
)

admin.site.register(
    [Sport, Class, ClassImage, ClassSchedule, Review, SavedClass, Notice]
)

# Register your models here.
