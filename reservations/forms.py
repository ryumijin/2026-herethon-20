from django import forms

from .models import Attendance, Reservation


class ReservationForm(forms.Form):
    schedule_id = forms.IntegerField(widget=forms.HiddenInput)


class ReservationStatusForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ('status',)


class AttendanceStatusForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ('status',)
