"""Automated tests for book validation, inquiries, CRUD permissions, and pagination."""

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .models import Book, BorrowInquiry


class BookExchangeCrudAndPaginationTests(TestCase):
    """Test Book listing validation, inquiries, ownership checks, and pagination."""

    def setUp(self):
        self.owner = User.objects.create_user(
            username='owner_user',
            email='owner@campus.edu',
            password='Password#123',
        )
        self.resident = User.objects.create_user(
            username='resident_user',
            email='resident@campus.edu',
            password='Password#123',
        )

    def _valid_book_payload(self, **overrides):
        data = {
            'title': 'Clean Code',
            'author': 'Robert C. Martin',
            'isbn': '978-0-13-235088-4',
            'edition': '1',
            'copy_count': '2',
            'availability_status': Book.STATUS_AVAILABLE,
            'condition': Book.CONDITION_GOOD,
            'description': 'Well-maintained software engineering handbook for postgraduate students.',
        }
        data.update(overrides)
        return data

    def test_empty_catalog_renders_gracefully(self):
        resp = self.client.get(reverse('books:book_list'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'No Book Listings Found')

    def test_book_form_rejects_invalid_isbn_bounds_and_blank_fields(self):
        self.client.login(username='owner_user', password='Password#123')
        resp = self.client.post(
            reverse('books:book_create'),
            self._valid_book_payload(
                title=' ',
                author='A',
                isbn='1234567890',  # invalid ISBN-10 checksum
                edition='0',
                copy_count='150',
                availability_status='invalid_status',
            ),
        )
        self.assertEqual(resp.status_code, 200)
        form = resp.context['form']
        self.assertIn('title', form.errors)
        self.assertIn('author', form.errors)
        self.assertIn('isbn', form.errors)
        self.assertIn('edition', form.errors)
        self.assertIn('copy_count', form.errors)
        self.assertIn('availability_status', form.errors)
        self.assertEqual(Book.objects.count(), 0)

    def test_full_crud_ownership_checks_and_borrowing_inquiry(self):
        self.client.login(username='owner_user', password='Password#123')
        create_resp = self.client.post(reverse('books:book_create'), self._valid_book_payload())
        self.assertEqual(Book.objects.count(), 1)
        book = Book.objects.first()
        self.assertEqual(book.isbn, '9780132350884')
        self.assertRedirects(create_resp, reverse('books:book_detail', args=[book.pk]))

        # Non-owner cannot edit, change status, or delete
        self.client.login(username='resident_user', password='Password#123')
        self.assertEqual(self.client.get(reverse('books:book_update', args=[book.pk])).status_code, 403)
        self.assertEqual(
            self.client.post(
                reverse('books:book_update_status', args=[book.pk]),
                {'availability_status': Book.STATUS_BORROWED},
            ).status_code,
            403,
        )
        self.assertEqual(self.client.post(reverse('books:book_delete', args=[book.pk])).status_code, 403)

        # Resident submits invalid inquiry then valid inquiry
        bad_inq = self.client.post(
            reverse('books:book_detail', args=[book.pk]),
            {
                'requester_name': 'Resident',
                'requester_email': 'bad-email',
                'request_type': BorrowInquiry.REQUEST_BORROW,
                'preferred_duration_days': '45',
                'message': 'short',
            },
        )
        self.assertEqual(bad_inq.status_code, 200)
        self.assertTrue(bad_inq.context['inquiry_form'].errors)

        ok_inq = self.client.post(
            reverse('books:book_detail', args=[book.pk]),
            {
                'requester_name': 'Resident User',
                'requester_email': 'resident@campus.edu',
                'request_type': BorrowInquiry.REQUEST_BORROW,
                'preferred_duration_days': '14',
                'message': 'Would like to borrow this book for my algorithms exam prep.',
            },
        )
        self.assertRedirects(ok_inq, reverse('books:book_detail', args=[book.pk]))
        self.assertEqual(BorrowInquiry.objects.count(), 1)

        # Owner updates status & deletes listing
        self.client.login(username='owner_user', password='Password#123')
        status_resp = self.client.post(
            reverse('books:book_update_status', args=[book.pk]),
            {'availability_status': Book.STATUS_RESERVED},
        )
        self.assertRedirects(status_resp, reverse('books:book_detail', args=[book.pk]))
        book.refresh_from_db()
        self.assertEqual(book.availability_status, Book.STATUS_RESERVED)

        del_resp = self.client.post(reverse('books:book_delete', args=[book.pk]))
        self.assertRedirects(del_resp, reverse('books:book_list'))
        self.assertEqual(Book.objects.count(), 0)

    def test_pagination_and_edge_cases(self):
        for i in range(1, 8):
            Book.objects.create(
                title=f'Algorithms Reference {i}',
                author=f'Author {i}',
                isbn='0134685997',
                edition=i,
                copy_count=1,
                availability_status=Book.STATUS_AVAILABLE,
                condition=Book.CONDITION_GOOD,
                description='Comprehensive textbook for graduate computer science study.',
                owner=self.owner,
            )

        page1 = self.client.get(reverse('books:book_list'))
        self.assertEqual(page1.status_code, 200)
        self.assertEqual(len(page1.context['books']), 5)
        self.assertTrue(page1.context['page_obj'].has_next())

        page2 = self.client.get(reverse('books:book_list') + '?page=2')
        self.assertEqual(page2.status_code, 200)
        self.assertEqual(len(page2.context['books']), 2)
        self.assertTrue(page2.context['page_obj'].has_previous())

        bad_page = self.client.get(reverse('books:book_list') + '?page=invalid')
        self.assertEqual(bad_page.status_code, 200)
        self.assertEqual(bad_page.context['page_obj'].number, 1)
        self.assertIsNotNone(bad_page.context['page_warning'])

        high_page = self.client.get(reverse('books:book_list') + '?page=99')
        self.assertEqual(high_page.status_code, 200)
        self.assertEqual(high_page.context['page_obj'].number, 2)
        self.assertIsNotNone(high_page.context['page_warning'])
