import os
import re

from django import forms
from django.contrib.auth.forms import UserCreationForm
from PIL import Image, UnidentifiedImageError

from .models import CustomUser

MAX_PROFILE_PHOTO_BYTES = 5 * 1024 * 1024  # 5 MB
ALLOWED_PROFILE_EXTS = {'.jpg', '.jpeg', '.png', '.webp'}
ALLOWED_PROFILE_FORMATS = {'JPEG', 'PNG', 'WEBP'}
CONTACT_RE = re.compile(r'^[0-9+\-\s()]{7,15}$')


def _validate_contact(value):
    cleaned = (value or '').strip()
    if cleaned and not CONTACT_RE.match(cleaned):
        raise forms.ValidationError("Enter a valid contact number (7 to 15 digits, spaces, +, or -).")
    return cleaned


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = CustomUser
        # ISS-01 / BR-09: never expose role on public registration; staff accounts are created via Django Admin.
        fields = ['username', 'email', 'first_name', 'last_name', 'contact_number']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        autocomplete_map = {
            'username': 'username',
            'email': 'email',
            'first_name': 'given-name',
            'last_name': 'family-name',
            'contact_number': 'tel',
            'password1': 'new-password',
            'password2': 'new-password',
        }
        for name, field in self.fields.items():
            field.widget.attrs.setdefault('class', 'form-control')
            if name in autocomplete_map:
                field.widget.attrs.setdefault('autocomplete', autocomplete_map[name])

    def clean_email(self):
        email = (self.cleaned_data.get('email') or '').strip().lower()
        if CustomUser.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email

    def clean_contact_number(self):
        return _validate_contact(self.cleaned_data.get('contact_number'))

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'resident'  # ISS-01: enforce resident role server-side
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class ProfileUpdateForm(forms.ModelForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'contact_number', 'profile_photo']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        autocomplete_map = {
            'first_name': 'given-name',
            'last_name': 'family-name',
            'email': 'email',
            'contact_number': 'tel',
        }
        for name, field in self.fields.items():
            field.widget.attrs.setdefault('class', 'form-control')
            if name in autocomplete_map:
                field.widget.attrs.setdefault('autocomplete', autocomplete_map[name])
        self.fields['profile_photo'].widget.attrs.setdefault('accept', '.jpg,.jpeg,.png,.webp')

    def clean_email(self):
        email = (self.cleaned_data.get('email') or '').strip().lower()
        qs = CustomUser.objects.filter(email__iexact=email)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("This email is already in use by another account.")
        return email

    def clean_contact_number(self):
        return _validate_contact(self.cleaned_data.get('contact_number'))

    def clean_profile_photo(self):
        photo = self.cleaned_data.get('profile_photo')
        # Only validate newly uploaded files (not already-saved FieldFile references)
        if not photo or not hasattr(photo, 'content_type'):
            return photo
        ext = os.path.splitext(photo.name)[1].lower()
        if ext not in ALLOWED_PROFILE_EXTS:
            raise forms.ValidationError("Profile photo must be a JPEG, PNG, or WebP image.")
        if photo.size > MAX_PROFILE_PHOTO_BYTES:
            raise forms.ValidationError("Profile photo must be 5 MB or smaller.")
        if photo.size == 0:
            raise forms.ValidationError("Uploaded profile photo is empty.")
        try:
            with Image.open(photo) as img:
                fmt = img.format
                img.verify()
        except (UnidentifiedImageError, OSError):
            raise forms.ValidationError("Uploaded file is not a valid image.")
        finally:
            photo.seek(0)
        if fmt not in ALLOWED_PROFILE_FORMATS:
            raise forms.ValidationError("Profile photo content must be JPEG, PNG, or WebP.")
        return photo
