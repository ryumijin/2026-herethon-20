from django import forms
from django.contrib.auth import get_user_model

from .models import AthleteVerification

User = get_user_model()


class SignupForm(forms.ModelForm):
    password = forms.CharField(label='비밀번호', min_length=8, widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ('email', 'nickname', 'region')
        widgets = {
            'region': forms.TextInput(attrs={
                'readonly': 'readonly',
                'placeholder': '활동 지역을 선택해 주세요.',
                'style': 'flex:1; border:none; outline:none; background:none; font:inherit; color:inherit; cursor:pointer;',
            }),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('nickname', 'email', 'region')


class AthleteVerificationForm(forms.ModelForm):
    class Meta:
        model = AthleteVerification
        fields = ('sport', 'organization', 'career_period', 'career_description', 'proof_file')
