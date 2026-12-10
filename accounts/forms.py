from zoneinfo import available_timezones

from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User


class SignUpForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'email']

    def clean_email(self):
        # Store emails in one case, so Ana@x.com and ana@x.com are the same person.
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email


class ProfileForm(forms.ModelForm):
    timezone = forms.ChoiceField(
        label='Time zone',
        choices=[(tz, tz) for tz in sorted(available_timezones())],
    )

    class Meta:
        model = User
        fields = ['first_name', 'timezone']
        labels = {'first_name': 'Display name'}
