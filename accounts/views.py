import logging

from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages

from .models import UserPreferences
from .forms import UserRegistrationForm, UserLoginForm, UserPreferencesForm, ProfileUpdateForm
from .email_utils import send_template_email

from django.contrib.auth import views as auth_views
from django.urls import reverse, reverse_lazy
from django.utils import timezone

logger = logging.getLogger(__name__)

# User Registration
def register(request):

    if request.method == "POST":
        form = UserRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()

            send_template_email(
                subject="Welcome to JobFlow!",
                template_name="emails/welcome.html",
                recipient=user.email,
                context={
                    "username": user.get_username(),
                },
            )

            return redirect("accounts:login")

    else:
        form = UserRegistrationForm()

    return render(
        request,
        "accounts/register.html",
        {"form": form}
    )


# User Login 
def user_login(request):

    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = UserLoginForm(request, data=request.POST)

        if form.is_valid():
            email = form.cleaned_data["username"]
            password = form.cleaned_data["password"]

            user = authenticate(
                request,
                username=email,
                password=password,
            )

            if user is not None:
                login(request, user)

                return redirect("dashboard")

    else:
        form = UserLoginForm()

    return render(
        request,
        "accounts/login.html",
        {"form": form}
    )


# User Logout
@login_required
def user_logout(request):
    logout(request)
    return redirect("home")


# User Preferences
@login_required
def settings_page(request):
    preferences, created = UserPreferences.objects.get_or_create(
        user=request.user
    )

    if request.method == "POST":
        form = UserPreferencesForm(
            request.POST,
            instance=preferences
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Settings saved successfully!"
            )

            return redirect("accounts:settings")

    else:
        form = UserPreferencesForm(instance=preferences)

    return render(
        request,
        "accounts/settings.html",
        {"form": form}
    )


@login_required
def change_password(request):
    if request.method == "POST":
        form = PasswordChangeForm(request.user, request.POST)

        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)

            send_template_email(
                subject="Your JobFlow password was changed",
                template_name="emails/password_change.html",
                recipient=user.email,
                context={
                    "username": user.get_username(),
                },
            )

            messages.success(request, "Password changed successfully.")
            return redirect("accounts:settings")
    else:
        form = PasswordChangeForm(request.user)

    return render(
        request,
        "accounts/change_password.html",
        {"form": form}
    )


@login_required
def profile(request):
    return render(request, "accounts/profile.html")


@login_required
def edit_profile(request):
    if request.method == "POST":
        form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=request.user
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect("accounts:profile")

    else:
        form = ProfileUpdateForm(instance=request.user)

    return render(
        request,
        "accounts/edit_profile.html",
        {"form": form}
    )


# Custom Password Reset Confirm View
class CustomPasswordResetConfirmView(auth_views.PasswordResetConfirmView):

    template_name = "accounts/password_reset_confirm.html"
    success_url = reverse_lazy("accounts:password_reset_complete")

    def form_valid(self, form):
        # Save the new password first
        response = super().form_valid(form)

        user = self.user

        # Send password changed confirmation email
        try:
            send_template_email(
                subject="Your JobFlow Password Has Been Changed",
                template_name="accounts/emails/password_changed.html",
                recipient=user.email,
                context={
                    "user": user,
                    "login_url": self.request.build_absolute_uri(
                        reverse("accounts:login")
                    ),
                    "current_year": timezone.now().year,
                },
            )

        except Exception:
            logger.exception(
                "Failed to send password change email to %s",
                user.email,
            )

        return response