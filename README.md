# Community Library & Book Exchange Hub (`book_exchange`)

## 1. Project Overview
`book_exchange` is a peer-to-peer Academic Book & Study Resource Exchange Hub built with Django for a postgraduate student housing complex. Residents can sign up with profile avatars, publish textbooks and exam guides, update availability (`Available`, `Reserved`, `Borrowed`), submit validated borrowing/swap inquiries, and browse a paginated catalog.

## 2. Problem Statement
Students in campus housing frequently buy duplicate textbooks or struggle to locate reference manuals from peers. A centralized, moderated web catalog with validated ISBN metadata, clear ownership controls, and borrowing inquiry workflows solves peer discovery and lending coordination.

## 3. Objectives
- Enforce client-side and server-side validation for book listings (title, author, ISBN-10/ISBN-13 checksum, edition/copy bounds, valid availability status) and borrowing inquiries.
- Use modular Django template inheritance with dynamic availability badges, user avatar display, clean URL routing, and CSRF protection.
- Implement full ORM CRUD with strict owner/staff permission enforcement on edits, status updates, and deletes.
- Support Signup, Login, POST Logout, and validated avatar upload/replacement (`JPG`, `JPEG`, `PNG`, `WEBP`, max 2 MB).
- Paginate the book catalog at 5 books per page with safe handling of invalid, out-of-range, and empty catalog states.
- Maintain structured Git branches/commits and production-ready hosting settings (`DEBUG=False`, `ALLOWED_HOSTS`, `collectstatic`, persistent DB & media).

## 4. Technology Stack
- **Backend:** Python 3.12, Django 6.1.3
- **Database:** SQLite (local development), PostgreSQL-ready via `dj-database-url` & `psycopg2-binary`
- **Frontend:** HTML5, CSS3, Django Templates
- **Image Validation:** Pillow (`PIL`)
- **Production Serving:** WhiteNoise, Gunicorn, `python-dotenv`
- **Version Control:** Git & GitHub

## 5. Features
- **Book Listing CRUD:** Create, view catalog, view details, edit listing, quick-update availability status, and POST-confirmed delete.
- **Ownership & Security:** Only the listing owner (or staff) can modify, change status, or delete a book (`403 Forbidden` otherwise).
- **ISBN & Boundary Validation:** Full ISBN-10 / ISBN-13 checksum validation, edition bounds (`1–50`), copy count bounds (`1–100`), and inquiry duration bounds (`1–30` days).
- **Borrowing & Swap Inquiries:** Authenticated non-owners can submit validated inquiries on `Available` or `Reserved` books.
- **Profile Avatars:** Upload during signup or replace from the profile page with extension, content, and 2 MB size validation.
- **Pagination:** 5 listings per page with Previous, Next, page numbers, search/filter persistence, and edge-case warnings.

## 6. Project Architecture
- `book_exchange/`: Core settings, URLs, WSGI/ASGI entrypoints.
- `accounts/`: Resident authentication and `UserProfile` avatar management.
- `books/`: `Book` and `BorrowInquiry` models, `validate_isbn`, forms, owner-protected CRUD views, and pagination.

## 7. Complete Folder Structure
```text
book_exchange/
├── manage.py
├── requirements.txt
├── .gitignore
├── .env.example
├── Procfile
├── build.sh
├── README.md
├── book_exchange/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── accounts/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   ├── validators.py
│   ├── views.py
│   └── migrations/
├── books/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   ├── validators.py
│   ├── views.py
│   └── migrations/
├── templates/
│   ├── base.html
│   ├── 403.html
│   ├── includes/
│   │   ├── messages.html
│   │   ├── navbar.html
│   │   └── pagination.html
│   ├── accounts/
│   │   ├── login.html
│   │   ├── profile.html
│   │   └── register.html
│   └── books/
│       ├── book_confirm_delete.html
│       ├── book_detail.html
│       ├── book_form.html
│       └── book_list.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── images/
│       └── default-avatar.svg
└── media/
```

