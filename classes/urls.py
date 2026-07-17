from django.urls import path
from . import views

urlpatterns = [
    # 1. 종목(Sport) 관련
    path('sports/', views.sports, name='sport-list'),
    path('sports/quick-create/', views.sport_quick_create, name='sport-quick-create'),
    path('sports/<int:pk>/', views.sport_detail, name='sport-detail'),
    
    # 2. 클래스(Class) 관련 핵심 기능
    path('classes/', views.classes, name='class-list'), 
    path('classes/mine/', views.my_classes, name='class-mine'),
    path('classes/<int:pk>/', views.class_detail, name='class-detail'),
    
    # 🔥 [기디 기획 및 프엔 소통 zero 삭제 반영] 새로 신설된 주소 2개
    path('classes/<int:pk>/preview/', views.class_preview, name='class-preview'),
    path('classes/<int:pk>/delete/', views.class_delete, name='class-delete'),
    
    # 3. 강사 관리용 (예약 및 출석)
    path('classes/<int:pk>/reservations/', views.class_reservations, name='class-reservations'),
    path('classes/<int:pk>/attendance/', views.class_attendance, name='class-attendance'),
    
    # 4. 이미지, 일정, 공지, 리뷰, 북마크 (연관 객체들)
    path('class-images/', views.class_images, name='class-image-list'), 
    path('class-images/<int:pk>/', views.class_images, name='class-image-detail'),
    
    path('class-schedules/', views.class_schedules, name='class-schedule-list'), 
    path('class-schedules/<int:pk>/', views.class_schedules, name='class-schedule-detail'),
    
    path('notices/', views.notices, name='notice-list'), 
    path('notices/<int:pk>/', views.notices, name='notice-detail'),
    
    path('reviews/', views.reviews, name='review-list'), 
    path('reviews/<int:pk>/', views.reviews, name='review-detail'),
    
    # 북마크(찜) 처리
    path('saved-classes/', views.saved_classes, name='saved-class-list'), 
    path('saved-classes/<int:pk>/', views.saved_classes, name='saved-class-detail'),
]