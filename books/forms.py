"""Forms and server-side validation for book listings and borrowing inquiries."""

from django import forms
from .models import Book, BorrowInquiry
from .validators import normalize_isbn, validate_isbn


class BookForm(forms.ModelForm):
    """Form for creating and updating book exchange listings."""

    class Meta:
        model = Book
        fields = [
            'title',
            'author',
            'isbn',
            'edition',
            'copy_count',
            'availability_status',
            'condition',
            'description',
        ]
        widgets = {
            'title': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'e.g., Operating System Concepts',
                    'minlength': '2',
                    'maxlength': '160',
                    'required': True,
                }
            ),
            'author': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'e.g., Abraham Silberschatz',
                    'minlength': '2',
                    'maxlength': '120',
                    'required': True,
                }
            ),
            'isbn': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': '978-0-13-468599-1 or 0134685997',
                    'pattern': r'[0-9Xx\-\s]{10,20}',
                    'title': 'Enter a valid 10-digit or 13-digit ISBN (hyphens allowed).',
                    'required': True,
                }
            ),
            'edition': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'min': '1',
                    'max': '50',
                    'step': '1',
                    'required': True,
                }
            ),
            'copy_count': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'min': '1',
                    'max': '100',
                    'step': '1',
                    'required': True,
                }
            ),
            'availability_status': forms.Select(
                attrs={
                    'class': 'form-control',
                    'required': True,
                }
            ),
            'condition': forms.Select(
                attrs={
                    'class': 'form-control',
                    'required': True,
                }
            ),
            'description': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'minlength': '10',
                    'placeholder': 'Notes on course relevance, markings, or preferred swap subjects.',
                    'required': True,
                }
            ),
        }

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        if len(title) < 2:
            raise forms.ValidationError('Book title must be at least 2 characters long.')
        return title

    def clean_author(self):
        author = self.cleaned_data['author'].strip()
        if len(author) < 2:
            raise forms.ValidationError('Author name must be at least 2 characters long.')
        return author

    def clean_isbn(self):
        raw_isbn = self.cleaned_data['isbn'].strip()
        validate_isbn(raw_isbn)
        return normalize_isbn(raw_isbn)

    def clean_edition(self):
        edition = self.cleaned_data.get('edition')
        if edition is None or edition < 1 or edition > 50:
            raise forms.ValidationError('Edition must be between 1 and 50.')
        return edition

    def clean_copy_count(self):
        copy_count = self.cleaned_data.get('copy_count')
        if copy_count is None or copy_count < 1 or copy_count > 100:
            raise forms.ValidationError('Copy count must be between 1 and 100.')
        return copy_count

    def clean_description(self):
        description = self.cleaned_data['description'].strip()
        if len(description) < 10:
            raise forms.ValidationError('Description must be at least 10 characters long.')
        return description


class BookStatusForm(forms.ModelForm):
    """Lightweight form for quick availability status updates by the owner."""

    class Meta:
        model = Book
        fields = ['availability_status']
        widgets = {
            'availability_status': forms.Select(attrs={'class': 'form-control', 'required': True}),
        }


class BorrowInquiryForm(forms.ModelForm):
    """Form for submitting a validated borrowing or swap inquiry on a book."""

    class Meta:
        model = BorrowInquiry
        fields = [
            'requester_name',
            'requester_email',
            'request_type',
            'preferred_duration_days',
            'message',
        ]
        widgets = {
            'requester_name': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Your full name',
                    'minlength': '2',
                    'required': True,
                }
            ),
            'requester_email': forms.EmailInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'you@campus.edu',
                    'required': True,
                }
            ),
            'request_type': forms.Select(
                attrs={
                    'class': 'form-control',
                    'required': True,
                }
            ),
            'preferred_duration_days': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'min': '1',
                    'max': '30',
                    'step': '1',
                    'required': True,
                }
            ),
            'message': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 3,
                    'minlength': '10',
                    'placeholder': 'Mention pickup availability or book offered for swap.',
                    'required': True,
                }
            ),
        }

    def clean_requester_name(self):
        name = self.cleaned_data['requester_name'].strip()
        if len(name) < 2:
            raise forms.ValidationError('Requester name must be at least 2 characters.')
        return name

    def clean_requester_email(self):
        return self.cleaned_data['requester_email'].strip().lower()

    def clean_preferred_duration_days(self):
        days = self.cleaned_data.get('preferred_duration_days')
        if days is None or days < 1 or days > 30:
            raise forms.ValidationError('Preferred duration must be between 1 and 30 days.')
        return days

    def clean_message(self):
        message = self.cleaned_data['message'].strip()
        if len(message) < 10:
            raise forms.ValidationError('Inquiry message must be at least 10 characters long.')
        return message
