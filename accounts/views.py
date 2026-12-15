from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .emails import send_verification_email
from .forms import ProfileForm, SignUpForm
from .verification import user_from_token


def signup(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            send_verification_email(request, user)
            messages.success(request, f'Welcome, {user.username}! Check your inbox to confirm your email.')
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})


@login_required
def profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile saved.')
            return redirect('accounts:profile')
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})


def verify_email(request, token):
    # GET only shows a button: mail scanners that open links must not verify anyone.
    user = user_from_token(token)
    if user is None:
        return render(request, 'accounts/verify_email.html', {'valid': False}, status=400)
    if request.method == 'POST':
        user.email_verified = True
        user.save(update_fields=['email_verified'])
        messages.success(request, 'Email confirmed. You can create rooms now.')
        return redirect('home')
    return render(request, 'accounts/verify_email.html', {'valid': True, 'email': user.email})


@login_required
@require_POST
def resend_verification(request):
    if request.user.email_verified:
        messages.info(request, 'Your email is already confirmed.')
    else:
        send_verification_email(request, request.user)
        messages.success(request, f'We sent a new link to {request.user.email}.')
    return redirect('accounts:profile')
