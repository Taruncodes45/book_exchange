"""Views for resident signup, login, logout, and avatar management."""

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.files.storage import default_storage
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from .forms import ProfileUpdateForm, UserLoginForm, UserRegisterForm, UserUpdateForm
from .models import UserProfile


def register_view(request):
    """Register a new resident account with optional avatar image."""
    if request.user.is_authenticated:
        return redirect('books:book_list')

    if request.method == 'POST':
        form = UserRegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data['email']
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.save()

            profile, _ = UserProfile.objects.get_or_create(user=user)
            housing_block = form.cleaned_data.get('housing_block', '').strip()
            if housing_block:
                profile.housing_block = housing_block
            profile_image = form.cleaned_data.get('profile_image')
            if profile_image:
                profile.profile_image = profile_image
            profile.save()

            messages.success(request, 'Account created successfully! Please log in.')
            return redirect('accounts:login')
    else:
        form = UserRegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Authenticate an existing resident."""
    if request.user.is_authenticated:
        return redirect('books:book_list')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome, {user.get_full_name() or user.username}!')
            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
                return redirect(next_url)
            return redirect('books:book_list')
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


@require_POST
def logout_view(request):
    """Log out the current user via POST request."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('books:book_list')


@login_required
def profile_view(request):
    """Display and update resident profile details and avatar."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    old_image_name = profile.profile_image.name if profile.profile_image else None

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            updated_profile = profile_form.save()

            new_image_name = updated_profile.profile_image.name if updated_profile.profile_image else None
            if (
                'profile_image' in request.FILES
                and old_image_name
                and old_image_name != new_image_name
                and default_storage.exists(old_image_name)
            ):
                default_storage.delete(old_image_name)

            messages.success(request, 'Your profile and avatar have been updated.')
            return redirect('accounts:profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)

    return render(
        request,
        'accounts/profile.html',
        {
            'user_form': user_form,
            'profile_form': profile_form,
            'profile': profile,
        },
    )
