from django.urls import path
from .views import register, user_login, user_logout, settings_page, change_password, profile, edit_profile

app_name = "accounts"

urlpatterns = [
    path("register/", register, name="register"),
    path("login/", user_login, name="login"),
    path("logout/", user_logout, name="logout"),
    path("settings/", settings_page, name="settings"),
    path("password/change/", change_password, name="change_password"),
    path("profile/", profile, name="profile"),
    path("profile/edit/", edit_profile, name="edit_profile"),
]