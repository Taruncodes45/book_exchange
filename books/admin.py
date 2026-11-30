"""Admin configuration for Book and BorrowInquiry."""

from django.contrib import admin
from .models import Book, BorrowInquiry


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'isbn', 'edition', 'copy_count', 'availability_status', 'owner')
    list_filter = ('availability_status', 'condition')
    search_fields = ('title', 'author', 'isbn', 'owner__username')


@admin.register(BorrowInquiry)
class BorrowInquiryAdmin(admin.ModelAdmin):
    list_display = ('book', 'requester', 'request_type', 'preferred_duration_days', 'created_at')
    list_filter = ('request_type',)
    search_fields = ('book__title', 'requester__username', 'requester_email')
