from django.urls import path
from .views import dashboard, interviews, analytics, search_suggestions


urlpatterns = [
    path("", dashboard, name="dashboard"),
    path("interviews/", interviews, name="interviews"),
    path("analytics/", analytics, name="analytics"),
    path("search/suggestions/", search_suggestions, name="search_suggestions"),
]