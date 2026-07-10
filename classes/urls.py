from django.urls import path
from . import views

urlpatterns = [
    path('sports/', views.sports, name='sport-list'), path('sports/<int:pk>/', views.sport_detail, name='sport-detail'),
    path('classes/', views.classes, name='class-list'), path('classes/mine/', views.my_classes, name='class-mine'),
    path('classes/<int:pk>/', views.class_detail, name='class-detail'),
    path('classes/<int:pk>/publish/', views.publish_class, name='class-publish'),
    path('classes/<int:pk>/reservations/', views.class_reservations, name='class-reservations'),
    path('classes/<int:pk>/attendance/', views.class_attendance, name='class-attendance'),
    path('class-images/', views.class_images, name='class-image-list'), path('class-images/<int:pk>/', views.class_images, name='class-image-detail'),
    path('class-schedules/', views.class_schedules, name='class-schedule-list'), path('class-schedules/<int:pk>/', views.class_schedules, name='class-schedule-detail'),
    path('notices/', views.notices, name='notice-list'), path('notices/<int:pk>/', views.notices, name='notice-detail'),
    path('reviews/', views.reviews, name='review-list'), path('reviews/<int:pk>/', views.reviews, name='review-detail'),
    path('saved-classes/', views.saved_classes, name='saved-class-list'), path('saved-classes/<int:pk>/', views.saved_classes, name='saved-class-detail'),
]
