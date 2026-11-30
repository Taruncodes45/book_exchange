"""Database models for community book listings and borrowing inquiries."""

from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from .validators import validate_isbn


class Book(models.Model):
    """Represents a peer-to-peer textbook or study resource listing."""

    STATUS_AVAILABLE = 'available'
    STATUS_RESERVED = 'reserved'
    STATUS_BORROWED = 'borrowed'

    STATUS_CHOICES = [
        (STATUS_AVAILABLE, 'Available'),
        (STATUS_RESERVED, 'Reserved'),
        (STATUS_BORROWED, 'Borrowed'),
    ]

    CONDITION_LIKE_NEW = 'like_new'
    CONDITION_GOOD = 'good'
    CONDITION_FAIR = 'fair'
    CONDITION_WORN = 'worn'

    CONDITION_CHOICES = [
        (CONDITION_LIKE_NEW, 'Like New'),
        (CONDITION_GOOD, 'Good'),
        (CONDITION_FAIR, 'Fair'),
        (CONDITION_WORN, 'Worn'),
    ]

    title = models.CharField(max_length=160)
    author = models.CharField(max_length=120)
    isbn = models.CharField(
        max_length=20,
        validators=[validate_isbn],
        help_text='Valid ISBN-10 or ISBN-13 (hyphens allowed).',
    )
    edition = models.PositiveIntegerField(
        default=1,
        validators=[
            MinValueValidator(1, message='Edition must be at least 1.'),
            MaxValueValidator(50, message='Edition cannot exceed 50.'),
        ],
    )
    copy_count = models.PositiveIntegerField(
        default=1,
        validators=[
            MinValueValidator(1, message='Copy count must be at least 1.'),
            MaxValueValidator(100, message='Copy count cannot exceed 100.'),
        ],
    )
    availability_status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_AVAILABLE,
    )
    condition = models.CharField(
        max_length=20,
        choices=CONDITION_CHOICES,
        default=CONDITION_GOOD,
    )
    description = models.TextField()
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='books',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} by {self.author}'

    @property
    def badge_class(self):
        """Return CSS class matching the book availability status."""
        return {
            self.STATUS_AVAILABLE: 'badge-available',
            self.STATUS_RESERVED: 'badge-reserved',
            self.STATUS_BORROWED: 'badge-borrowed',
        }.get(self.availability_status, 'badge-available')


class BorrowInquiry(models.Model):
    """Represents a resident's borrowing or book-swap inquiry on a listing."""

    REQUEST_BORROW = 'borrow'
    REQUEST_SWAP = 'swap'

    REQUEST_TYPE_CHOICES = [
        (REQUEST_BORROW, 'Borrow'),
        (REQUEST_SWAP, 'Swap'),
    ]

    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='inquiries',
    )
    requester = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='book_inquiries',
    )
    requester_name = models.CharField(max_length=120)
    requester_email = models.EmailField()
    request_type = models.CharField(
        max_length=20,
        choices=REQUEST_TYPE_CHOICES,
        default=REQUEST_BORROW,
    )
    preferred_duration_days = models.PositiveIntegerField(
        default=14,
        validators=[
            MinValueValidator(1, message='Borrow duration must be at least 1 day.'),
            MaxValueValidator(30, message='Borrow duration cannot exceed 30 days.'),
        ],
    )
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.get_request_type_display()} inquiry for {self.book.title} by {self.requester.username}'
