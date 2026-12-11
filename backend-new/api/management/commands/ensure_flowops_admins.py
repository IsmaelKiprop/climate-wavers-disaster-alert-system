"""Ensure the named FlowOps operators have Django superuser access.

Missing accounts are created only when their individual password secret is set.
Existing passwords are never changed by this command.
"""

import os

from django.core.management.base import BaseCommand

from api.models import User


FLOWOPS_ADMINS = (
    {
        "email": "hello@flowops.africa",
        "username": "flowops",
        "first_name": "FlowOps",
        "last_name": "Admin",
        "password_env": "FLOWOPS_HELLO_ADMIN_PASSWORD",
    },
    {
        "email": "flowopsafrica@gmail.com",
        "username": "flowops-gmail",
        "first_name": "FlowOps",
        "last_name": "Admin",
        "password_env": "FLOWOPS_GMAIL_ADMIN_PASSWORD",
    },
    {
        "email": "ismael@flowops.africa",
        "username": "ismael-flowops",
        "first_name": "Ismael",
        "last_name": "Kiprop",
        "password_env": "ISMAEL_FLOWOPS_ADMIN_PASSWORD",
    },
)


class Command(BaseCommand):
    help = "Ensure the three configured FlowOps operators are Django superusers."

    def handle(self, *args, **options):
        created = 0
        promoted = 0
        unchanged = 0
        awaiting_password = []

        for admin in FLOWOPS_ADMINS:
            email = admin["email"]
            user = User.objects.filter(email__iexact=email).first()
            password = os.environ.get(admin["password_env"])
            valid_password = bool(
                password and len(password) >= 16 and not password.isspace()
            )

            if user:
                changed_fields = []
                for field, value in (
                    ("is_active", True),
                    ("is_staff", True),
                    ("is_superuser", True),
                    ("is_verified", True),
                ):
                    if getattr(user, field) != value:
                        setattr(user, field, value)
                        changed_fields.append(field)

                # The tree-project seed creates hello@flowops.africa with an
                # unusable password. Give such an account its configured secret.
                if not user.has_usable_password():
                    if valid_password:
                        user.set_password(password)
                        changed_fields.append("password")
                    else:
                        awaiting_password.append(admin["password_env"])

                if changed_fields:
                    user.save(update_fields=changed_fields)
                    promoted += 1
                    self.stdout.write(self.style.SUCCESS(f"Granted admin access to {email}"))
                else:
                    unchanged += 1
                continue

            if not valid_password:
                awaiting_password.append(admin["password_env"])
                continue

            User.objects.create_user(
                email=email,
                username=admin["username"],
                first_name=admin["first_name"],
                last_name=admin["last_name"],
                country="Kenya",
                state="Nairobi",
                gender="male",
                password=password,
                is_active=True,
                is_staff=True,
                is_superuser=True,
                is_verified=True,
            )
            created += 1
            self.stdout.write(self.style.SUCCESS(f"Created FlowOps admin {email}"))

        self.stdout.write(
            self.style.SUCCESS(
                f"FlowOps admins ready. created={created} promoted={promoted} unchanged={unchanged}"
            )
        )
        if awaiting_password:
            self.stdout.write(
                self.style.WARNING(
                    "Missing accounts were skipped; set each listed Render secret to a unique "
                    "password of at least 16 characters to create it: "
                    + ", ".join(awaiting_password)
                )
            )
