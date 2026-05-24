from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import UserProfile


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'userprofile'):
        instance.userprofile.save()


# Create a default admin user in DEBUG for development convenience
try:
    from django.contrib.auth import get_user_model
    from django.db import OperationalError, ProgrammingError
    User = get_user_model()
    if settings.DEBUG:
        try:
            if not User.objects.filter(username='admin').exists():
                User.objects.create_superuser('admin', 'admin@example.com', 'adminpass')
        except (OperationalError, ProgrammingError):
            # Database might not be ready (migrations not applied) — skip silently
            pass
except Exception:
    # Import errors or app registry issues during startup; ignore in production
    pass
