"""Forms for resident signup, login, and profile avatar management."""

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from .models import UserProfile
from .validators import validate_profile_image


class UserRegisterForm(UserCreationForm):
    """Signup form capturing resident details and optional avatar image."""

    first_name = forms.CharField(
        max_length=60,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First name'}),
    )
    last_name = forms.CharField(
        max_length=60,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last name'}),
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'resident@campus.edu'}),
    )
    housing_block = forms.CharField(
        max_length=80,
        required=False,
        initial='PG Hostel Block A',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Block B, Room 204'}),
    )
    profile_image = forms.ImageField(
        required=False,
        validators=[validate_profile_image],
        widget=forms.ClearableFileInput(
            attrs={'class': 'form-control', 'accept': '.jpg,.jpeg,.png,.webp'}
        ),
        help_text='Optional. JPG, JPEG, PNG, or WEBP up to 2 MB.',
    )

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name in ('username', 'password1', 'password2'):
            self.fields[field_name].widget.attrs.update({'class': 'form-control'})

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email address already exists.')
        return email

    def clean_profile_image(self):
        image = self.cleaned_data.get('profile_image')
        if image:
            validate_profile_image(image)
        return image


class UserLoginForm(AuthenticationForm):
    """Styled authentication form for resident login."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter your username',
            'autofocus': True,
        })
        self.fields['password'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter your password',
        })


class UserUpdateForm(forms.ModelForm):
    """Form for editing user name and email."""

    first_name = forms.CharField(
        max_length=60,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
    )
    last_name = forms.CharField(
        max_length=60,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control'}),
    )

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Another account is already using this email address.')
        return email


class ProfileUpdateForm(forms.ModelForm):
    """Form for updating housing block and uploading/replacing avatar image."""

    housing_block = forms.CharField(
        max_length=80,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Block B, Room 204'}),
    )
    profile_image = forms.ImageField(
        required=False,
        validators=[validate_profile_image],
        widget=forms.FileInput(
            attrs={'class': 'form-control', 'accept': '.jpg,.jpeg,.png,.webp'}
        ),
        help_text='Accepted formats: JPG, JPEG, PNG, WEBP. Maximum size: 2 MB.',
    )

    class Meta:
        model = UserProfile
        fields = ('housing_block', 'profile_image')

    def clean_profile_image(self):
        image = self.cleaned_data.get('profile_image')
        if image:
            validate_profile_image(image)
        return image
