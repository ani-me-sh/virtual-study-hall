from django import forms

from .models import Room


class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = ['name', 'topic', 'description', 'is_private']
        labels = {'is_private': 'Private (invite only)'}
        help_texts = {'topic': 'One short tag, e.g. "math".'}
        widgets = {'description': forms.Textarea(attrs={'rows': 4})}

    def clean_name(self):
        name = self.cleaned_data['name'].strip()
        if len(name) < 3:
            raise forms.ValidationError('Use at least 3 characters.')
        return name
