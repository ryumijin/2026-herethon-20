from django import forms

from .models import Class, ClassImage, ClassSchedule, Notice, Review, Sport


class SportForm(forms.ModelForm):
    class Meta:
        model = Sport
        fields = ('name',)


class ClassForm(forms.ModelForm):
    class Meta:
        model = Class
        exclude = ('host', 'created_at', 'updated_at')
        widgets = {
            'description': forms.Textarea(attrs={'class': 'textarea-input', 'rows': 4}),
            'target': forms.TextInput(attrs={'placeholder': '예) 테니스를 처음 배우는 성인 누구나'}),
        }


class ClassImageForm(forms.ModelForm):
    class Meta:
        model = ClassImage
        exclude = ('class_obj',)


class ClassScheduleForm(forms.ModelForm):
    class Meta:
        model = ClassSchedule
        exclude = ('class_obj', 'current_participants')
        widgets = {
            'start_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }


class NoticeForm(forms.ModelForm):
    class Meta:
        model = Notice
        exclude = ('class_obj', 'created_at')


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        exclude = ('user', 'class_obj', 'created_at')
