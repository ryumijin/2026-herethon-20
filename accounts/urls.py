from django.urls import path

from . import views

urlpatterns = [
    path('signup/', views.signup, name='signup'),
    path('me/', views.me, name='me'),
    path(
        'athlete-verification/guide/',
        views.athlete_verification_guide,
        name='athlete-verification-guide',
    ),
    path(
        'athlete-verification/',
        views.athlete_verification,
        name='athlete-verification',
    ),
]
