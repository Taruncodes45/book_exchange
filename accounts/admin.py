"""Admin configuration for resident profiles."""

from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'housing_block', 'updated_at')
    search_fields = ('user__username', 'user__email', 'housing_block')
