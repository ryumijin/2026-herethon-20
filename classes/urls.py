from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ClassImageViewSet,
    ClassScheduleViewSet,
    ClassViewSet,
    NoticeViewSet,
    ReviewViewSet,
    SavedClassViewSet,
    SportViewSet,
)

router = DefaultRouter()
router.register('sports', SportViewSet, basename='sport')
router.register('classes', ClassViewSet, basename='class')
router.register('class-images', ClassImageViewSet, basename='class-image')
router.register('class-schedules', ClassScheduleViewSet, basename='class-schedule')
router.register('notices', NoticeViewSet, basename='notice')
router.register('reviews', ReviewViewSet, basename='review')
router.register('saved-classes', SavedClassViewSet, basename='saved-class')

urlpatterns = [
    path('', include(router.urls)),
]
