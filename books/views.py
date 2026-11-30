"""Views for book catalog pagination, ORM CRUD, ownership checks, and inquiries."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.core.paginator import EmptyPage, Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import BookForm, BookStatusForm, BorrowInquiryForm
from .models import Book


def _can_manage_book(user, book):
    """Only the listing owner or staff may update or delete a book."""
    return user.is_authenticated and (book.owner_id == user.id or user.is_staff)


def book_list(request):
    """Display paginated book catalog (5 per page) with search and status filters."""
    queryset = Book.objects.select_related('owner', 'owner__profile').all()

    search_query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()

    if search_query:
        queryset = queryset.filter(
            Q(title__icontains=search_query)
            | Q(author__icontains=search_query)
            | Q(isbn__icontains=search_query)
        )

    valid_statuses = {choice[0] for choice in Book.STATUS_CHOICES}
    if status_filter in valid_statuses:
        queryset = queryset.filter(availability_status=status_filter)
    else:
        status_filter = ''

    paginator = Paginator(queryset, 5)
    raw_page = request.GET.get('page', '1')
    page_warning = None

    try:
        page_number = int(raw_page)
        if page_number < 1:
            page_warning = 'Page numbers start at 1. Showing page 1.'
            page_obj = paginator.page(1)
        else:
            page_obj = paginator.page(page_number)
    except (ValueError, TypeError):
        page_warning = 'Invalid page parameter provided. Showing page 1.'
        page_obj = paginator.page(1)
    except EmptyPage:
        page_warning = (
            f'Page {raw_page} is out of range (1 to {paginator.num_pages}). Showing page {paginator.num_pages}.'
        )
        page_obj = paginator.page(paginator.num_pages)

    context = {
        'page_obj': page_obj,
        'books': page_obj.object_list,
        'total_books': paginator.count,
        'page_warning': page_warning,
        'search_query': search_query,
        'status_filter': status_filter,
        'status_choices': Book.STATUS_CHOICES,
    }
    return render(request, 'books/book_list.html', context)


def book_detail(request, pk):
    """Display book details and handle validated borrowing/swap inquiries."""
    book = get_object_or_404(
        Book.objects.select_related('owner', 'owner__profile'),
        pk=pk,
    )
    can_manage = _can_manage_book(request.user, book)
    status_form = BookStatusForm(instance=book) if can_manage else None

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if book.owner_id == request.user.id:
            messages.error(request, 'You cannot submit a borrowing inquiry for your own listing.')
            return redirect('books:book_detail', pk=book.pk)
        if book.availability_status == Book.STATUS_BORROWED:
            messages.error(request, 'This book is currently marked as Borrowed and cannot accept new requests.')
            return redirect('books:book_detail', pk=book.pk)

        inquiry_form = BorrowInquiryForm(request.POST)
        if inquiry_form.is_valid():
            inquiry = inquiry_form.save(commit=False)
            inquiry.book = book
            inquiry.requester = request.user
            inquiry.save()
            messages.success(request, 'Your borrowing/swap inquiry has been sent to the owner.')
            return redirect('books:book_detail', pk=book.pk)
    else:
        initial_data = {}
        if request.user.is_authenticated:
            initial_data = {
                'requester_name': request.user.get_full_name() or request.user.username,
                'requester_email': request.user.email,
            }
        inquiry_form = BorrowInquiryForm(initial=initial_data)

    inquiries = []
    if can_manage:
        inquiries = book.inquiries.select_related('requester').all()
    elif request.user.is_authenticated:
        inquiries = book.inquiries.filter(requester=request.user)

    return render(
        request,
        'books/book_detail.html',
        {
            'book': book,
            'can_manage': can_manage,
            'status_form': status_form,
            'inquiry_form': inquiry_form,
            'inquiries': inquiries,
        },
    )


@login_required
def book_create(request):
    """Create a new book listing owned by the logged-in resident."""
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            book.owner = request.user
            book.save()
            messages.success(request, f'Book listing "{book.title}" created successfully.')
            return redirect('books:book_detail', pk=book.pk)
    else:
        form = BookForm()

    return render(
        request,
        'books/book_form.html',
        {
            'form': form,
            'page_title': 'List a New Book',
            'submit_label': 'Publish Book Listing',
            'is_edit': False,
        },
    )


@login_required
def book_update(request, pk):
    """Update a book listing (strictly restricted to owner or staff)."""
    book = get_object_or_404(Book, pk=pk)
    if not _can_manage_book(request.user, book):
        raise PermissionDenied('Only the listing owner or staff may edit this book.')

    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            updated = form.save()
            messages.success(request, f'Book listing "{updated.title}" updated successfully.')
            return redirect('books:book_detail', pk=updated.pk)
    else:
        form = BookForm(instance=book)

    return render(
        request,
        'books/book_form.html',
        {
            'form': form,
            'book': book,
            'page_title': f'Edit Book: {book.title}',
            'submit_label': 'Update Book Listing',
            'is_edit': True,
        },
    )


@login_required
@require_POST
def book_update_status(request, pk):
    """Quickly update availability status via POST (owner or staff only)."""
    book = get_object_or_404(Book, pk=pk)
    if not _can_manage_book(request.user, book):
        raise PermissionDenied('Only the listing owner or staff may change availability.')

    form = BookStatusForm(request.POST, instance=book)
    if form.is_valid():
        updated = form.save()
        messages.success(
            request,
            f'Availability updated to "{updated.get_availability_status_display()}".',
        )
    else:
        messages.error(request, 'Invalid availability status selected.')

    return redirect('books:book_detail', pk=book.pk)


@login_required
def book_delete(request, pk):
    """Confirm and delete a book listing via POST (owner or staff only)."""
    book = get_object_or_404(Book, pk=pk)
    if not _can_manage_book(request.user, book):
        raise PermissionDenied('Only the listing owner or staff may delete this book.')

    if request.method == 'POST':
        title = book.title
        book.delete()
        messages.success(request, f'Book listing "{title}" deleted successfully.')
        return redirect('books:book_list')

    return render(request, 'books/book_confirm_delete.html', {'book': book})
