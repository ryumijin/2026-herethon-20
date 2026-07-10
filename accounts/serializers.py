from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import AthleteVerification

User = get_user_model()


class UserSignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = (
            'id',
            'email',
            'password',
            'nickname',
            'profile_image',
            'region',
            'role',
            'is_verified_athlete',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'role', 'is_verified_athlete', 'created_at', 'updated_at')

    def create(self, validated_data):
        password = validated_data.pop('password')
        return User.objects.create_user(password=password, **validated_data)


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id',
            'email',
            'nickname',
            'profile_image',
            'region',
            'role',
            'is_verified_athlete',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'email', 'role', 'is_verified_athlete', 'created_at', 'updated_at')


class AthleteVerificationSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = AthleteVerification
        fields = (
            'id',
            'user',
            'sport',
            'organization',
            'career_period',
            'career_description',
            'proof_file',
            'status',
            'submitted_at',
            'reviewed_at',
        )
        read_only_fields = ('id', 'user', 'status', 'submitted_at', 'reviewed_at')

    def validate(self, attrs):
        request = self.context['request']
        if request.method == 'POST' and hasattr(request.user, 'athlete_verification'):
            raise serializers.ValidationError('이미 선수 인증 신청 내역이 있습니다.')
        return attrs

    def create(self, validated_data):
        return AthleteVerification.objects.create(user=self.context['request'].user, **validated_data)