## 8. Installation Instructions
```bash
cd book_exchange
```

## 9. Virtual Environment Setup
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## 10. Dependency Installation
```bash
pip install -r requirements.txt
```

## 11. Database Configuration
- Local development defaults to SQLite (`db.sqlite3`).
- Production reads `DATABASE_URL` via `dj-database-url`.

## 12. Migration Instructions
```bash
python manage.py makemigrations
python manage.py migrate
```

## 13. Superuser Creation
```bash
python manage.py createsuperuser
```

## 14. Running the Development Server
```bash
python manage.py runserver
```
Open `http://127.0.0.1:8000/`.

## 15. URL Endpoints
| Endpoint | Name | Access | Purpose |
| --- | --- | --- | --- |
| `/` | `books:book_list` | Public | Paginated book catalog (5/page) |
| `/books/create/` | `books:book_create` | Login required | Create book listing |
| `/books/<id>/` | `books:book_detail` | Public (POST requires login) | View book & submit inquiry |
| `/books/<id>/edit/` | `books:book_update` | Owner / Staff | Edit book listing |
| `/books/<id>/status/` | `books:book_update_status` | Owner / Staff (POST) | Quick availability update |
| `/books/<id>/delete/` | `books:book_delete` | Owner / Staff | Confirm & delete listing |
| `/accounts/register/` | `accounts:register` | Public | Resident signup + avatar |
| `/accounts/login/` | `accounts:login` | Public | Resident login |
| `/accounts/logout/` | `accounts:logout` | POST | Logout |
| `/accounts/profile/` | `accounts:profile` | Login required | View & replace avatar |

## 16. Authentication Instructions
Register at `/accounts/register/`, log in at `/accounts/login/`, and use the navbar **Logout** button (POST with CSRF token) to sign out.

## 17. Image Upload Configuration
Avatars are stored in `MEDIA_ROOT/avatars/`, served via `MEDIA_URL = '/media/'`, and validated for `.jpg`, `.jpeg`, `.png`, `.webp` extensions, `2 MB` size limit, and valid Pillow image signatures.

## 18. Pagination Explanation
`book_list` uses `Paginator(queryset, 5)`:
- Invalid (`?page=abc`) or `< 1` values fall back to Page 1 with a warning message.
- Out-of-range page numbers fall back to the final page with a warning message.
- Empty catalogs display a clean empty-state panel.

## 19. Git and GitHub Instructions
```bash
git log --graph --oneline --all
git remote add origin https://github.com/<your-username>/book_exchange.git
git branch -M main
git push -u origin main
```

## 20. Deployment Instructions (Render Example)
1. Push `book_exchange` to GitHub.
2. Create a PostgreSQL instance + Render Web Service.
3. Build Command: `./build.sh`
4. Start Command: `gunicorn book_exchange.wsgi:application --log-file -`
5. Mount a Persistent Disk at `/var/data/media` and set `MEDIA_ROOT=/var/data/media`.
6. Set environment variables (`DEBUG=False`, `SECRET_KEY`, `ALLOWED_HOSTS`, `DATABASE_URL`, `CSRF_TRUSTED_ORIGINS`).

## 21. Environment Variable Documentation
Defined in `.env.example`: `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `DATABASE_URL`, `CSRF_TRUSTED_ORIGINS`, `MEDIA_ROOT`.

## 22. Testing Instructions
```bash
python manage.py test
python manage.py collectstatic --no-input
```

## 23. Known Limitations
- Borrowing inquiries record contact intent rather than automating overdue penalty reminders.
- Multi-instance cloud deployments should switch `MEDIA_ROOT` from local persistent disk to object storage (S3/R2).

## 24. Conclusion
`book_exchange` delivers a complete, tested, and rubric-aligned Community Library & Book Exchange Hub ready for local viva demonstration and live PaaS hosting.
