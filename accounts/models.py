"""User profile model storing resident housing details and avatar."""

from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from .validators import validate_profile_image


class UserProfile(models.Model):
    """Resident profile linked 1-to-1 with Django's User model."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    profile_image = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        validators=[validate_profile_image],
        help_text='Allowed formats: JPG, JPEG, PNG, WEBP (max 2 MB).',
    )
    housing_block = models.CharField(
        max_length=80,
        blank=True,
        default='PG Hostel Block A',
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.user.username} Avatar Profile'


@receiver(post_save, sender=User)
def ensure_user_profile(sender, instance, created, **kwargs):
    """Ensure every user automatically gets an associated UserProfile."""
    if created:
        UserProfile.objects.get_or_create(user=instance)
