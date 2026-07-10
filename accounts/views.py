from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import generics, permissions, response, serializers, views

from .models import AthleteVerification
from .serializers import AthleteVerificationSerializer, UserProfileSerializer, UserSignupSerializer


class SignupAPIView(generics.CreateAPIView):
    serializer_class = UserSignupSerializer
    permission_classes = [permissions.AllowAny]


class MeAPIView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class AthleteVerificationGuideAPIView(views.APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        summary='선수 인증 안내',
        description='선수 인증 신청에 필요한 입력 항목과 상태값을 안내합니다.',
        responses=inline_serializer(
            name='AthleteVerificationGuide',
            fields={
                'required_fields': serializers.ListField(child=serializers.CharField()),
                'optional_fields': serializers.ListField(child=serializers.CharField()),
                'statuses': serializers.ListField(child=serializers.CharField()),
                'description': serializers.CharField(),
            },
        ),
    )
    def get(self, request):
        return response.Response(
            {
                'required_fields': [
                    'sport',
                    'career_period',
                    'career_description',
                    'proof_file',
                ],
                'optional_fields': ['organization'],
                'statuses': [choice[0] for choice in AthleteVerification.Status.choices],
                'description': '종목, 활동 기간, 소속, 주요 경력과 증빙 자료를 제출하면 관리자가 검토합니다.',
            }
        )


class AthleteVerificationAPIView(generics.ListCreateAPIView):
    serializer_class = AthleteVerificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return AthleteVerification.objects.none()
        return AthleteVerification.objects.filter(user=self.request.user)
