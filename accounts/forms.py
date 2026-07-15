from django import forms
from django.contrib.auth import get_user_model

from .models import AthleteVerification

User = get_user_model()


class SignupForm(forms.ModelForm):
    password = forms.CharField(label='비밀번호', min_length=8, widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ('email', 'nickname', 'profile_image', 'region')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('nickname', 'profile_image', 'region')


class AthleteVerificationForm(forms.ModelForm):
    class Meta:
        model = AthleteVerification
        fields = ('sport', 'organization', 'career_period', 'career_description', 'proof_file')
