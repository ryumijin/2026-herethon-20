from django.urls import path

from .views import AthleteVerificationGuideAPIView, AthleteVerificationAPIView, MeAPIView, SignupAPIView

urlpatterns = [
    path('signup/', SignupAPIView.as_view(), name='signup'),
    path('me/', MeAPIView.as_view(), name='me'),
    path(
        'athlete-verification/guide/',
        AthleteVerificationGuideAPIView.as_view(),
        name='athlete-verification-guide',
    ),
    path(
        'athlete-verification/',
        AthleteVerificationAPIView.as_view(),
        name='athlete-verification',
    ),
]
