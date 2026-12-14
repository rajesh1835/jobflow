from django.urls import path
from .views import register, user_login, user_logout, settings_page, change_password, profile, edit_profile
from django.contrib.auth import views as auth_views
from .views import CustomPasswordResetConfirmView

app_name = "accounts"

urlpatterns = [
    path("register/", register, name="register"),
    path("login/", user_login, name="login"),
    path("logout/", user_logout, name="logout"),
    path("settings/", settings_page, name="settings"),
    path("password/change/", change_password, name="change_password"),
    path("profile/", profile, name="profile"),
    path("profile/edit/", edit_profile, name="edit_profile"),

    # Step 1: Request password reset
    path(
        "forgot-password/",
        auth_views.PasswordResetView.as_view(
            template_name="accounts/password_reset_form.html",
            email_template_name="accounts/emails/password_reset_email.txt",
            html_email_template_name="accounts/emails/password_reset_email.html",
            subject_template_name="accounts/emails/password_reset_subject.txt",
            success_url="/jf/v1/accounts/forgot-password/sent/",
        ),
        name="password_reset",
    ),

    # Step 2: Email sent confirmation
    path(
        "forgot-password/sent/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="accounts/password_reset_done.html"
        ),
        name="password_reset_done",
    ),

    # Step 3: Confirm new password and send confirmation email
    path(
        "reset/<uidb64>/<token>/",
        CustomPasswordResetConfirmView.as_view(),
        name="password_reset_confirm",
    ),

    # Step 4: Password changed successfully
    path(
        "reset/complete/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="accounts/password_reset_complete.html"
        ),
        name="password_reset_complete",
    ),
]