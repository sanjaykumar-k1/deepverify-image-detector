from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Scan


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

from .models import Scan

IMAGE_EXT = ['jpg', 'jpeg', 'png', 'webp']
VIDEO_EXT = ['mp4', 'avi', 'mov', 'mkv']


class UploadForm(forms.ModelForm):
    class Meta:
        model = Scan
        fields = ['media']

    def clean_media(self):
        f = self.cleaned_data['media']
        ext = f.name.rsplit('.', 1)[-1].lower()
        if ext not in IMAGE_EXT + VIDEO_EXT:
            raise forms.ValidationError('Only jpg, png, webp images or mp4, avi, mov, mkv videos allowed.')
        if f.size > 50 * 1024 * 1024:
            raise forms.ValidationError('File too large (max 50 MB).')
        return f