import logging

from django.db import transaction
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.urls import reverse
from accounts.email_utils import send_template_email

logger = logging.getLogger(__name__)


class JobFlowSocialAccountAdapter(DefaultSocialAccountAdapter):

    def save_user(self, request, sociallogin, form=None):

        # Create the user and save the Google social account
        user = super().save_user(
            request,
            sociallogin,
            form=form
        )

        # Dashboard url
        dashboard_url = request.build_absolute_uri(reverse("dashboard"))

        # Prepare welcome email
        context = {
            "username": user.full_name or user.email,
            "dashboard_url": dashboard_url
        }

        def send_welcome():
            try:
                send_template_email(
                    subject="Welcome to JobFlow!",
                    template_name="emails/welcome.html",
                    recipient=user.email,
                    context=context,
                )
            except Exception:
                logger.exception(
                    "Failed to send Google signup welcome email to %s",
                    user.email
                )

        # Send after the database transaction commits
        transaction.on_commit(send_welcome)

        return user