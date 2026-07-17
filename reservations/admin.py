from django.contrib import admin

from .models import Attendance, Reservation

admin.site.register([Reservation, Attendance])

# Register your models here.
