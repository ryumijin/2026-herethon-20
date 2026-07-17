from django.urls import path
from . import views

urlpatterns = [
    path('reservations/',views.reservations,name='reservation-list'),
    path('reservations/<int:pk>/',views.reservation_detail,name='reservation-detail'),
    path('reservations/<int:pk>/cancel/',views.cancel_reservation,name='reservation-cancel'),
    path('attendances/',views.attendances,name='attendance-list'),
    path('attendances/<int:pk>/',views.attendance_detail,name='attendance-detail'),
    path('attendances/mark/',views.attendance_mark,name='attendance-mark'),
]
