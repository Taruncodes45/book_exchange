"""Validation helpers for uploaded resident avatar images."""

import os
from django.conf import settings
from django.core.exceptions import ValidationError
from PIL import Image, UnidentifiedImageError

ALLOWED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}
ALLOWED_IMAGE_FORMATS = {'JPEG', 'PNG', 'WEBP'}


def validate_profile_image(image_file):
    """Validate avatar file extension, maximum size, and image payload."""
    if not image_file:
        return

    ext = os.path.splitext(image_file.name)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValidationError(
            'Unsupported file extension. Allowed formats are JPG, JPEG, PNG, and WEBP.'
        )

    max_size = getattr(settings, 'MAX_PROFILE_IMAGE_SIZE', 2 * 1024 * 1024)
    if image_file.size > max_size:
        max_mb = max_size / (1024 * 1024)
        raise ValidationError(
            f'Avatar file size must not exceed {max_mb:.0f} MB.'
        )

    try:
        image_file.seek(0)
        with Image.open(image_file) as img:
            img.verify()
            detected_format = img.format
        if detected_format not in ALLOWED_IMAGE_FORMATS:
            raise ValidationError(
                'Invalid image content. Please upload a valid JPG, JPEG, PNG, or WEBP file.'
            )
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ValidationError(
            'The uploaded file is corrupted or not a valid image.'
        ) from exc
    finally:
        image_file.seek(0)
