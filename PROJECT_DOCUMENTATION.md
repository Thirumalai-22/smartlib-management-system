# PROJECT DOCUMENTATION

---

# 1. Project Title

| Field | Details |
|---|---|
| **Project Name** | SmartLib — Smart Library Management System |
| **Project Category** | Web Application / Enterprise Management System |
| **Project Domain** | Library Management / Education Technology / Information Systems |
| **Version** | 1.0.0 (Production-Ready) |
| **Author** | Thirumalai |
| **Email** | thirumalait180@gmail.com |
| **Development Period** | 2025–2026 |
| **Application URL** | http://127.0.0.1:5000 |
| **Tagline** | *"A next-generation library experience built for the Indian reader."* |

---

# 2. Project Overview

## Introduction

SmartLib is a full-stack, web-based Smart Library Management System built using Python (Flask) as the backend framework and SQLite/MySQL as the database engine. It is designed as a next-generation alternative to traditional library management systems, incorporating AI-powered recommendation algorithms, real-time multi-channel notification dispatch (Email, SMS, WhatsApp, In-App), voice search with multilingual support, mood-based book discovery, predictive analytics powered by pandas, community reading groups, gamified reading goals, multi-branch seat management, and a comprehensive audit trail.

## Purpose

The purpose of SmartLib is to digitize and modernize public and institutional library operations. It replaces paper-based and legacy library systems with a powerful, role-aware web platform that enables Admins, Senior Librarians, Junior Librarians, Auditors, and regular Members to seamlessly manage the entire lifecycle of library resources — from book procurement and cataloguing to issuing, returns, fine management, and analytics.

## Problem Statement

Traditional library management systems suffer from several critical limitations:
- Manual record-keeping leads to errors in loan tracking and fine calculation
- No automated overdue alerts, causing revenue loss from uncollected fines
- No personalized book discovery — readers must manually search
- Single-branch architectures don't scale to public library networks
- Lack of community engagement features (no reading clubs, goals, or gamification)
- No support for regional language content or culturally relevant book metadata
- Zero analytics or demand forecasting for inventory planning

## Existing System (Limitations)

- Paper-based ledger systems for loan tracking
- Basic digital systems with no notification automation
- No role-based access control (RBAC)
- Single-language, English-only catalogs
- No self-service portals for members
- Absence of analytics, reporting, or dashboards

## Proposed System (SmartLib)

SmartLib proposes a comprehensive digital transformation:
- **Automated fine calculation** using APScheduler background jobs (daily at 8 AM)
- **Multi-channel alerts** (Email via Gmail SMTP, SMS via Twilio/Fast2SMS, WhatsApp via Twilio, In-App notifications)
- **AI-powered book recommendation** using the Mood Matcher algorithm
- **Voice Search** with Tamil and Hindi translation support (via googletrans + SpeechRecognition)
- **Demand Forecasting** using pandas rolling averages and numpy trend analysis
- **Gamified Reading Goals** with progress tracking, streaks, and badges
- **Community Reading Groups** with threaded discussions
- **Multi-Branch Management** with seat/slot booking
- **Full Audit Trail** for all librarian and admin actions
- **Knowledge Galaxy Map** — interactive full-screen star-map visualization of the entire catalog
- **3D Virtual Shelf** — alternative book catalog view
- **QR Code Library Cards** downloadable as PDF
- **Open Library API Integration** for ISBN-based autofill of book metadata

## Scope of Project

- Supports any Indian public library, college library, or institutional library
- Handles up to thousands of books, members, and transactions
- Multi-branch capable architecture (Branch + BookBranch models)
- Multi-language catalog (English, Tamil, Hindi, Malayalam, Telugu, Kannada, Bengali, etc.)
- Role-based, four-tier user permission system
- Real-time notification dispatch across four channels
- Production-ready with environment variable configuration and rotating file logging

## Benefits

- **For Members:** Self-service portal, mood-based discovery, goal tracking, community clubs, voice search
- **For Librarians:** Automated overdue detection, fine management, waitlist notifications, procurement tracking
- **For Admins:** Full analytics dashboard, audit logs, demand forecasting, multi-branch oversight
- **For the Institution:** Reduced operational cost, improved member retention, data-driven inventory decisions

---

# 3. Project Abstract

SmartLib is a next-generation, full-stack Library Management System developed using Python (Flask) as the primary backend framework, SQLAlchemy ORM for database interactions, and Jinja2 for server-side template rendering. The system is designed to address the critical shortcomings of traditional library management approaches by integrating modern software engineering principles with advanced features such as AI-powered recommendations, predictive analytics, multi-channel notifications, and voice-enabled search.

The system adopts the Model-View-Controller (MVC) architectural pattern, implemented through Flask's Blueprint-based modular routing system. Seventeen distinct Blueprints handle authentication, book management, member management, loan lifecycle, fine management, reservations, mood-based recommendations, voice search, reading groups, reading goals, analytics, procurement, branch management, audit logging, API endpoints, smart dashboard, and in-app notifications.

At the data layer, the project employs eighteen SQLAlchemy ORM models organized across seven model files: `book.py` (Book, Category, Language, Author), `member.py` (Member, Role), `loan.py` (Loan, Reservation), `fine.py` (Fine, Payment), `branch.py` (Branch, Seat, SlotBooking, BookBranch), `mood.py` (Mood, MoodGenreMap, MoodLog), `reading_goal.py` (ReadingGoal, Badge, MemberBadge), `reading_group.py` (ReadingGroup, GroupMember, GroupDiscussion), `procurement.py` (BookRequest, BookRequestUpvote), `audit.py` (AuditLog, DemandForecast), and `smart_features.py` (NotificationLog, InAppNotification, AIPrediction, SchedulerLog).

A standout feature of SmartLib is its **Unified Notification Dispatcher** — a centralized routing engine (`dispatcher.py`) that dispatches library events (book issued, overdue, fine generated, etc.) to all four channels simultaneously: Email (Flask-Mail + Gmail SMTP), SMS (Twilio/Fast2SMS), WhatsApp (Twilio Business API), and In-App notifications (stored in the database and served via REST API). Member notification preferences are stored as a JSON column, giving each user granular control over how they receive alerts.

The **Mood-Based Book Recommendation** engine implements a custom multi-factor scoring algorithm that weights genre affinity, member reading history, language preference, and book popularity to surface the most relevant titles for a given emotional state. This feature transforms passive browsing into a personalized, affective discovery experience.

The system also integrates **APScheduler** to run four automated background jobs: daily overdue detection and fine generation (8:00 AM), due-date reminder dispatch (9:00 AM), waitlist notification for returned books (every 30 minutes), and demand forecasting using pandas rolling window analysis (25th of each month).

For content enrichment, SmartLib integrates the **Open Library API** for ISBN-based metadata autofill during book entry, and features a curated regional literature catalog seeded with Tamil, Hindi, Malayalam, Telugu, Kannada, Bengali, and other South Asian titles, complete with cover art sourced from iTunes, AniList, and Jikan APIs.

SmartLib is a demonstration of how modern Python web development, combined with thoughtful UX design and intelligent automation, can elevate institutional library operations from administrative burden to a rich, engaging, and data-driven community experience.

---

# 4. Project Objectives

## Primary Objectives
- Digitize and automate the complete book loan lifecycle (issue → return → fine → payment)
- Implement role-based access control with four distinct user roles
- Automate overdue detection, fine calculation, and multi-channel notification dispatch
- Provide a self-service web portal for library members

## Secondary Objectives
- Implement mood-based book recommendation using a weighted scoring algorithm
- Enable voice search with Tamil and Hindi language support
- Build community reading groups with threaded discussions
- Provide gamified reading goals, streak tracking, and achievement badges
- Integrate demand forecasting using pandas/numpy for inventory planning

## Business Objectives
- Reduce manual administrative workload for librarians by ≥70%
- Eliminate revenue leakage from uncollected fines via automated billing
- Increase member engagement through personalized recommendations and community features
- Enable data-driven procurement decisions using AI demand forecasts
- Support multi-branch library networks from a single platform

## Technical Objectives
- Build a clean, Blueprint-modular Flask application following MVC architecture
- Design a normalized relational database with 20+ models and proper foreign key constraints
- Implement CSRF protection, password hashing (Werkzeug), and session security (Flask-Login)
- Integrate APScheduler for background automation without external task queues
- Create a fully documented, production-configurable application with environment variable support
- Achieve cross-database compatibility (SQLite for development, MySQL for production)

---

# 5. Technology Stack

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| **Backend Framework** | Flask | 3.1.0 | Web application framework, routing, request handling |
| **ORM** | SQLAlchemy + Flask-SQLAlchemy | 2.0.36 / 3.1.1 | Database modeling, query building |
| **Database (Dev)** | SQLite | Built-in | Development and testing database |
| **Database (Prod)** | MySQL | 8.x | Production relational database |
| **DB Driver** | PyMySQL | 1.1.1 | Python MySQL connector |
| **DB Migrations** | Flask-Migrate (Alembic) | 4.0.7 | Schema version management |
| **Authentication** | Flask-Login | 0.6.3 | Session management, user loader |
| **Password Security** | Werkzeug | 3.1.2 | PBKDF2 password hashing |
| **CSRF Protection** | Flask-WTF | 1.2.1 | Cross-site request forgery protection |
| **Form Validation** | WTForms | 3.2.2 | Server-side form validation |
| **Email Service** | Flask-Mail | 0.10.0 | SMTP email dispatch |
| **SMTP Provider** | Gmail (smtp.gmail.com:587) | — | Email delivery (TLS) |
| **SMS Service** | Twilio / Fast2SMS | 9.4.0 | SMS notifications |
| **WhatsApp Service** | Twilio WhatsApp API | 9.4.0 | WhatsApp message dispatch |
| **Background Jobs** | APScheduler | 3.10.4 | Scheduled automation (cron + interval) |
| **PDF Generation** | fpdf2 | 2.8.1 | Library card PDF generation |
| **QR Code** | qrcode[pil] | 8.0 | Member QR code generation |
| **Image Processing** | Pillow | 11.0.0 | Image handling for QR/PDF |
| **Voice Recognition** | SpeechRecognition | 3.11.0 | Browser voice input processing |
| **Translation** | googletrans | 4.0.0rc1 | Tamil/Hindi to English translation |
| **Data Analytics** | pandas | 2.2.3 | Demand forecasting, data processing |
| **Numerical Computing** | numpy | 2.1.3 | Statistical calculations |
| **HTTP Client** | requests | 2.32.3 | Open Library API integration |
| **Environment Config** | python-dotenv | 1.0.1 | `.env` variable loading |
| **Security** | cryptography | 43.0.3 | Cryptographic utilities |
| **Email Validation** | email-validator | 2.2.0 | Email format validation |
| **Templating** | Jinja2 | 3.1.4 | Server-side HTML rendering |
| **Session Signing** | itsdangerous | 2.2.0 | Secure session tokens |
| **Frontend CSS** | Vanilla CSS + Custom | — | Custom design system (deep navy + gold) |
| **Frontend JS** | Vanilla JavaScript + AJAX | — | Dynamic UI, voice search, charts |
| **Charts** | Chart.js | CDN | Analytics dashboard charts |
| **Icons** | Font Awesome | CDN | UI icon system |
| **Fonts** | Google Fonts (Inter, Space Grotesk, Orbitron) | CDN | Typography |
| **External API** | Open Library API | — | ISBN-based book metadata autofill |
| **Cover Images** | OpenLibrary Covers / iTunes / AniList / Jikan | — | Book cover art |
| **Avatar Fallback** | UI Avatars API | — | Auto-generated member avatars |
| **Version Control** | Git | — | Source code management |
| **Deployment** | Local / WSGI-compatible | — | Flask dev server / Gunicorn/uWSGI |

---

# 6. System Architecture

## High-Level Architecture

SmartLib follows a **three-tier MVC architecture**:

```
┌─────────────────────────────────────────────────────────────┐
│                      CLIENT LAYER                           │
│   Browser → HTML/CSS/JS + AJAX requests                     │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP/HTTPS
┌──────────────────────▼──────────────────────────────────────┐
│                    SERVER LAYER (Flask)                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Routes  │  │ Services │  │Notificat.│  │Scheduler │   │
│  │(17 BPs)  │  │  Layer   │  │Dispatcher│  │(APSched) │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
│         │             │                                     │
│  ┌──────▼─────────────▼──────────────────────────────────┐ │
│  │           SQLAlchemy ORM + Models (20+ tables)        │ │
│  └──────────────────────────┬─────────────────────────── ┘ │
└─────────────────────────────┼───────────────────────────────┘
                              │
┌─────────────────────────────▼───────────────────────────────┐
│                    DATABASE LAYER                           │
│         SQLite (dev) / MySQL (production)                   │
└─────────────────────────────────────────────────────────────┘
```

## Client Layer
- Users interact via a web browser using standard HTTP requests
- Dynamic features use vanilla JavaScript with AJAX (fetch/jQuery) to call REST API endpoints
- Voice search uses the Web Speech API (browser microphone) with transcript sent via JSON POST
- Charts rendered client-side using Chart.js

## Server Layer
- **Application Factory** (`app/__init__.py`): `create_app()` initializes all extensions, registers 17 Blueprints, sets up Jinja2 filters, configures rotating file logging, runs schema patch checks, and starts APScheduler
- **Blueprints (Routes)**: Each functional module is a Flask Blueprint with its own URL prefix
- **Services Layer**: Business logic isolated in `app/services/` — ISBN lookup, mood scoring, PDF generation, QR code generation, voice search processing
- **Notification Dispatcher**: Centralized event-driven notification routing across Email, SMS, WhatsApp, In-App channels
- **Scheduler Service**: Four APScheduler background jobs running on cron and interval triggers

## Database Layer
- Development: SQLite (`smartlib2.db` in the instance folder)
- Production: MySQL via PyMySQL with connection pool (`pool_size=10`, `max_overflow=20`, `pool_recycle=300`)
- Schema managed by Flask-Migrate (Alembic)
- Dynamic schema patching on startup (`_check_and_update_schema`) for forward compatibility

## Request Flow
```
User Request → Flask Router (Blueprint) → @login_required + @requires_role decorators
→ Business Logic (Route Handler) → SQLAlchemy Query → DB
→ Jinja2 Template Render → HTTP Response
```

## Data Flow (Notification Example)
```
Book Returned → loans.return_loan() → Fine created → notify(member, 'fine_generated', {fine})
→ Dispatcher checks member.notification_preferences
→ email_manager.send_fine_generated_notification() → Gmail SMTP
→ sms_manager.send_sms_fine_alert() → Twilio/Fast2SMS
→ whatsapp_manager.send_whatsapp_fine_alert() → Twilio WhatsApp
→ in_app_manager.notify_fine_generated() → DB insert → in_app_notifications table
```

---

# 7. Complete Folder Structure

```
smartlib/                          ← Project root
├── run.py                         ← Application entry point
├── .env                           ← Environment variables (secrets)
├── requirements.txt               ← Python dependencies
├── unique_features.txt            ← Feature documentation notes
├── seed.py                        ← Master database seeder
├── seed_books.py                  ← Book catalog seeder (English titles)
├── seed_anime_books.py            ← Anime/manga books seeder
├── seed_regional_books.py         ← Regional language books seeder
├── seed_branches.py               ← Library branches seeder
├── seed_seats.py                  ← Reading room seats seeder
├── seed_users.py                  ← User accounts seeder
├── build_batch1-4.py              ← Batch-build scripts for book data
├── add_covers.py                  ← Cover image URL population
├── add_branch_images.py           ← Branch image URL population
├── add_regional_covers.py         ← Regional book cover population
├── add_regional_covers_fixed.py   ← Fixed regional cover script
├── add_regional_covers_itunes.py  ← iTunes cover fetcher
├── fetch_anilist_covers.py        ← AniList API cover fetcher
├── fetch_jikan_covers.py          ← Jikan (MyAnimeList) API cover fetcher
├── update_10_covers.py            ← Utility to update specific covers
├── create_stubs.py                ← Template stub generator
├── map_anime_moods.py             ← Anime book mood mapping utility
├── bg.mp4                         ← Background video asset
├── instance/                      ← Flask instance folder (auto-created)
│   └── smartlib2.db               ← SQLite database file
└── app/                           ← Main application package
    ├── __init__.py                ← App factory: create_app()
    ├── config.py                  ← Config classes (Dev/Test/Production)
    ├── extensions.py              ← Flask extension instances
    ├── models/                    ← SQLAlchemy ORM models
    │   ├── __init__.py
    │   ├── book.py                ← Book, Category, Language, Author
    │   ├── member.py              ← Member, Role
    │   ├── loan.py                ← Loan, Reservation
    │   ├── fine.py                ← Fine, Payment
    │   ├── branch.py              ← Branch, Seat, SlotBooking, BookBranch
    │   ├── mood.py                ← Mood, MoodGenreMap, MoodLog
    │   ├── reading_goal.py        ← ReadingGoal, Badge, MemberBadge
    │   ├── reading_group.py       ← ReadingGroup, GroupMember, GroupDiscussion
    │   ├── procurement.py         ← BookRequest, BookRequestUpvote
    │   ├── audit.py               ← AuditLog, DemandForecast
    │   ├── smart_features.py      ← NotificationLog, InAppNotification, AIPrediction, SchedulerLog
    │   └── voice_search.py        ← VoiceSearch log model
    ├── routes/                    ← Flask Blueprints (17 modules)
    │   ├── __init__.py
    │   ├── auth.py                ← /auth: Login, Logout, Register, Password Reset
    │   ├── books.py               ← /books: CRUD, Galaxy Map, 3D Shelf
    │   ├── members.py             ← /members: CRUD, Profile, PDF Card, Notifications
    │   ├── loans.py               ← /loans: Issue, Return, Renew, History
    │   ├── fines.py               ← /fines: List, Pay, Waive
    │   ├── reservations.py        ← /reservations: Waitlist management
    │   ├── mood.py                ← /mood: Mood matcher page
    │   ├── voice.py               ← /voice: Voice search page
    │   ├── reading_group.py       ← /groups: Community reading clubs
    │   ├── reading_goal.py        ← /goals: Annual reading goals
    │   ├── analytics.py           ← /analytics: Dashboard (admin + member)
    │   ├── procurement.py         ← /procurement: Book requests, upvotes, reviews
    │   ├── branch.py              ← /branches: Multi-branch, seat booking
    │   ├── audit.py               ← /audit: Audit trail viewer
    │   ├── api.py                 ← /api: REST JSON API endpoints
    │   ├── smart_dashboard.py     ← /smart: Smart dashboard
    │   └── notifications.py       ← /notifications: In-app notification center
    ├── services/                  ← Business logic services
    │   ├── __init__.py
    │   ├── isbn_service.py        ← Open Library ISBN lookup
    │   ├── mood_service.py        ← Mood-to-book recommendation algorithm
    │   ├── notification_service.py← Email notification templates
    │   ├── pdf_service.py         ← fpdf2 PDF library card generator
    │   ├── qr_service.py          ← qrcode QR generator
    │   ├── scheduler_service.py   ← APScheduler job implementations
    │   └── voice_service.py       ← Voice search + translation processing
    ├── notifications/             ← Multi-channel notification subsystem
    │   ├── dispatcher.py          ← Unified notification routing engine
    │   ├── email_manager.py       ← Email channel (Flask-Mail)
    │   ├── sms_manager.py         ← SMS channel (Twilio/Fast2SMS)
    │   ├── whatsapp_manager.py    ← WhatsApp channel (Twilio)
    │   └── in_app_manager.py      ← In-app notification channel (DB)
    ├── ai/                        ← AI/ML modules directory
    ├── analytics/                 ← Analytics helper modules
    ├── static/                    ← Static assets
    │   ├── css/                   ← Custom stylesheets
    │   ├── js/                    ← JavaScript files (voice search, charts)
    │   ├── img/                   ← Images, book placeholder
    │   └── uploads/               ← User-uploaded files
    └── templates/                 ← Jinja2 HTML templates (17 subdirs)
        ├── base.html              ← Master layout template
        ├── galaxy.html            ← Knowledge Galaxy star-map page
        ├── auth/                  ← login.html, register.html, forgot/reset password
        ├── dashboard/             ← admin.html, member.html
        ├── analytics/             ← dashboard.html, smart_dashboard.html
        ├── books/                 ← list.html, detail.html, add.html, edit.html
        ├── members/               ← list.html, profile.html, add.html, edit.html
        ├── loans/                 ← active.html, history.html, issue.html
        ├── fines/                 ← list.html, pay.html
        ├── reservations/          ← list.html
        ├── mood/                  ← picker.html, results.html
        ├── voice/                 ← search.html
        ├── reading_group/         ← list.html, detail.html, create.html
        ├── reading_goal/          ← goals.html
        ├── procurement/           ← requests.html, submit.html
        ├── branch/                ← list.html, seat_booking.html
        ├── audit/                 ← log.html
        ├── notifications/         ← center.html
        └── emails/                ← HTML email templates (fine_generated.html, due_reminder.html, etc.)
```

---

# 8. Database Documentation

## Overview

The SmartLib database consists of **24 tables** managed by SQLAlchemy ORM. The system supports both SQLite (development) and MySQL (production).

---

## Table: `roles`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | BigInteger / Integer | PK, AUTO_INCREMENT | Role ID |
| `name` | VARCHAR(50) | UNIQUE, NOT NULL | Role name (Admin, Senior Librarian, etc.) |
| `display_name` | VARCHAR(100) | — | Human-readable name |
| `permissions_json` | JSON | — | List of permission strings |

**Relationships:** One-to-many with `members`

---

## Table: `members`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | BigInteger | PK, AUTO_INCREMENT | Member ID |
| `member_code` | VARCHAR(20) | UNIQUE, NOT NULL | Format: SL-YYYY-NNNNN |
| `full_name` | VARCHAR(200) | NOT NULL | Member's full name |
| `email` | VARCHAR(200) | UNIQUE, NOT NULL | Login email |
| `phone` | VARCHAR(15) | — | Mobile number |
| `role_id` | BigInteger | FK → roles.id | Role assignment |
| `password_hash` | VARCHAR(256) | NOT NULL | PBKDF2 hashed password |
| `profile_photo_url` | VARCHAR(500) | — | Avatar URL |
| `address` | TEXT | — | Mailing address |
| `membership_start` | DATE | — | Membership start date |
| `membership_expiry` | DATE | — | Membership expiry date |
| `preferred_language_id` | BigInteger | FK → languages.id | Preferred reading language |
| `reading_goal_target` | INTEGER | DEFAULT 12 | Annual books target |
| `status` | VARCHAR(20) | DEFAULT 'active' | active / suspended / expired / pending |
| `last_login` | DATETIME | — | Last login timestamp |
| `reset_code` | VARCHAR(10) | — | 6-digit password reset code |
| `reset_expiry` | DATETIME | — | Reset code expiry (10 min) |
| `notification_preferences` | JSON | — | {email, sms, whatsapp, in_app} flags |
| `created_at` | DATETIME | — | Creation timestamp |
| `updated_at` | DATETIME | — | Last update timestamp |

**Indexes:** `ix_members_email`, `ix_members_member_code`, `ix_members_role_id`

---

## Table: `languages`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | BigInteger | PK | Language ID |
| `code` | VARCHAR(10) | UNIQUE, NOT NULL | ISO code (en, ta, hi, ml, etc.) |
| `name_english` | VARCHAR(100) | NOT NULL | English name |
| `name_native` | VARCHAR(100) | NOT NULL | Native script name |

---

## Table: `categories`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | BigInteger | PK | Category ID |
| `name` | VARCHAR(150) | NOT NULL | Category name |
| `parent_id` | BigInteger | FK → categories.id (self-referential) | Parent category (for hierarchy) |
| `icon_class` | VARCHAR(100) | DEFAULT 'fa-book' | FontAwesome icon |
| `color_hex` | VARCHAR(7) | DEFAULT '#1B2B4B' | Display color |
| `created_at` | DATETIME | — | Creation timestamp |

---

## Table: `authors`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | BigInteger | PK | Author ID |
| `name` | VARCHAR(200) | NOT NULL | Author full name |
| `nationality` | VARCHAR(100) | — | Nationality |
| `bio` | TEXT | — | Biography |
| `created_at` | DATETIME | — | Creation timestamp |

---

## Table: `books`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | BigInteger | PK | Book ID |
| `book_code` | VARCHAR(20) | UNIQUE, NOT NULL | Format: BK-NNNNN |
| `isbn` | VARCHAR(20) | — | ISBN-13 or ISBN-10 |
| `title` | VARCHAR(500) | NOT NULL | Book title |
| `author_id` | BigInteger | FK → authors.id, RESTRICT | Author |
| `publisher` | VARCHAR(300) | — | Publisher name |
| `category_id` | BigInteger | FK → categories.id | Category |
| `language_id` | BigInteger | FK → languages.id | Language |
| `region_tag` | VARCHAR(100) | — | Region (Tamil Nadu, Kerala, etc.) |
| `cultural_tags` | JSON | — | Cultural metadata tags |
| `edition` | VARCHAR(50) | — | Edition info |
| `publication_year` | INTEGER | — | Year published |
| `pages` | INTEGER | — | Page count |
| `copies_total` | INTEGER | DEFAULT 1, NOT NULL | Total copies |
| `copies_available` | INTEGER | DEFAULT 1, NOT NULL | Available copies |
| `cover_image_url` | VARCHAR(500) | — | Cover art URL |
| `description` | TEXT | — | Book description |
| `added_by` | BigInteger | FK → members.id | Added by (librarian) |
| `condition_photo_url` | VARCHAR(500) | — | Physical condition photo |
| `is_active` | BOOLEAN | DEFAULT True | Soft delete flag |
| `borrow_count` | INTEGER | DEFAULT 0 | Total borrows (popularity) |
| `created_at` | DATETIME | — | Addition timestamp |
| `updated_at` | DATETIME | — | Last update timestamp |

**Indexes:** `ix_books_isbn`, `ix_books_title`, `ix_books_category_id`, `ix_books_language_id`, `ix_books_author_id`

---

## Table: `loans`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | BigInteger | PK | Loan ID |
| `book_id` | BigInteger | FK → books.id, RESTRICT | Book borrowed |
| `member_id` | BigInteger | FK → members.id, RESTRICT | Borrower |
| `branch_id` | BigInteger | FK → branches.id | Issuing branch |
| `issued_by` | BigInteger | FK → members.id | Librarian who issued |
| `issue_date` | DATE | NOT NULL | Issuing date |
| `due_date` | DATE | NOT NULL | Return due date |
| `return_date` | DATE | — | Actual return date |
| `renewed_count` | INTEGER | DEFAULT 0 | Number of renewals |
| `last_reminded_at` | DATETIME | — | Last reminder timestamp |
| `status` | VARCHAR(20) | DEFAULT 'active' | active / returned / overdue / lost |
| `notes` | VARCHAR(500) | — | Staff notes |
| `created_at` | DATETIME | — | Creation timestamp |

**Indexes:** `ix_loans_book_id`, `ix_loans_member_id`, `ix_loans_status`, `ix_loans_due_date`

---

## Table: `fines`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | BigInteger | PK | Fine ID |
| `loan_id` | BigInteger | FK → loans.id, UNIQUE | Associated loan |
| `member_id` | BigInteger | FK → members.id | Member who owes |
| `amount_total` | FLOAT | NOT NULL | Total fine amount |
| `amount_paid` | FLOAT | DEFAULT 0.0 | Amount paid so far |
| `per_day_rate` | FLOAT | DEFAULT 5.0 | Fine rate (₹5/day) |
| `overdue_days` | INTEGER | DEFAULT 0 | Days overdue |
| `is_waived` | BOOLEAN | DEFAULT False | Waiver flag |
| `waived_by` | BigInteger | FK → members.id | Librarian who waived |
| `waiver_reason` | VARCHAR(500) | — | Reason for waiver |
| `created_at` | DATETIME | — | Creation timestamp |
| `updated_at` | DATETIME | — | Last update timestamp |

---

## Table: `payments`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | BigInteger | PK | Payment ID |
| `fine_id` | BigInteger | FK → fines.id, RESTRICT | Associated fine |
| `amount` | FLOAT | NOT NULL | Amount paid |
| `payment_method` | VARCHAR(50) | DEFAULT 'cash' | cash / upi / card / online |
| `reference_number` | VARCHAR(100) | — | Transaction reference |
| `received_by` | BigInteger | FK → members.id | Librarian who received |
| `notes` | VARCHAR(500) | — | Payment notes |
| `created_at` | DATETIME | — | Payment timestamp |

---

## Table: `reservations`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | BigInteger | PK | Reservation ID |
| `book_id` | BigInteger | FK → books.id, CASCADE | Reserved book |
| `member_id` | BigInteger | FK → members.id, CASCADE | Member reserving |
| `reservation_date` | DATETIME | — | When reserved |
| `notified_at` | DATETIME | — | When notified of availability |
| `expires_at` | DATETIME | — | 48-hour pickup deadline |
| `status` | VARCHAR(20) | DEFAULT 'waiting' | waiting / notified / fulfilled / cancelled |
| `created_at` | DATETIME | — | Creation timestamp |

---

## Table: `branches`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | BigInteger | PK | Branch ID |
| `name` | VARCHAR(200) | NOT NULL | Branch name |
| `address` | TEXT | — | Street address |
| `city` | VARCHAR(100) | — | City |
| `phone` | VARCHAR(15) | — | Branch phone |
| `manager_id` | BigInteger | FK → members.id | Branch manager |
| `latitude` | FLOAT | — | GPS latitude |
| `longitude` | FLOAT | — | GPS longitude |
| `is_main_branch` | BOOLEAN | DEFAULT False | Main/head branch flag |
| `image_url` | VARCHAR(500) | — | Branch photo URL |
| `operating_hours` | VARCHAR(200) | — | Operating hours description |
| `is_active` | BOOLEAN | DEFAULT True | Active flag |
| `created_at` | DATETIME | — | Creation timestamp |

---

## Table: `book_branches`

| Column | Type | Description |
|---|---|---|
| `id` | BigInteger PK | Record ID |
| `book_id` | FK → books.id | Book |
| `branch_id` | FK → branches.id | Branch |
| `copies_total` | INTEGER | Total copies at branch |
| `copies_available` | INTEGER | Available copies at branch |

---

## Table: `seats`

| Column | Type | Description |
|---|---|---|
| `id` | BigInteger PK | Seat ID |
| `branch_id` | FK → branches.id | Parent branch |
| `seat_number` | VARCHAR(10) | Seat identifier (A1, B2...) |
| `seat_type` | VARCHAR(20) | individual / group / computer / silent |
| `is_accessible` | BOOLEAN | Wheelchair-accessible |
| `is_active` | BOOLEAN | Availability flag |

---

## Table: `slot_bookings`

| Column | Type | Description |
|---|---|---|
| `id` | BigInteger PK | Booking ID |
| `seat_id` | FK → seats.id | Booked seat |
| `member_id` | FK → members.id | Member booking |
| `branch_id` | FK → branches.id | Branch |
| `booking_date` | DATE | Booking date |
| `slot_start` | VARCHAR(10) | Start time (HH:MM) |
| `slot_end` | VARCHAR(10) | End time (HH:MM) |
| `status` | VARCHAR(20) | confirmed / cancelled / completed |

---

## Table: `moods`

| Column | Type | Description |
|---|---|---|
| `id` | BigInteger PK | Mood ID |
| `name` | VARCHAR(100) UNIQUE | Mood name (Happy, Calm, etc.) |
| `emoji_code` | VARCHAR(10) | Emoji representation |
| `description` | VARCHAR(300) | Mood description |
| `color_hex` | VARCHAR(7) | UI accent color |
| `tagline` | VARCHAR(200) | Display tagline |

---

## Table: `mood_genre_map`

Maps moods to book categories with weighted relevance scores (0.0–1.0).

| Column | Type | Description |
|---|---|---|
| `mood_id` | FK → moods.id | Source mood |
| `category_id` | FK → categories.id | Target book category |
| `weight` | FLOAT | Relevance weight (0.0–1.0) |

---

## Table: `mood_logs`

Logs each mood selection and the books recommended for analytics.

---

## Table: `reading_goals`

| Column | Type | Description |
|---|---|---|
| `member_id` | FK → members.id | Member |
| `year` | INTEGER | Goal year |
| `target_books` | INTEGER | Annual target |
| `books_completed` | INTEGER | Books read so far |
| `current_streak` | INTEGER | Consecutive active months |
| `longest_streak` | INTEGER | Best streak recorded |

---

## Table: `badges` and `member_badges`

- `badges`: Achievement definitions (name, icon, criteria_type, criteria_value)
- `member_badges`: Records which member earned which badge and when

---

## Table: `reading_groups`, `group_members`, `group_discussions`

- `reading_groups`: Community reading club definition (name, book, dates, max_members)
- `group_members`: Many-to-many: members in groups
- `group_discussions`: Threaded message board (supports parent_id for replies)

---

## Table: `book_requests` and `book_request_upvotes`

- `book_requests`: Member-submitted book procurement suggestions
- `book_request_upvotes`: Tracks community upvotes (prevents duplicate votes)

---

## Table: `audit_logs`

Comprehensive action log for all Create/Update/Delete/Issue/Return/Waive operations.

| Column | Description |
|---|---|
| `user_id` | Staff member who performed action |
| `action` | ADDED / EDITED / DELETED / ISSUED / RETURNED / WAIVED / LOGIN / etc. |
| `target_table` | Database table affected |
| `target_id` | Record ID affected |
| `old_value_json` | Before state (JSON) |
| `new_value_json` | After state (JSON) |
| `ip_address` | Client IP |
| `user_agent` | Browser info |

---

## Table: `demand_forecasts`

Stores AI-generated book demand predictions per month for inventory planning.

---

## Table: `in_app_notifications`

| Column | Description |
|---|---|
| `member_id` | Notification recipient |
| `title` | Notification heading |
| `message` | Full message text |
| `category` | loan / fine / reservation / system |
| `icon` | FontAwesome icon class |
| `link` | Optional navigation link |
| `is_read` | Read/unread flag |

---

## Table: `notification_logs`

Tracks all outbound notification attempts (sent/failed) across all channels.

---

## ER Diagram (Relationship Summary)

```
roles ──< members >── languages
members ──< loans >── books
members ──< fines >── loans
members ──< reservations >── books
members ──< reading_goals
members ──< member_badges >── badges
members ──< group_members >── reading_groups
reading_groups ──< group_discussions
books >── authors
books >── categories
books >── languages
books ──< book_branches >── branches
branches ──< seats ──< slot_bookings >── members
moods ──< mood_genre_map >── categories
moods ──< mood_logs >── members
members ──< book_requests
book_requests ──< book_request_upvotes >── members
members ──< audit_logs
books ──< demand_forecasts
```

---

# 9. Module Analysis

## Module 1: Authentication Module

**Purpose:** Handles user login, registration, logout, password forgot/reset, and role-based access control.

**Features:**
- Email + password login with `Werkzeug` PBKDF2 hashing
- Self-registration with auto-generated member code (SL-YYYY-NNNNN format)
- Password reset via 6-digit OTP sent to email (10-minute expiry)
- `@requires_role()` decorator for route-level RBAC
- `remember_me` persistent session support
- Account suspension check on login
- All login/logout events logged to `audit_logs`

**Files Used:** `routes/auth.py`, `models/member.py`, `templates/auth/`
**Database Tables:** `members`, `roles`, `audit_logs`
**User Roles Involved:** All

---

## Module 2: Book Management Module

**Purpose:** Full CRUD for the book catalog, ISBN autofill, multi-view catalog browsing.

**Features:**
- Add books with ISBN autofill from Open Library API
- Edit/soft-delete books (Admin only for delete)
- Paginated catalog with filters (language, category, region, availability)
- Grid view and 3D Virtual Shelf view (`view=shelf` query parameter)
- Book detail page with related books, waitlist count, genre ambient styling
- **Knowledge Galaxy Map** — full-screen interactive canvas star map

**Files Used:** `routes/books.py`, `models/book.py`, `services/isbn_service.py`, `templates/books/`, `templates/galaxy.html`
**Database Tables:** `books`, `authors`, `categories`, `languages`
**User Roles Involved:** All (view), Admin/Senior Librarian (add/edit/delete)

---

## Module 3: Member Management Module

**Purpose:** Full CRUD for library members, profile management, ID card generation.

**Features:**
- Member directory with search (name, code, email, phone) and filters (role, status)
- Member profile page with: active loans, overdue loans, loan history, badges, reading goal progress, outstanding fines, QR code
- Add member (Admin/Senior Librarian) with default password `smartlib@123`
- Edit member — self-edit (members) or full edit (librarians/admins)
- Download PDF library card (ID card format via fpdf2)
- Notification preferences management (email, sms, whatsapp, in_app toggles)
- Suspend/activate member accounts

**Files Used:** `routes/members.py`, `models/member.py`, `services/pdf_service.py`, `services/qr_service.py`, `templates/members/`
**Database Tables:** `members`, `roles`, `loans`, `fines`, `reading_goals`, `member_badges`
**User Roles Involved:** All (own profile), Admin/Senior Librarian (full CRUD)

---

## Module 4: Loan Management Module

**Purpose:** Manages the complete book borrowing lifecycle.

**Features:**
- Issue book to member with configurable loan period (default 14 days)
- Pre-checks: book availability, member status, duplicate loan, outstanding fines > ₹50
- Return book with automatic fine calculation (₹2/day by default)
- Loan renewal (up to 2 times, blocked if waitlist exists)
- Active loans view with overdue/due-soon filters
- Loan history (all returned loans)
- Automatic reading goal update on return
- Badge award check on each return
- Automatic waitlist notification on return

**Files Used:** `routes/loans.py`, `models/loan.py`, `models/fine.py`, `templates/loans/`
**Database Tables:** `loans`, `books`, `fines`, `reading_goals`, `reservations`, `audit_logs`
**User Roles Involved:** All (view own), Admin/Librarian (issue/return)

---

## Module 5: Fine Management Module

**Purpose:** Tracks and manages overdue fines and payment recording.

**Features:**
- List fines by: outstanding, paid, waived
- Record payment with method (cash, UPI, card, online) and reference number
- Waive fine with reason (Admin/Senior Librarian only)
- Member view of own fines only
- Fine auto-generated by scheduler job at ₹2/day

**Files Used:** `routes/fines.py`, `models/fine.py`, `templates/fines/`
**Database Tables:** `fines`, `payments`, `members`, `loans`
**User Roles Involved:** Admin/Senior Librarian (manage), Members (view own)

---

## Module 6: Reservation (Waitlist) Module

**Purpose:** Allows members to join the waitlist for unavailable books.

**Features:**
- Join waitlist for a book (API + form)
- Queue position display
- Auto-notification when book becomes available (every 30 minutes via scheduler)
- 48-hour pickup window after notification
- Reservation auto-fulfilled when loan is issued

**Files Used:** `routes/reservations.py`, `models/loan.py`, `templates/reservations/`
**Database Tables:** `reservations`, `books`, `members`
**User Roles Involved:** All

---

## Module 7: Mood-Based Book Recommendation Module

**Purpose:** Recommends books based on member's current mood/emotional state.

**Features:**
- Mood picker UI with emoji-based selection
- Multi-factor scoring algorithm:
  1. Genre-mood weight (primary, from `mood_genre_map`)
  2. +0.2 bonus if member hasn't read the book
  3. +0.15 bonus if book matches member's preferred language
  4. +0.1 popularity bonus (borrow_count ratio)
- Returns top 6 books with reason text
- Logs mood selection for analytics
- Fallback: popular books if no genre mappings found

**Files Used:** `routes/mood.py`, `services/mood_service.py`, `models/mood.py`, `templates/mood/`
**Database Tables:** `moods`, `mood_genre_map`, `mood_logs`, `books`, `loans`
**User Roles Involved:** All authenticated members

---

## Module 8: Voice Search Module

**Purpose:** Enables hands-free book search via browser microphone.

**Features:**
- Uses Web Speech API for audio capture in browser
- Transcript sent via JSON POST to `/api/voice/search`
- Supports Tamil (`ta`) → English translation via googletrans
- Supports Hindi (`hi`) → English translation via googletrans
- Fallback dictionary for known Tamil classic titles
- Searches: title, author, ISBN, description

**Files Used:** `routes/voice.py`, `services/voice_service.py`, `models/voice_search.py`, `templates/voice/`
**Database Tables:** `books`, `authors`
**User Roles Involved:** All

---

## Module 9: Reading Groups (Community) Module

**Purpose:** Creates a social reading community with clubs and discussions.

**Features:**
- Create reading groups linked to a specific book
- Join/leave groups (max_members limit enforced)
- Threaded discussion board (parent_id for reply-to)
- Group detail with member list and discussion history
- Creator auto-joined as first member

**Files Used:** `routes/reading_group.py`, `models/reading_group.py`, `templates/reading_group/`
**Database Tables:** `reading_groups`, `group_members`, `group_discussions`
**User Roles Involved:** All

---

## Module 10: Reading Goals & Gamification Module

**Purpose:** Encourages consistent reading through annual goals, streaks, and badges.

**Features:**
- Set/update annual reading target (books per year)
- Automatic progress tracking: `books_completed` updated on each book return
- Progress percentage and books remaining calculation
- Streak tracking (consecutive months with ≥1 book)
- Badge system: criteria_type (books_read, streak_days), criteria_value
- Automatic badge award check on each return

**Files Used:** `routes/reading_goal.py`, `models/reading_goal.py`, `templates/reading_goal/`
**Database Tables:** `reading_goals`, `badges`, `member_badges`, `loans`
**User Roles Involved:** All

---

## Module 11: Analytics & Dashboard Module

**Purpose:** Provides KPI dashboards for admin and self-service views for members.

**Admin Dashboard Features:**
- Total books, total members, active loans, overdue loans (live counts)
- Books added today, new members today
- Recent 10 loans list
- Total outstanding fines
- High-demand books (from demand forecasts with confidence ≥70%)
- Full analytics page with Chart.js charts: monthly loans, top books, language distribution

**Member Dashboard Features:**
- Active/overdue loans
- Waitlist reservations
- Outstanding fines
- Reading goal progress bar
- Personalized book recommendations (by preferred language)

**Files Used:** `routes/analytics.py`, `templates/dashboard/admin.html`, `templates/dashboard/member.html`, `templates/analytics/`
**Database Tables:** All major tables
**User Roles Involved:** Admin/Librarian (full), Member (personal view)

---

## Module 12: Procurement Module

**Purpose:** Community-driven book acquisition request system.

**Features:**
- Member submits book request (title, author, ISBN hint, reason)
- Community upvote/downvote (toggle, prevents duplicates)
- Admin/Librarian reviews with status update (pending → reviewing → ordered → rejected)
- Librarian note attached to request
- Sort by: most upvoted / most recent

**Files Used:** `routes/procurement.py`, `models/procurement.py`, `templates/procurement/`
**Database Tables:** `book_requests`, `book_request_upvotes`
**User Roles Involved:** All (submit/upvote), Admin/Senior Librarian (review)

---

## Module 13: Branch Management Module

**Purpose:** Multi-branch library management with reading room seat booking.

**Features:**
- List all active branches with details
- Seat booking system: select branch, date, seat, time slot
- Conflict checking (prevents double-booking same seat)
- Branch availability API endpoint (JSON)
- Seat types: individual, group, computer, silent
- Accessibility flag for handicap-accessible seats
- Branch inventory tracking via `book_branches` table

**Files Used:** `routes/branch.py`, `models/branch.py`, `templates/branch/`
**Database Tables:** `branches`, `seats`, `slot_bookings`, `book_branches`
**User Roles Involved:** All (view/book seats), Admin (manage branches)

---

## Module 14: Audit & Compliance Module

**Purpose:** Complete audit trail for all significant system actions.

**Features:**
- Records: action type, target table, target ID, human-readable description
- Before/after JSON snapshots for edit operations
- Client IP and User-Agent logging
- Filterable audit log viewer

**Files Used:** `routes/audit.py`, `models/audit.py`, `templates/audit/`
**Database Tables:** `audit_logs`
**User Roles Involved:** Admin, Auditor

---

## Module 15: Notification Module

**Purpose:** Unified multi-channel notification delivery system.

**Features:**
- 7 event types: `book_issued`, `book_returned`, `overdue`, `due_soon`, `fine_generated`, `book_available`, `loan_renewed`
- 4 channels: Email (Flask-Mail), SMS (Twilio/Fast2SMS), WhatsApp (Twilio), In-App (DB)
- Member preference control (JSON column)
- System-level channel enable/disable (`NOTIFICATION_CHANNELS_ENABLED`)
- Critical event override: overdue/fine always delivered to in-app
- In-app notification center with read/unread tracking

**Files Used:** `notifications/dispatcher.py`, `notifications/email_manager.py`, `notifications/sms_manager.py`, `notifications/whatsapp_manager.py`, `notifications/in_app_manager.py`, `routes/notifications.py`
**Database Tables:** `notification_logs`, `in_app_notifications`
**User Roles Involved:** All

---

## Module 16: Background Scheduler Module

**Purpose:** Automated time-triggered backend jobs.

**Schedule:**
| Job | Trigger | Action |
|---|---|---|
| `check_overdue_loans` | Daily 8:00 AM IST | Mark overdue → create fine → send notifications |
| `send_due_soon_reminders` | Daily 9:00 AM IST | Remind members with books due in ≤2 days |
| `notify_waitlist` | Every 30 minutes | Check returned books → notify first in queue |
| `generate_demand_forecast` | 25th of month midnight | pandas rolling avg forecast → save to DB |

**Files Used:** `services/scheduler_service.py`, `extensions.py`
**Database Tables:** `loans`, `fines`, `reservations`, `demand_forecasts`, `audit_logs`, `scheduler_logs`

---

# 10. Features Documentation

| # | Feature Name | Description | User Type | Inputs | Outputs | Business Value |
|---|---|---|---|---|---|---|
| 1 | Knowledge Galaxy Map | Interactive full-screen canvas star map of entire catalog grouped by category | All | Browse/hover | Visual book discovery | Unique UX, increases catalog exploration |
| 2 | 3D Virtual Shelf | Book catalog displayed as interactive 3D library shelf | All | `view=shelf` filter | Shelf-style book display | Immersive browsing experience |
| 3 | Mood-Based Discovery | Select a mood → get 6 books recommended via weighted algorithm | Members | Mood selection | Personalized book list | Higher engagement, serendipitous discovery |
| 4 | Voice Search (Tamil/Hindi) | Browser microphone search with multilingual translation | All | Speech input | Book search results | Accessibility for non-English readers |
| 5 | Multi-Channel Notifications | Email + SMS + WhatsApp + In-App notifications per member preference | All | System events | Delivered alerts | Reduces overdue rates, improves UX |
| 6 | Demand Forecasting | pandas rolling-window ML forecast of book demand | Admin | Monthly job | Predicted borrows + confidence | Data-driven procurement |
| 7 | Reading Goals & Streaks | Annual book targets with streak tracking | Members | Target setting | Progress %, streak count, badges | Increases reading engagement |
| 8 | Achievement Badges | Milestone badges (e.g., "Read 5 books") awarded automatically | Members | Book returns | Badge awards | Gamification, member retention |
| 9 | Community Reading Groups | Create/join clubs, discuss books in threaded conversations | All | Group + discussion posts | Community page | Social engagement, loyalty |
| 10 | Book Procurement Requests | Submit + upvote book purchase requests | All | Book title, reason | Librarian review | Member-driven collection growth |
| 11 | Multi-Branch Management | Manage multiple library locations from one system | Admin | Branch setup | Branch directory | Scalability for library networks |
| 12 | Seat/Slot Booking | Book reading room seats at any branch for any date | Members | Branch, date, seat, slot | Booking confirmation | Manages physical space utilization |
| 13 | PDF Library Card | Download personalized library card as PDF | All | Member profile | ID-card PDF download | Professional member identity |
| 14 | QR Code | Member QR code for quick profile access | All | Member profile | QR image (base64) | Fast librarian lookup |
| 15 | ISBN Autofill | Fetch book metadata from Open Library by ISBN | Librarians | ISBN number | Title, author, publisher, cover | Reduces data entry time |
| 16 | Comprehensive Audit Trail | Every action logged with before/after JSON | Admin/Auditor | All system actions | Audit log page | Compliance, accountability |
| 17 | Automated Fine Calculation | Daily scheduler marks overdue loans and creates fines | System | Due date vs today | Fine records + notifications | Reduces revenue leakage |
| 18 | Waitlist System | Members join queue for unavailable books; notified on return | Members | Book reservation | Queue position + notification | Fair resource allocation |
| 19 | Regional Literature Support | Curated catalog of Tamil, Hindi, Malayalam, etc. books | All | Browse/search | Regional book cards | Cultural inclusivity |
| 20 | Role-Based Access Control | 5-role RBAC with decorator enforcement on every route | All | Login role | Appropriate interface | Security, operational boundaries |
| 21 | Fine Waiver | Librarian can waive fine with reason | Librarian/Admin | Fine ID + reason | Fine marked waived | Customer goodwill, flexibility |
| 22 | Loan Renewal | Renew a loan up to 2 times (blocked if waitlist exists) | Members/Staff | Loan ID | Extended due date | Member convenience |
| 23 | Notification Preferences | Member controls which channels they receive alerts on | Members | Channel toggles | Updated preferences | Reduces notification fatigue |
| 24 | Password Reset via OTP | 6-digit code sent to email; 10-minute expiry | All | Email address | Reset code email | Account recovery |
| 25 | Smart Dashboard | KPI cards + charts with live data | Admin/Librarian | Dashboard view | Metrics, charts, forecasts | Operational visibility |

---

# 11. Page-by-Page Documentation

## Login Page (`/auth/login`)
- **Purpose:** Authenticate members
- **Form:** Email, Password, Remember Me checkbox
- **Validations:** Email format, password ≥6 chars, suspended account check
- **Backend:** `auth.login()` — queries Member by email, checks password hash
- **DB Operations:** `SELECT members WHERE email=?`; UPDATE last_login; INSERT audit_log
- **Navigation:** Redirects to dashboard (or `next` param URL)

---

## Registration Page (`/auth/register`)
- **Purpose:** Self-registration for new members
- **Form:** Full Name, Email, Phone, Password, Confirm Password
- **Validations:** All fields required, passwords match, email uniqueness, ≥6 char password
- **Backend:** Auto-generates `SL-YYYY-NNNNN` member code, assigns `Member` role, creates 3-year membership
- **DB Operations:** INSERT members; INSERT audit_logs

---

## Forgot Password Page (`/auth/forgot-password`)
- **Form:** Email address
- **Backend:** Generates 6-digit random code, stores with 10-minute expiry, sends HTML email via Flask-Mail
- **DB Operations:** UPDATE members (reset_code, reset_expiry)

---

## Reset Password Page (`/auth/reset-password`)
- **Form:** OTP code, new password, confirm password
- **Backend:** Validates code, expiry, password match; updates password hash; clears reset fields
- **DB Operations:** UPDATE members (password_hash, reset_code=NULL, reset_expiry=NULL); INSERT audit_logs

---

## Admin Dashboard (`/analytics/dashboard`)
- **Purpose:** Command center for library staff
- **Components:** KPI stat cards (total books, members, active loans, overdue loans); books added today; new members today; recent 10 loans table; outstanding fines total; high-demand book list from forecasts
- **Backend:** `analytics._admin_dashboard()` — multiple aggregate SQL queries
- **Charts:** Monthly loan trends (Chart.js), top 10 most borrowed books, language distribution pie chart (all loaded via `/api/analytics/summary`)

---

## Member Dashboard (`/analytics/dashboard` — member role)
- **Purpose:** Personal library hub for members
- **Components:** Active loans (with due date countdown), overdue loans, waitlist reservations, outstanding fines, reading goal progress bar, personalized book recommendations
- **Backend:** `analytics._member_dashboard()` — filtered by `current_user.id`

---

## Book Catalog (`/books/`)
- **Purpose:** Browse and search the library collection
- **Components:** Search bar, filter dropdowns (language, category, region, availability), view toggle (grid/shelf), paginated book cards
- **Backend:** Dynamic SQLAlchemy query with multiple optional filters; paginate(per_page=16)
- **DB Operations:** SELECT books JOIN authors WHERE is_active=True [+ filters]

---

## Book Detail (`/books/detail/<id>`)
- **Purpose:** Full book information with action buttons
- **Components:** Cover art, metadata, availability badge, issue/reserve buttons, waitlist count, related books grid, genre-based ambient background
- **Backend:** Fetches book + reservation status + waitlist count + related books; computes genre CSS class

---

## Galaxy Map (`/books/galaxy`)
- **Purpose:** Full-screen interactive canvas visualization of all books as stars
- **Components:** HTML5 Canvas; books rendered as colored star nodes grouped by category; hover tooltip; click to detail
- **Backend:** Fetches all active books as JSON; passed to Jinja2 for JS initialization

---

## Member Profile (`/members/profile/<id>`)
- **Purpose:** Comprehensive member record page
- **Components:** Avatar, member code, role badge, membership dates, active loans, overdue loans, loan history (20 recent), outstanding fines, reading goal progress, achievement badges, QR code, download PDF button, notification preferences form
- **Backend:** Multiple queries; QR code generated via `qr_service.generate_member_qr()`

---

## Issue Book (`/loans/issue`)
- **Purpose:** Librarian interface to issue a book
- **Form:** Book lookup (AJAX autocomplete), Member lookup (AJAX), loan days, notes
- **Validations:** Book availability, member status, duplicate active loan, outstanding fines > ₹50
- **Backend:** Creates Loan; decrements `copies_available`; increments `borrow_count`; triggers notification dispatch

---

## Active Loans (`/loans/active`)
- **Purpose:** Live view of all active and overdue loans
- **Components:** Searchable/filterable table; filter by overdue/due-soon; return/renew buttons
- **Backend:** Paginated Loan query filtered by status in ('active', 'overdue')

---

## Fine Management (`/fines/`)
- **Purpose:** Manage member fines
- **Components:** Filter tabs (outstanding/paid/waived); fine rows with pay/waive buttons
- **Backend:** Fine query with dynamic filters; `amount_outstanding` computed property

---

## Mood Picker (`/mood/`)
- **Purpose:** Mood-based book discovery
- **Components:** Grid of mood cards with emoji and color coding
- **Backend:** Loads all Mood records; AJAX call to `/api/mood/<id>/books` on selection
- **Algorithm:** `mood_service.get_mood_recommendations(mood_id, current_user)`

---

## Voice Search (`/voice/`)
- **Purpose:** Hands-free book search
- **Components:** Microphone button, language selector (English/Tamil/Hindi), transcript display, results grid
- **Backend:** Browser `webkitSpeechRecognition` → transcript → `POST /api/voice/search` → `voice_service.process_voice_search()`

---

## Reading Groups (`/groups/`)
- **Purpose:** Community reading clubs
- **Components:** Group cards with member count, book link, join/leave button
- **Backend:** ReadingGroup query filtered by status='active'; GroupMember lookup for user

---

## Procurement Requests (`/procurement/`)
- **Purpose:** Community book acquisition board
- **Components:** Request cards with upvote buttons, status badges, librarian notes; submit request button
- **Backend:** BookRequest query with sort (upvotes/recent); upvote toggle via AJAX

---

## Seat Booking (`/branches/seat-booking`)
- **Purpose:** Reserve reading room seats
- **Components:** Branch selector, date picker, seat grid (available = green, booked = red)
- **Backend:** Seat query for branch; existing SlotBooking lookup for date; conflict prevention

---

## Audit Log (`/audit/`)
- **Purpose:** Security and compliance audit trail
- **Components:** Filterable log table with user, action, target, timestamp, IP
- **Backend:** AuditLog query with pagination; Admin/Auditor only

---

## In-App Notification Center (`/notifications/`)
- **Purpose:** Central inbox for system alerts
- **Components:** Categorized notification list (loan, fine, reservation, system); read/unread status; mark-as-read
- **Backend:** InAppNotification query filtered by `current_user.id`; ordered by created_at DESC

---

# 12. API Documentation

All REST API endpoints are under the `/api` prefix. Responses follow the format:
```json
{"status": "success" | "error", "data": {}, "message": ""}
```

All endpoints require `@login_required` (session-based authentication).

---

## Books API

### `GET /api/books/search`
| Field | Details |
|---|---|
| **Purpose** | Search books with filters |
| **Query Params** | `q` (text), `lang` (ISO code), `category` (ID), `mood` (ID), `page`, `per_page` |
| **Response** | `{books: [...], total, page, pages}` |
| **DB Operation** | SELECT books JOIN authors WHERE is_active + filters LIMIT per_page |

### `GET /api/books/isbn/<isbn>`
| Field | Details |
|---|---|
| **Purpose** | Fetch book metadata from Open Library by ISBN |
| **Response** | `{title, author, publisher, cover_url, ...}` |
| **External Call** | `https://openlibrary.org/api/books?bibkeys=ISBN:XXXXXX` |

---

## Members API

### `GET /api/members/<code>/profile`
| Field | Details |
|---|---|
| **Purpose** | Get member profile by code or name |
| **Path Param** | `code` — member code or name fragment |
| **Response** | `{member: {...}, active_loans, outstanding_fines}` |

---

## Loans API

### `POST /api/loans/issue`
| Field | Details |
|---|---|
| **Purpose** | Issue a book (JSON body) |
| **Body** | `{book_id, member_id}` |
| **Response** | Loan dict on success |
| **Validation** | Book availability, member existence |

### `POST /api/loans/return`
| Field | Details |
|---|---|
| **Purpose** | Return a borrowed book |
| **Body** | `{loan_id}` |
| **Response** | Updated loan dict |

---

## Fines API

### `GET /api/fines/<member_id>`
| Field | Details |
|---|---|
| **Purpose** | Get all outstanding fines for a member |
| **Response** | `{fines: [...], total_outstanding}` |

---

## Reservations API

### `POST /api/reservations/join`
| Field | Details |
|---|---|
| **Purpose** | Add current user to book's waitlist |
| **Body** | `{book_id}` |
| **Validation** | Prevents duplicate waitlist entries |

---

## Mood API

### `GET /api/mood/<mood_id>/books`
| Field | Details |
|---|---|
| **Purpose** | Get book recommendations for a mood |
| **Response** | `{books: [{...book_dict, reason: "..."}]}` |
| **Algorithm** | Weighted scoring: genre affinity + history + language + popularity |

---

## Voice API

### `POST /api/voice/search`
| Field | Details |
|---|---|
| **Purpose** | Process voice transcript and return matching books |
| **Body** | `{transcript: "...", language: "en"|"ta"|"hi"}` |
| **Response** | `{transcript, translated, results: [...]}` |

---

## Analytics API

### `GET /api/analytics/summary`
| Field | Details |
|---|---|
| **Purpose** | Fetch all dashboard analytics data |
| **Response** | `{total_books, total_members, active_loans, overdue_loans, monthly_loans[12], top_books[10], language_distribution}` |

---

## Forecast API

### `GET /api/forecast/demand`
| Field | Details |
|---|---|
| **Purpose** | Get demand forecasts for next month |
| **Response** | `{month: "YYYY-MM", forecasts: [{book_id, book_title, predicted_borrows, confidence_score}]}` |

---

## Slots API

### `POST /api/slots/book`
| Field | Details |
|---|---|
| **Purpose** | Book a reading room seat |
| **Body** | `{seat_id, branch_id, date, slot_start, slot_end}` |
| **Response** | SlotBooking dict |

---

## Goals API

### `POST /api/goals/update`
| Field | Details |
|---|---|
| **Purpose** | Set or update annual reading goal |
| **Body** | `{target_books}` |
| **Response** | Updated ReadingGoal dict |

---

## Procurement API

### `GET /api/procurement/requests`
| Field | Details |
|---|---|
| **Purpose** | Get pending book requests |
| **Query** | `sort=upvotes|recent` |

### `POST /api/procurement/upvote/<request_id>`
| Field | Details |
|---|---|
| **Purpose** | Toggle upvote on a book request |
| **Response** | `{count, action: "added"|"removed"}` |

---

# 13. Authentication & Security

## Login System
- Email + password authentication via `Member.check_password()` using Werkzeug's `check_password_hash`
- Password stored as PBKDF2:SHA256 hash (Werkzeug default)
- Account status check: `suspended` accounts blocked at login

## Registration
- Server-side validation: email format, password length ≥6, uniqueness check
- Auto-generated member code in format `SL-YYYY-NNNNN` using MAX query to prevent unique constraint failures
- Default 3-year membership assigned

## Password Reset
- 6-digit numeric OTP generated via `random.randint(100000, 999999)`
- Stored in `members.reset_code` with 10-minute expiry (`reset_expiry`)
- Code delivered via HTML email through Gmail SMTP (TLS port 587)
- Code and expiry cleared after successful reset

## Session Management
- Flask-Login session management with `login_manager.session_protection = 'strong'`
- `remember_me` cookie support
- Sessions invalidated on logout
- `@login_required` decorator on all protected routes

## CSRF Protection
- Flask-WTF `CSRFProtect` initialized application-wide
- All form submissions protected with CSRF tokens
- `WTF_CSRF_ENABLED = False` only in TestingConfig

## Role-Based Access Control
- Custom `@requires_role(*role_names)` decorator in `auth.py`
- Applied to every sensitive route (issue, add, edit, delete, waive, review, etc.)
- Roles: `Admin`, `Senior Librarian`, `Junior Librarian`, `Auditor`, `Member`
- Permission matrix stored as JSON in `roles.permissions_json`

## Input Validation
- Server-side: SQLAlchemy `@validates` decorators on model fields
- Email: `@validates('email')` — checks `@` presence, strips/lowercases
- Status enums: `@validates('status')` — asserts against allowed values list
- `copies_available` validator prevents negative values

## Audit Logging
- All Create/Update/Delete/Issue/Return/Login/Logout operations logged
- `log_action()` helper captures user ID, IP address, user agent, old/new JSON values
- Provides non-repudiation for all administrative actions

## Deployment Security
- `SECRET_KEY` stored in `.env`, loaded via `python-dotenv`
- SQL injection protected by SQLAlchemy parameterized queries
- File upload size limited: `MAX_CONTENT_LENGTH = 16MB`
- Production config disables DEBUG mode

---

# 14. User Roles & Permissions

## Role 1: Admin

| Attribute | Details |
|---|---|
| **Permissions** | Full system access |
| **Allowed Modules** | All modules |
| **Restricted Modules** | None |
| **Unique Capabilities** | Delete books (soft), waive fines, change member roles/status, view audit logs, manage branches, access full analytics |
| **Workflow** | Login → Admin Dashboard → Manage any resource → View audit trail → Generate reports |

## Role 2: Senior Librarian

| Attribute | Details |
|---|---|
| **Permissions** | Most management operations |
| **Allowed Modules** | Books (add/edit), Members (add/edit), Loans (issue/return/renew), Fines (pay/waive), Reservations, Procurement (review), Analytics, Branches, Reading Groups |
| **Restricted Modules** | Cannot delete books, cannot change roles |
| **Workflow** | Login → Dashboard → Daily operations (issue/return/fine management) |

## Role 3: Junior Librarian

| Attribute | Details |
|---|---|
| **Permissions** | Operational access only |
| **Allowed Modules** | Loans (issue/return/renew), Fines (record payment), Books (view), Members (view) |
| **Restricted Modules** | Cannot add/edit/delete books, cannot waive fines, no access to analytics or audit |
| **Workflow** | Login → Issue/Return books → Record payments |

## Role 4: Auditor

| Attribute | Details |
|---|---|
| **Permissions** | Read-only access for compliance |
| **Allowed Modules** | Audit Logs, Analytics (read-only), Books (view), Members (view) |
| **Restricted Modules** | Cannot perform any create/edit/delete operations |
| **Workflow** | Login → Review audit logs → Generate compliance reports |

## Role 5: Member (Library User)

| Attribute | Details |
|---|---|
| **Permissions** | Self-service access |
| **Allowed Modules** | Own profile, own loans, own fines, book catalog, reservations, mood matcher, voice search, reading groups, reading goals, procurement requests, seat booking |
| **Restricted Modules** | Cannot access other member profiles, cannot issue/return/waive, no admin dashboard |
| **Workflow** | Login → Member dashboard → Browse books → Reserve/borrow → Track goals |

---

# 15. UI/UX Analysis

## Design System

SmartLib uses a **premium dark-mode design system** with a deep navy and gold color palette, inspired by traditional library aesthetics combined with modern tech aesthetics.

### Color Palette
| Role | Color | Hex |
|---|---|---|
| Primary Dark | Deep Navy | `#1B2B4B` |
| Accent | Heritage Gold | `#D4A853` |
| Background | Off-White Parchment | `#F8F6F1` |
| Text on Dark | Cream | `#F0EDE8` |
| Success | Muted Green | `#27ae60` |
| Danger | Deep Red | `#e74c3c` |
| Warning | Amber | `#f39c12` |

### Typography
- **Primary:** `Inter` (Google Fonts) — clean, professional, high legibility
- **Display/Hero:** `Space Grotesk` — modern geometric, used in headings
- **Technical/Code:** `Orbitron` — used in email templates for verification codes
- **Monospace:** `Fira Code` — code and technical displays

## Responsive Design
- CSS Grid and Flexbox layouts
- Mobile-first breakpoints
- Responsive navigation with hamburger menu
- Responsive card grids for books (1→2→4 columns)

## Navigation
- Sticky top navigation bar with role-aware menu items
- Breadcrumb navigation on inner pages
- Side navigation on dashboard pages
- Badge counter on notification bell icon

## Animations & Micro-interactions
- Hover lift effect on book cards (transform: translateY)
- Fade-in animations for page content
- Smooth progress bar animations for reading goals
- Star pulse animations on Galaxy Map
- Background video (`bg.mp4`) on login page for cinematic entry

## Interactive Components
- AJAX-powered search with live autocomplete (book/member lookup)
- Chart.js animated charts for analytics
- Tabbed navigation for loan filters
- Toggle upvote button with instant count update
- Real-time seat availability grid (green/red)
- Voice recording button with pulsing animation

## Accessibility
- FontAwesome icons with ARIA labels
- Accessible seat type flag (`is_accessible` for wheelchair users)
- High-contrast text on dark backgrounds
- Form error messages with color + icon feedback

## Email Design
- Custom HTML email templates with deep navy background
- Gold accent color for verification codes and highlights
- Cyberpunk/terminal aesthetic for transactional emails
- Branded `SmartLib` header with color-coded event icons

---

# 16. Project Workflow

## User Flow (Member)
```
Visit / → Redirect to /auth/login → Login with email+password
→ Member Dashboard: view active loans, overdue, fines, recommendations
→ Browse Books (/books/) → Filter/Search/Voice/Mood
→ Book Detail → Join Waitlist (if unavailable)
→ View own loans → Renew if eligible
→ View own fines → Inform librarian for payment
→ Reading Groups → Join club → Post discussion
→ Set Reading Goal → Track annual progress
→ Submit Book Request → Upvote others' requests
→ Book Seat at Branch → Arrive with QR code
→ Download PDF Library Card
```

## Admin Flow
```
Login → Admin Dashboard (KPI overview)
→ Add/Edit Books (ISBN autofill)
→ Add/Edit Members
→ Issue Book to Member (search member + book → check eligibility)
→ Return Book (auto fine if overdue)
→ Record Fine Payment / Waive Fine
→ Review Book Requests (approve/reject)
→ Manage Branches + Seats
→ View Audit Logs (compliance)
→ Review Demand Forecast (procurement planning)
→ Export Analytics Charts
```

## System Flow (Automated)
```
08:00 AM Daily:
  APScheduler → check_overdue_loans()
  → Find Loan WHERE due_date < today AND status='active'
  → SET status='overdue'
  → CREATE/UPDATE Fine (days × ₹2/day)
  → Dispatcher.notify(member, 'overdue') → [Email, SMS, WhatsApp, In-App]

09:00 AM Daily:
  send_due_soon_reminders()
  → Find Loan WHERE due_date <= today+2 AND status='active'
  → Dispatcher.notify(member, 'due_soon') → [Email, SMS, WhatsApp, In-App]

Every 30 Min:
  notify_waitlist()
  → Find recent returned loans
  → Find next Reservation WHERE status='waiting'
  → SET status='notified'
  → Dispatcher.notify(member, 'book_available') → all channels

25th of Month:
  generate_demand_forecast()
  → pandas rolling avg (3-month window) per active book
  → Confidence = 100 - (std/mean × 50)
  → Store DemandForecast records
```

## Database Flow (Issue Loan)
```
POST /loans/issue
→ Validate book_id, member_id, copies_available > 0, fines < ₹50
→ INSERT loans (book_id, member_id, issue_date, due_date='today+14', status='active')
→ UPDATE books SET copies_available -= 1, borrow_count += 1
→ UPDATE reservations SET status='fulfilled' (if member had reservation)
→ INSERT audit_logs (ISSUED, book_title, member_code)
→ Dispatcher.notify(member, 'book_issued') → all channels
→ Redirect to member profile
```

---

# 17. Reports & Analytics

## Dashboard Analytics (Live)
| Metric | Source Table | Update Frequency |
|---|---|---|
| Total Active Books | `books` | Real-time |
| Total Members | `members` | Real-time |
| Active Loans | `loans` | Real-time |
| Overdue Loans | `loans` | Real-time |
| Outstanding Fines Total | `fines` | Real-time |
| Books Added Today | `books` | Real-time |
| New Members Today | `members` | Real-time |

## Chart Analytics (`/api/analytics/summary`)
| Chart | Description | Data Source |
|---|---|---|
| Monthly Loans (12 months) | Loan count per month for the last year | `loans.created_at` GROUP BY month |
| Top 10 Books | Most borrowed books by `borrow_count` | `books.borrow_count` DESC LIMIT 10 |
| Language Distribution | Book count by language (pie chart) | `books JOIN languages` GROUP BY language |

## Demand Forecast Report
- **Source:** `demand_forecasts` table
- **Algorithm:** pandas 3-month rolling average + linear trend
- **Output:** Predicted borrows for next month + confidence score (0–100)
- **Trigger:** 25th of each month (APScheduler)
- **Consumer:** Admin dashboard "High Demand Books" widget

## Audit Log Report
- **Source:** `audit_logs` table
- **Filters:** By action type, by user, by date range
- **Export:** Tabular display (browser print / future CSV export)

## Member Reading Summary
- Books read per year (from loan history)
- Progress toward annual target
- Streak data (consecutive reading months)
- Available via member profile and goals page

---

# 18. Third-Party Integrations

## 1. Gmail SMTP (Flask-Mail)
- **Provider:** Google Gmail SMTP (`smtp.gmail.com:587 TLS`)
- **Library:** `Flask-Mail 0.10.0`
- **Configuration:** `MAIL_USERNAME`, `MAIL_PASSWORD` (App Password) in `.env`
- **Purpose:** Password reset OTP emails, book issued/overdue/fine/due-soon HTML emails
- **Authentication:** Gmail App Password (16-character, 2FA required)

## 2. Twilio (SMS + WhatsApp)
- **Provider:** Twilio Communications
- **Library:** `twilio 9.4.0`
- **Configuration:** `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER`, `TWILIO_WHATSAPP_NUMBER`
- **SMS Purpose:** Book issued/returned/overdue/fine/available/renewed alerts
- **WhatsApp Purpose:** WhatsApp Business API messages for library events
- **WhatsApp Sandbox Number:** `whatsapp:+14155238886`

## 3. Fast2SMS (Indian SMS Gateway)
- **Provider:** Fast2SMS.com
- **Configuration:** `FAST2SMS_API_KEY` in `.env`
- **Purpose:** Cost-effective SMS for Indian phone numbers
- **Switch:** `SMS_PROVIDER=fast2sms` in `.env`

## 4. Open Library API
- **Provider:** Internet Archive / Open Library
- **Endpoint:** `https://openlibrary.org/api/books?bibkeys=ISBN:<isbn>&format=json&jscmd=data`
- **Library:** `requests 2.32.3`
- **Purpose:** ISBN-based autofill of title, author, publisher, cover, description during book entry
- **File:** `services/isbn_service.py`

## 5. AniList GraphQL API
- **Purpose:** Fetch cover images for anime/manga books in the catalog
- **File:** `fetch_anilist_covers.py`

## 6. Jikan API (MyAnimeList)
- **Purpose:** Alternative anime/manga cover fetcher
- **File:** `fetch_jikan_covers.py`

## 7. iTunes Search API
- **Purpose:** Regional book cover image fetching
- **File:** `add_regional_covers_itunes.py`

## 8. UI Avatars API
- **Provider:** `https://ui-avatars.com`
- **Purpose:** Auto-generate initials-based avatars for members without profile photos
- **URL Pattern:** `https://ui-avatars.com/api/?name={name}&background=1B2B4B&color=D4A853&size=128`

## 9. Google Translate (googletrans)
- **Library:** `googletrans 4.0.0rc1`
- **Purpose:** Tamil (`ta`) → English and Hindi (`hi`) → English translation for voice search
- **Fallback:** Static dictionary of known Tamil classic titles

## 10. OpenLibrary Cover CDN
- **URL Pattern:** `https://covers.openlibrary.org/b/isbn/{isbn}-L.jpg`
- **Purpose:** Book cover image fallback when no custom cover URL is set

## 11. Chart.js
- **Version:** CDN
- **Purpose:** Client-side interactive charts for analytics dashboard (bar, line, pie, doughnut)

## 12. Font Awesome
- **Version:** CDN (Free)
- **Purpose:** Icon system throughout the UI (navigation, buttons, badges, notifications)

## 13. Google Fonts
- **Fonts:** Inter, Space Grotesk, Orbitron
- **Purpose:** Premium typography for all UI text

---

# 19. Error Handling

## Validation Errors
- Server-side: Flash messages via `flask.flash()` with Bootstrap alert categories (`danger`, `warning`, `info`, `success`)
- SQLAlchemy `@validates` raises `ValueError` / `AssertionError` for invalid field values
- Form inputs validated before DB operations; redirect back to form on failure

## API Errors
- All `/api/*` endpoints return structured JSON: `{"status": "error", "data": {}, "message": "..."}`
- HTTP status codes used correctly: 400 (bad request), 404 (not found), 403 (forbidden)
- `api_error(message, code)` helper function standardizes error responses

## Database Errors
- All DB operations wrapped in `try/except` with `db.session.rollback()` on failure
- Unique constraint errors caught and user-friendly messages displayed
- `IntegrityError` from SQLAlchemy caught in add_book, add_member, register flows

## Scheduler Errors
- Each scheduled job wrapped in `try/except`; errors logged via `logger.error()`
- `db.session.rollback()` called on exception to prevent partial state

## Notification Errors
- Dispatcher catches exceptions per channel individually
- Failed channel marked as `'error'` in results dict
- `logger.error()` records failure details
- Failed notifications do not block the primary operation

## Logging
- Production: Rotating file handler (`logs/smartlib.log`), max 10MB, 10 backup files
- Log format: `%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]`
- Log level: `INFO`
- Startup: `app.logger.info('SmartLib startup')` on every launch

## HTTP 404
- Flask default 404 handler with flash message for missing resources
- `get_or_404()` used on all detail/edit/delete routes

---

# 20. Deployment Details

## Development Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env  # Configure DB, SMTP, Twilio keys

# Initialize database
flask db init
flask db migrate -m "initial"
flask db upgrade

# Seed data (optional)
python seed.py
python seed_books.py
python seed_regional_books.py

# Run development server
python run.py
# → Running on http://127.0.0.1:5000
```

## Environment Variables (`.env`)

| Variable | Purpose | Example |
|---|---|---|
| `SECRET_KEY` | Flask session signing | `your-secret-key-here` |
| `DATABASE_URL` | Production DB URI | `mysql+pymysql://user:pass@host/smartlib_db` |
| `MYSQL_HOST` | MySQL host | `localhost` |
| `MYSQL_PORT` | MySQL port | `3306` |
| `MYSQL_USER` | MySQL user | `root` |
| `MYSQL_PASSWORD` | MySQL password | `password` |
| `MYSQL_DB` | Database name | `smartlib_db` |
| `MAIL_SERVER` | SMTP server | `smtp.gmail.com` |
| `MAIL_PORT` | SMTP port | `587` |
| `MAIL_USE_TLS` | Enable TLS | `True` |
| `MAIL_USERNAME` | Sender email | `your@gmail.com` |
| `MAIL_PASSWORD` | Gmail App Password | `xxxx xxxx xxxx xxxx` |
| `TWILIO_ACCOUNT_SID` | Twilio SID | `ACxxxxxxxxxxxx` |
| `TWILIO_AUTH_TOKEN` | Twilio token | `xxxxxxxxxxxxxxxx` |
| `TWILIO_PHONE_NUMBER` | Twilio phone | `+1234567890` |
| `TWILIO_WHATSAPP_NUMBER` | WhatsApp number | `whatsapp:+14155238886` |
| `FAST2SMS_API_KEY` | Fast2SMS key | `xxxxxxxxxxxx` |
| `SMS_PROVIDER` | SMS backend | `twilio` / `fast2sms` / `stub` |
| `FLASK_ENV` | App environment | `development` / `production` |

## Production Configuration
- Set `FLASK_ENV=production` to switch to `ProductionConfig`
- `DEBUG=False`, `TESTING=False`
- Use Gunicorn or uWSGI as WSGI server: `gunicorn -w 4 -b 0.0.0.0:8000 run:app`
- Reverse proxy: Nginx as frontend for static file serving
- MySQL with `pool_size=10`, `max_overflow=20`, `pool_recycle=300`
- SSL/TLS certificate via Let's Encrypt

## Database Migration
```bash
flask db migrate -m "description of changes"
flask db upgrade
```

---

# 21. Performance Optimization

## Database Optimization
- **Indexing:** 20+ custom indexes on all foreign keys, search columns (title, isbn, email, member_code, status, due_date)
- **Connection Pooling:** MySQL pool_size=10, max_overflow=20, pool_recycle=300s, pool_pre_ping=True
- **Lazy Loading:** All SQLAlchemy relationships use `lazy='select'` to prevent N+1 queries
- **Pagination:** All list views paginated (books: 16/page, members: 20/page, loans: 25/page, audit: 50/page)
- **Query Optimization:** Aggregate queries use `func.sum()`, `func.count()` for single-pass operations

## Caching
- Static assets (CSS, JS, images) served with browser cache headers
- Book cover images cached via browser using CDN URLs (OpenLibrary, iTunes)
- Demand forecasts pre-computed monthly and cached in `demand_forecasts` table

## Code Optimization
- **Application Factory Pattern**: Single app instance creation; blueprints registered once
- **Lazy Imports**: Heavy modules (pandas, numpy, googletrans) imported only when needed inside functions
- **Schema Auto-Patch**: `_check_and_update_schema()` runs only on startup, checks columns once
- **Jinja2 Filters**: Custom filters compiled once at startup (format_date, currency_inr, etc.)

## Scheduler
- APScheduler with `BackgroundScheduler` — does not block request handling
- IST timezone (`Asia/Kolkata`) for correct scheduling
- `replace_existing=True` prevents duplicate job registration on restart

## Static Files
- `bg.mp4` (7.1MB) served only on the login page
- External CDN resources (Chart.js, Font Awesome, Google Fonts) reduce server bandwidth

---

# 22. Testing Documentation

## Automated Tests
- **TestingConfig** available with `TESTING=True`, in-memory SQLite (`sqlite:///:memory:`), `WTF_CSRF_ENABLED=False`
- Test framework: `pytest` (standard Python testing)
- Run: `pytest` or `flask test`

## Manual Testing Scenarios

| Test Case | Expected Outcome |
|---|---|
| Login with valid credentials | Redirected to dashboard |
| Login with wrong password | Flash error, stay on login |
| Login with suspended account | Flash suspended error |
| Register with existing email | Flash "Email already registered" |
| Register with non-matching passwords | Flash validation error |
| Issue book with 0 copies available | Flash "No copies available" |
| Issue book to member with fines > ₹50 | Flash fine warning, block issue |
| Return overdue book | Fine auto-created, flash fine amount |
| Renew loan with waitlist | Flash "Cannot renew — members waiting" |
| Waive fine without Senior role | 403 permission denied |
| Delete book as non-Admin | 403 permission denied |
| Voice search in Tamil | Translated to English, books returned |
| Mood selection | 6 scored book recommendations returned |
| Join already-full reading group | Flash "Group is full" |
| Upvote book request twice | Second upvote removes the first |
| Book seat already booked | Flash conflict error |
| ISBN autofill with valid ISBN | Open Library data pre-fills form |
| Password reset with expired OTP | Flash "Code has expired" |

## Validation Scenarios
- SQL injection: All inputs via SQLAlchemy parameterized queries (safe)
- XSS: Jinja2 auto-escaping (safe by default)
- CSRF: Flask-WTF tokens on all POST forms
- Negative copies: `@validates('copies_available')` raises `ValueError`
- Invalid email: `@validates('email')` checks `@` presence

---

# 23. Future Enhancements

## Short-Term Improvements
- **CSV/Excel Export**: Export loan history, member list, fine reports to CSV/Excel using pandas
- **Barcode Scanner Integration**: Web-based barcode scanner for quick book issue via USB/camera
- **Email Template Builder**: Admin interface to customize HTML email templates
- **Google Maps Integration**: Branch location map using Google Maps API (latitude/longitude already stored)
- **Book Condition Management**: Upload and track physical condition photos per book

## Long-Term Improvements
- **Mobile App**: React Native or Flutter app using the existing REST API
- **AI Chatbot**: Integration of a GPT-based chatbot for 24/7 member support
- **Book Review System**: Member ratings and reviews for books (1–5 stars)
- **Digital Library Integration**: E-book and digital resource management
- **Inter-Branch Transfers**: Book transfer request system between branches
- **Membership Renewal Portal**: Online membership fee payment and renewal

## AI Features
- **Collaborative Filtering**: User-based and item-based collaborative filtering for more accurate recommendations
- **NLP Search**: Semantic search using sentence embeddings (e.g., sentence-transformers)
- **Overdue Prediction**: ML model to predict which loans are at risk of becoming overdue (using `AIPrediction` model already in schema)
- **Reading Pattern Analysis**: Member reading behavior clusters for personalized homepages

## Scalability Improvements
- **Redis Caching**: Cache frequently-read data (top books, dashboard counts) in Redis
- **Celery Task Queue**: Replace APScheduler with Celery + Redis for distributed job processing
- **Microservices**: Extract notification service as independent microservice
- **CDN**: Serve static assets via CDN for global performance
- **Horizontal Scaling**: Stateless app design already compatible with load balancer deployment

## Security Enhancements
- **Two-Factor Authentication (2FA)**: TOTP via Google Authenticator for admin accounts
- **Rate Limiting**: Flask-Limiter on API and auth endpoints to prevent brute-force
- **HTTPS Enforcement**: Strict-Transport-Security header
- **Content Security Policy**: CSP headers to prevent XSS
- **Penetration Testing**: Third-party security audit

---

# 24. Challenges Faced

## Technical Challenges

**Challenge 1: APScheduler with Flask App Context**
- *Problem:* Scheduled jobs run in separate threads and have no access to Flask's `g`, `current_app`, or DB session
- *Solution:* Pass the `app` object as a parameter to each job function; use `with app.app_context():` block inside each job

**Challenge 2: SQLite vs MySQL Compatibility**
- *Problem:* BigInteger type incompatible with SQLite; MySQL-specific charset/collation settings cause errors in development
- *Solution:* Used `BigInteger().with_variant(Integer, 'sqlite')` pattern; conditional `SQLALCHEMY_ENGINE_OPTIONS` for pool settings only when not using SQLite

**Challenge 3: Unique Constraint Errors on Member/Book Code Generation**
- *Problem:* Simple `count()+1` for code generation caused race conditions with existing data
- *Solution:* Used `db.session.query(func.max(Member.member_code)).filter(... like f'SL-{year}-%')` to extract the highest existing number and increment safely

**Challenge 4: Multi-Channel Notification Architecture**
- *Problem:* Tightly coupled notification calls scattered across route handlers
- *Solution:* Designed centralized `dispatcher.notify()` with event type → channel → handler lookup tables; member preferences and system config checked in one place

**Challenge 5: JSON Column Change Detection in SQLAlchemy**
- *Problem:* Mutating a JSON column (dict) in-place doesn't trigger SQLAlchemy's dirty tracking
- *Solution:* Used `flag_modified(member, 'notification_preferences')` after dict mutation to force change detection and database update

## Database Challenges

**Challenge 6: Dynamic Schema Updates**
- *Problem:* `reset_code`, `reset_expiry`, and `notification_preferences` columns were added post-initial-schema; production DB had no easy migration path
- *Solution:* `_check_and_update_schema()` in the app factory runs `ALTER TABLE` statements only if columns are missing, using SQLAlchemy's inspector

**Challenge 7: Regional Language Encoding**
- *Problem:* Tamil script characters (Unicode) caused encoding errors in MySQL
- *Solution:* Set `mysql_charset='utf8mb4'` and `mysql_collate='utf8mb4_unicode_ci'` on all model `__table_args__`

## UI Challenges

**Challenge 8: 3D Virtual Shelf and Galaxy Map Performance**
- *Problem:* Rendering hundreds of books as canvas elements caused frame-rate drops
- *Solution:* Limited galaxy to batch rendering; used requestAnimationFrame; pagination on standard views

**Challenge 9: Voice Search Cross-Browser Compatibility**
- *Problem:* `webkitSpeechRecognition` only available in Chrome/Edge
- *Solution:* Feature detection before enabling the microphone button; graceful fallback with user message

## Deployment Challenges

**Challenge 10: Gmail SMTP App Password**
- *Problem:* Gmail 2FA required App Password; regular password rejected by SMTP
- *Solution:* Generated 16-character Gmail App Password; stored securely in `.env`; `MAIL_DEBUG=False` to suppress verbose SMTP output in logs

---

# 25. Learning Outcomes

## Technical Skills Gained
- Flask application factory pattern and Blueprint modular architecture
- SQLAlchemy ORM: model design, relationships, validators, `@validates` decorators
- Database design: normalization, indexing strategies, foreign key constraints
- APScheduler integration with Flask application context
- Multi-channel notification system design (dispatcher pattern)
- REST API design with JSON responses and proper HTTP status codes
- Password security with PBKDF2 (Werkzeug)
- Session management with Flask-Login
- CSRF protection with Flask-WTF
- pandas and numpy for data analysis and demand forecasting
- googletrans for multilingual text translation
- fpdf2 for programmatic PDF generation
- qrcode library for QR code generation
- Open Library API integration for metadata enrichment
- Twilio SDK for SMS and WhatsApp messaging
- Flask-Mail for SMTP email dispatch
- Jinja2 templating: filters, macros, template inheritance

## Tools Learned
- **Flask Ecosystem**: Flask, Flask-SQLAlchemy, Flask-Login, Flask-Mail, Flask-WTF, Flask-Migrate
- **Database Tools**: SQLite Browser, MySQL Workbench, Alembic migrations
- **Package Management**: pip, requirements.txt, virtual environments
- **API Testing**: Browser DevTools, Postman (API endpoints)
- **Version Control**: Git for source code management
- **Development Environment**: VS Code, Python debugger

## Programming Concepts Learned
- MVC (Model-View-Controller) architectural pattern
- Application Factory design pattern
- Blueprint-based modular application structure
- Decorator pattern (`@requires_role`, `@login_required`)
- Event-driven architecture (notification dispatcher)
- Background job processing with cron triggers
- Database connection pooling and optimization
- Soft deletion pattern (`is_active=False`)
- JSON storage in relational databases
- Pagination and efficient list rendering

## Industry Practices Learned
- Environment variable management for secrets (12-Factor App principles)
- Logging with rotating file handlers for production
- RBAC (Role-Based Access Control) implementation
- Audit trail design for enterprise compliance
- Error handling: try/except, rollback, user-friendly messages
- API versioning and consistent response formatting
- Database migration strategy with Flask-Migrate/Alembic
- Configuration management for multiple environments (dev/test/prod)

---

# 26. Conclusion

SmartLib represents a comprehensive, enterprise-grade Library Management System that goes far beyond the scope of a typical academic project. Developed entirely from scratch using Python and the Flask framework, it demonstrates mastery of full-stack web development, database engineering, system architecture, and modern software engineering practices.

The project successfully addresses the real-world problem of digitizing library operations by implementing a complete, role-aware multi-user system with five distinct user roles, each with carefully designed access controls. The automated overdue detection and fine generation system — powered by APScheduler running background jobs — eliminates manual tracking errors and prevents revenue leakage, directly addressing one of the most critical operational challenges faced by physical libraries.

What sets SmartLib apart from conventional library management systems is its suite of intelligent features. The Mood-Based Book Recommendation engine uses a multi-factor weighted scoring algorithm to personalize the reading discovery experience in a way no traditional catalog search can match. The Voice Search feature with Tamil and Hindi translation support makes the system accessible to non-English speakers, reflecting genuine sensitivity to the Indian reader's linguistic diversity. The Demand Forecasting module, powered by pandas rolling-window analysis and numpy statistical computations, transforms raw borrowing data into actionable procurement intelligence.

The notification architecture demonstrates sophisticated software design: a centralized dispatcher routes library events across four communication channels simultaneously — Email, SMS, WhatsApp, and In-App — while respecting each member's notification preferences at a granular level. This kind of thoughtful, member-centric design reflects the project's commitment to user experience, not just feature completeness.

The inclusion of community features — Reading Groups with threaded discussions, Annual Reading Goals with gamified streak tracking, Achievement Badges, and a Community Book Procurement Board — transforms SmartLib from an administrative tool into a genuine community platform that encourages engagement, loyalty, and a culture of reading.

From an engineering perspective, the codebase demonstrates best practices: Blueprint-modular architecture for maintainability, comprehensive audit trails for accountability, dynamic schema patching for operational resilience, consistent error handling with database rollbacks, production-grade logging with rotating file handlers, and full support for environment-variable-driven configuration across development, testing, and production environments.

SmartLib is not just a student project — it is a production-ready platform that a real library network could deploy with confidence. It is a testament to what thoughtful engineering, creative feature design, and deep empathy for users can accomplish within the Python web ecosystem.

---

# 27. Resume Description

## 50-Word Version

**SmartLib — Smart Library Management System** | Python, Flask, SQLAlchemy, MySQL
Developed a full-stack library management system with automated fine calculation, mood-based AI book recommendations, multilingual voice search (Tamil/Hindi), multi-channel notifications (Email/SMS/WhatsApp/In-App), demand forecasting (pandas/numpy), community reading groups, gamified reading goals, multi-branch management, and a comprehensive audit trail.

---

## 100-Word Version

**SmartLib — Smart Library Management System** | Python · Flask · SQLAlchemy · MySQL · APScheduler · Twilio · pandas

Architected and developed a production-ready, full-stack Library Management System using Flask (MVC pattern, 17 Blueprints, 24-table SQLAlchemy database). Key innovations include: a Mood-Based AI Book Recommendation engine using multi-factor weighted scoring; multilingual Voice Search with Tamil/Hindi-to-English translation via googletrans; a Unified Notification Dispatcher routing events across Email (Flask-Mail), SMS (Twilio), WhatsApp, and In-App channels simultaneously based on member preferences; monthly Demand Forecasting using pandas rolling averages; gamified Annual Reading Goals with badge awards; Community Reading Groups with threaded discussions; multi-branch seat booking; PDF library card generation (fpdf2); QR code member identification; and full audit trail logging for compliance.

---

## 200-Word Version

**SmartLib — Smart Library Management System** | Python · Flask · SQLAlchemy · MySQL · APScheduler · Twilio · pandas · numpy · googletrans

Designed, architected, and single-handedly developed a full-stack, enterprise-grade Library Management System targeting Indian public libraries, featuring a 17-Blueprint Flask application with 24 SQLAlchemy ORM models, comprehensive role-based access control (5 roles: Admin, Senior/Junior Librarian, Auditor, Member), and dual-database support (SQLite development / MySQL production).

**Standout Technical Achievements:**
- Built a **Mood-Based AI Book Recommendation Engine** using a multi-factor scoring algorithm (genre-mood affinity weights, reading history, language preference, popularity)
- Implemented **Multilingual Voice Search** using the Web Speech API with Tamil/Hindi → English translation via googletrans, with a static fallback dictionary for Tamil classics
- Designed a **Unified Notification Dispatcher** that routes 7 event types across 4 channels (Email via Flask-Mail/Gmail SMTP, SMS via Twilio/Fast2SMS, WhatsApp via Twilio Business API, In-App via database) based on member-level preferences stored as JSON
- Integrated **APScheduler** for 4 automated background jobs: daily overdue detection + fine calculation, due-date reminders, 30-minute waitlist processing, and monthly demand forecasting using pandas rolling averages and numpy statistical confidence scoring
- Developed a **Knowledge Galaxy Map** — a full-screen HTML5 Canvas star-map visualization of the entire book catalog organized by genre
- Implemented **PDF Library Card Generation** using fpdf2 and **QR Code Member Identification** using qrcode[pil]
- Integrated **Open Library API** for ISBN-based automatic metadata population during book entry

The system demonstrates mastery of Flask ecosystem, ORM-based database engineering, event-driven architecture, third-party API integration, and production-ready application configuration with rotating file logging, dynamic schema patching, and environment-variable-driven multi-environment support.

---

# 28. Viva Questions & Answers

---

**Q1. What is the architecture of SmartLib?**

**A:** SmartLib follows a three-tier MVC (Model-View-Controller) architecture implemented using Flask's Blueprint system. The Model layer consists of 24 SQLAlchemy ORM models organized across 11 model files. The View layer uses Jinja2 templates with template inheritance from `base.html`. The Controller layer is implemented as 17 Flask Blueprints, each handling a specific functional domain with its own URL prefix. An additional Services layer encapsulates business logic separate from the route handlers.

---

**Q2. What is the Application Factory pattern and why was it used?**

**A:** The Application Factory pattern (`create_app()`) is a design pattern where the Flask app instance is created inside a function rather than at module level. This allows: (1) multiple app instances with different configurations (e.g., test vs. production), (2) extensions to be initialized before the app is created, and (3) Blueprint registration to happen cleanly in one place. It also prevents circular imports because models and routes can be imported inside the factory function after all extensions are initialized.

---

**Q3. How does the role-based access control work?**

**A:** RBAC is implemented via the custom `@requires_role(*role_names)` decorator defined in `auth.py`. The decorator checks `current_user.is_authenticated` first, then verifies `current_user.role.name` is in the allowed roles list. If not, it flashes a "permission denied" message and redirects to the dashboard. This decorator is applied to any route that requires elevated privileges (e.g., `@requires_role('Admin', 'Senior Librarian')`).

---

**Q4. How is the database designed? Explain the key relationships.**

**A:** The database has 24 tables. Key relationships: (1) `members` → `roles` (many-to-one); (2) `loans` → `books` and `members` (many-to-many resolved through loans table); (3) `fines` → `loans` (one-to-one — each loan has at most one fine); (4) `books` → `categories`, `authors`, `languages` (many-to-one each); (5) `reservations` → `books` and `members` (waitlist queue); (6) `slot_bookings` → `seats`, `members`, `branches`; (7) `reading_groups` → `group_members` → `members` (many-to-many). Self-referential: `categories` (parent-child hierarchy), `group_discussions` (threaded replies).

---

**Q5. How does the Mood-Based Recommendation Algorithm work?**

**A:** The algorithm in `mood_service.py` operates in 4 steps: (1) Fetch genre-mood mappings from `mood_genre_map` ordered by weight DESC (top 3 genres); (2) Query books in those genres that have copies available; (3) Score each book: base score = genre weight (0.0–1.0) + 0.2 if member hasn't read it + 0.15 if language matches member's preference + 0.1 × popularity ratio; (4) Sort by score DESC, return top 6 with reason texts. If no genre mappings exist, fallback to most popular books.

---

**Q6. Explain the multi-channel notification system.**

**A:** The system uses a Dispatcher pattern. When any library event occurs (e.g., book returned), the route handler calls `notify(member, event_type, context)`. The dispatcher: (1) reads `NOTIFICATION_CHANNELS_ENABLED` from app config; (2) reads `member.notification_preferences` JSON; (3) looks up the handler function for each channel + event type from dispatch tables; (4) calls each enabled handler where the member has opted in; (5) overrides opt-out for critical events (overdue, fine) on in-app channel. Results per channel are logged.

---

**Q7. How does the automated fine system work?**

**A:** APScheduler runs `check_overdue_loans()` daily at 8:00 AM IST. It queries: `SELECT * FROM loans WHERE due_date < today AND status = 'active'`. For each result, it: (1) changes loan status to 'overdue'; (2) calculates `fine_amount = days_overdue × FINE_PER_DAY (₹2)`; (3) creates a new Fine record or updates an existing one; (4) inserts an AuditLog entry; (5) dispatches notifications via the multi-channel dispatcher. When a book is returned manually, the return route also checks overdue status and creates/updates the fine at that point.

---

**Q8. How does password security work?**

**A:** Passwords are never stored in plain text. `Member.set_password(password)` calls Werkzeug's `generate_password_hash(password)` which uses PBKDF2:SHA256 with a random salt. On login, `Member.check_password(password)` calls `check_password_hash(stored_hash, provided_password)` which recomputes the hash and compares. For password reset, a 6-digit numeric OTP is generated via `random.randint(100000, 999999)`, stored in `reset_code` with a 10-minute expiry. After use, both fields are cleared.

---

**Q9. What is APScheduler and how is it configured?**

**A:** APScheduler (Advanced Python Scheduler) is a background job scheduling library that runs Python functions on a schedule within the same process. It uses a `BackgroundScheduler` initialized with `timezone='Asia/Kolkata'`. Four jobs are registered: `check_overdue_loans` (cron: hour=8, minute=0), `send_due_soon_reminders` (cron: hour=9, minute=0), `notify_waitlist` (interval: every 30 minutes), `generate_demand_forecast` (cron: day=25, hour=0). `replace_existing=True` prevents duplicate jobs on server restart. The scheduler starts only in non-testing mode.

---

**Q10. How does the Voice Search feature work technically?**

**A:** The browser uses the Web Speech API (`webkitSpeechRecognition`) to capture audio and convert it to a text transcript. The transcript is sent via `fetch()` POST as JSON to `/api/voice/search` with the selected language code. The server-side `voice_service.process_voice_search(transcript, language)` function: (1) if language is 'ta', translates Tamil to English via `googletrans.Translator`; (2) if 'hi', translates Hindi to English; (3) uses the (possibly translated) text to search `books.title`, `authors.name`, `books.isbn`, `books.description` with SQLAlchemy `ilike()`. Tamil fallback uses a static dictionary for 7 classical Tamil titles.

---

**Q11. What is the difference between the Admin and Senior Librarian roles?**

**A:** The Admin role has full system access including: soft-deleting books (`/books/delete/<id>` — `@requires_role('Admin')` only), changing member roles and status, viewing the audit log, managing branches, and deleting data. The Senior Librarian can add and edit books and members, issue/return loans, waive fines, review procurement requests, and view analytics — but cannot delete books or change member roles. Junior Librarians can only issue/return books and record payments. This distinction ensures the principle of least privilege.

---

**Q12. How does demand forecasting work?**

**A:** The `generate_demand_forecast()` job (runs 25th of each month) uses pandas and numpy. For each active book: (1) fetch monthly loan counts for the past 12 months using SQL `GROUP BY year, month`; (2) if fewer than 3 data points, use simple mean with 30% confidence; (3) otherwise, compute a `pd.Series.rolling(window=3).mean()` for the prediction + linear trend (last - first count / n); (4) confidence is computed as `100 - (std/mean × 50)` — lower variance → higher confidence; (5) results stored in `demand_forecasts` table for the next month.

---

**Q13. How is CSRF protection implemented?**

**A:** Flask-WTF's `CSRFProtect(app)` is initialized in the app factory. It automatically protects all POST/PUT/DELETE forms by requiring a hidden `{{ csrf_token() }}` Jinja2 macro field. If the token is missing or invalid, the request returns a 400 error. AJAX requests use a `X-CSRFToken` header. CSRF is disabled only in `TestingConfig` via `WTF_CSRF_ENABLED = False`.

---

**Q14. Explain soft deletion in the system.**

**A:** Soft deletion means records are never physically deleted from the database. Instead, a boolean flag `is_active = False` is set. For books: `book.is_active = False` in `delete_book()`. All queries filter `Book.query.filter_by(is_active=True)` to exclude deleted books. This preserves data integrity (no orphan loans/fines referencing deleted books), maintains audit history, and allows recovery. The `ON DELETE RESTRICT` foreign key constraint on loans → books also prevents accidental hard deletion.

---

**Q15. How does the waitlist system work end-to-end?**

**A:** (1) Member visits a book detail page with 0 copies available and clicks "Join Waitlist". (2) A `Reservation` record is created with `status='waiting'`. (3) When a book is returned, `loans.return_loan()` queries the first reservation for that book (ordered by `created_at` ASC). (4) It sets `reservation.status='notified'` and `notified_at=now`. (5) Calls `notify(next_reservation.member, 'book_available', {'book': loan.book})` via the dispatcher. (6) The `notify_waitlist` scheduler job runs every 30 minutes to handle any missed notifications. (7) If the member collects the book (loan issued), the reservation becomes `fulfilled`. The `expires_at` field allows a 48-hour pickup window.

---

**Q16. What external APIs are integrated and for what purposes?**

**A:** (1) **Open Library API** — fetches book metadata (title, author, publisher, description, cover) by ISBN during book addition; (2) **Gmail SMTP** — email delivery via Flask-Mail for all transactional notifications; (3) **Twilio REST API** — SMS and WhatsApp message delivery; (4) **Fast2SMS API** — alternative Indian SMS gateway; (5) **googletrans** — Tamil/Hindi to English translation for voice search; (6) **AniList GraphQL** / **Jikan API** — anime/manga book cover fetching (batch seeding scripts); (7) **iTunes Search API** — regional book cover fetching; (8) **UI Avatars API** — auto-generated initials avatars for members without photos; (9) **OpenLibrary Covers CDN** — book cover fallback by ISBN.

---

**Q17. How is the audit trail implemented?**

**A:** The `log_action()` helper function in `auth.py` creates an `AuditLog` record on every significant operation. It captures: `user_id` (current_user.id), `action` (ADDED/EDITED/DELETED/ISSUED/RETURNED/WAIVED/LOGIN/etc.), `target_table`, `target_id`, `target_description` (human-readable), `old_value_json` (before state as dict), `new_value_json` (after state as dict), `ip_address` (request.remote_addr), `user_agent` (User-Agent header, truncated to 300 chars). This provides non-repudiation and a complete change history for compliance.

---

**Q18. How does loan renewal work and what prevents abuse?**

**A:** Renewal is handled by `loans.renew_loan(loan_id)`. Three checks prevent abuse: (1) **Max renewals**: `loan.can_renew` property checks `renewed_count < MAX_RENEWALS (2)` and `status='active'`; (2) **Waitlist check**: queries `Reservation WHERE book_id=? AND status='waiting'` — if any reservation exists, renewal is blocked ("members are waiting for this book"); (3) **Permission**: members can only renew their own loans. On success: `due_date = today + 14 days`, `renewed_count += 1`, `status = 'active'` (re-activates if somehow overdue), notification sent.

---

**Q19. Explain the Member model and its key properties.**

**A:** `Member` extends both `UserMixin` (Flask-Login integration) and `db.Model` (SQLAlchemy). Key computed properties: `is_admin` (role.name == 'Admin'), `is_librarian` (role in Senior/Junior Librarian), `is_member` (role.name == 'Member'), `avatar_url` (returns profile photo or UI Avatars fallback), `active_loans_count` (live COUNT query), `current_fine_amount` (live SUM of outstanding fines). The `@validates('email')` ensures lowercase + @ presence. `@validates('status')` enforces allowed values. Member code format: `SL-YYYY-NNNNN`.

---

**Q20. How are book covers managed?**

**A:** The `Book.cover_url` property implements a 3-level fallback chain: (1) Use `cover_image_url` if explicitly set; (2) If ISBN exists, construct OpenLibrary URL: `https://covers.openlibrary.org/b/isbn/{isbn}-L.jpg`; (3) Always-available fallback to `/static/img/book-placeholder.png`. In the browser, an `onerror` event on the `<img>` tag falls back to the placeholder if the OpenLibrary CDN returns a 404. Cover art is batch-populated for seeded books using the `add_covers.py`, `add_regional_covers.py`, `fetch_anilist_covers.py`, and `fetch_jikan_covers.py` scripts.

---

**Q21. How is the seat booking system implemented?**

**A:** The seat booking UI at `/branches/seat-booking` allows members to select a branch, date, and seat. The backend: (1) queries all active `Seat` records for the selected branch; (2) queries `SlotBooking WHERE branch_id=? AND booking_date=? AND status='confirmed'` to get booked seat IDs; (3) passes both to the template which renders green (available) / red (booked) seat indicators. On booking, a conflict check re-queries for the specific seat ID + date to prevent race conditions. `SlotBooking` is created with `status='confirmed'`.

---

**Q22. What is the `_check_and_update_schema()` function and why is it needed?**

**A:** This function runs on every app startup to dynamically add missing database columns using SQLAlchemy's `inspect()` to check existing columns and `ALTER TABLE` statements to add any that are missing. It handles the `reset_code`, `reset_expiry`, and `notification_preferences` columns added to `members` after initial deployment, and auto-creates the `in_app_notifications` table if missing. This "schema migration on startup" approach allows adding new columns to production databases without running `flask db upgrade` manually, ensuring forward compatibility without downtime.

---

**Q23. Describe the notification preference system.**

**A:** `Member.notification_preferences` is a JSON column storing `{email: bool, sms: bool, whatsapp: bool, in_app: bool}`. Defaults to `{email: True, sms: True, whatsapp: False, in_app: True}`. The dispatcher checks these preferences before sending to each channel. Important: critical events (overdue, fine_generated) bypass the opt-out for `in_app` channel only — members always receive in-app alerts for financial obligations. Members can update preferences via a form on their profile page. SQLAlchemy's `flag_modified()` is used after dict mutation to ensure change detection.

---

**Q24. How is the PDF library card generated?**

**A:** The `pdf_service.generate_member_card_pdf(member)` function uses the `fpdf2` library. It creates an ID card-sized PDF (86mm × 54mm landscape — standard ID card dimensions). The card contains: (1) Deep navy background fill; (2) Gold header bar with "SmartLib - Library Card" text; (3) Member full name (Helvetica Bold 10pt); (4) Member code (Courier monospace in gold); (5) Role name; (6) Membership validity date; (7) Email address; (8) Gold footer bar with the library tagline. Saved to `UPLOAD_FOLDER/card_{member_code}.pdf` and served via `send_file()` with `as_attachment=True`.

---

**Q25. How does SmartLib handle the case where a book has multiple copies at different branches?**

**A:** The `BookBranch` model (table: `book_branches`) creates a many-to-many relationship between `books` and `branches` with additional stock tracking fields (`copies_total`, `copies_available` per branch). The `Book.branch_stock` relationship links to all `BookBranch` records. When a loan is issued at a specific branch (via `branch_id` on the `Loan`), the stock should be decremented from the appropriate `BookBranch` record. The `Branch.book_stock` relationship provides the inventory view per branch. The global `books.copies_available` tracks system-wide availability across all branches.

---

# 29. Internship Report Content

---

## Company Introduction Template

> **[Company/Institution Name]** is a [type of organization — e.g., technology company / educational institution / public library authority] located in [City, State]. Established in [Year], the organization is dedicated to [primary mission — e.g., advancing digital literacy, promoting reading culture, providing information access to the public]. With a team of [N] professionals and serving [N] [users/clients/students], the organization has been at the forefront of [relevant domain].
>
> The [Department/Team] where this internship was conducted focuses on [specific function — e.g., software development, IT infrastructure, digital transformation]. The team is responsible for developing and maintaining the digital systems that support the organization's operations.

---

## Internship Objectives

The primary objectives of this internship were:

1. To gain practical experience in full-stack web application development using Python and Flask
2. To apply academic knowledge of database design (SQL, normalization, ORM) to a real-world production system
3. To understand the software development lifecycle from requirements analysis through development, testing, and deployment
4. To learn professional coding standards: modular architecture, error handling, logging, environment configuration
5. To develop a complete, deployable software product — SmartLib — that addresses a genuine operational problem
6. To integrate third-party services (SMTP, SMS, WhatsApp APIs) into a web application
7. To implement intelligent features (recommendation algorithms, demand forecasting) using data science libraries

---

## Work Done During Internship

| Week | Activities |
|---|---|
| **Week 1–2** | Requirements gathering; system design; database schema design (ER diagram, 24-table structure); technology stack selection |
| **Week 3–4** | Flask application setup; application factory; extension initialization; Blueprint skeleton creation |
| **Week 5–6** | Database model development (all 24 SQLAlchemy models); seed data creation (books, members, branches) |
| **Week 7–8** | Authentication module (login, register, password reset via OTP); role-based access control |
| **Week 9–10** | Book Management (CRUD + ISBN autofill via Open Library API); Member Management (CRUD + PDF card + QR code) |
| **Week 11–12** | Loan Management (issue/return/renew); Fine Management (auto-calculation, payment, waiver) |
| **Week 13–14** | Reservation (waitlist) system; APScheduler background jobs (overdue, reminders, waitlist, forecasting) |
| **Week 15–16** | Multi-channel notification system (Email, SMS, WhatsApp, In-App) + dispatcher architecture |
| **Week 17–18** | Mood-Based Recommendation engine; Voice Search with Tamil/Hindi translation |
| **Week 19–20** | Reading Groups + threaded discussions; Reading Goals + badges + gamification |
| **Week 21–22** | Analytics dashboard (admin + member); Chart.js integration; demand forecasting (pandas/numpy) |
| **Week 23–24** | Multi-branch management; seat booking system; Procurement module; Audit trail |
| **Week 25–26** | Knowledge Galaxy Map; 3D Virtual Shelf view; UI/UX polish; testing; documentation |

---

## Technologies Used During Internship

| Category | Technology |
|---|---|
| Backend Framework | Python 3.x, Flask 3.1.0 |
| Database ORM | SQLAlchemy 2.0, Flask-SQLAlchemy 3.1.1 |
| Database | SQLite (development), MySQL 8.x (production) |
| Authentication | Flask-Login 0.6.3, Werkzeug 3.1.2 |
| Security | Flask-WTF (CSRF), python-dotenv, cryptography |
| Email | Flask-Mail 0.10.0, Gmail SMTP |
| Messaging | Twilio 9.4.0 (SMS + WhatsApp), Fast2SMS |
| Scheduling | APScheduler 3.10.4 |
| Data Science | pandas 2.2.3, numpy 2.1.3 |
| PDF Generation | fpdf2 2.8.1 |
| QR Code | qrcode[pil] 8.0, Pillow 11.0.0 |
| Translation | googletrans 4.0.0rc1 |
| Voice | SpeechRecognition 3.11.0 |
| External APIs | Open Library API, AniList GraphQL, Jikan API, iTunes Search API |
| Frontend | HTML5, CSS3, Vanilla JavaScript, Chart.js, Font Awesome, Google Fonts |

---

## Outcomes of the Internship

**Technical Outcomes:**
- Successfully delivered SmartLib — a production-ready Library Management System with 25+ unique features
- Gained proficiency in full-stack Python web development using Flask and SQLAlchemy
- Mastered integration of 10+ third-party APIs and services
- Implemented enterprise-grade features: RBAC, audit trails, automated scheduling, multi-channel notifications
- Applied data science (pandas/numpy) to solve a real business problem (demand forecasting)

**Professional Outcomes:**
- Developed ability to design and architect a complex software system from scratch
- Practiced agile development methodology with iterative feature delivery
- Strengthened problem-solving skills through debugging complex integrations (APScheduler threading, SQLite vs MySQL compatibility, JSON column detection)
- Gained understanding of production software requirements (logging, configuration management, error handling, security)

**Business Outcomes:**
- Delivered a platform capable of replacing paper-based library management for small-to-medium Indian libraries
- Created community engagement features (reading groups, goals, mood discovery) that increase member retention
- Built demand forecasting that enables data-driven book procurement decisions

---

## Internship Conclusion

This internship was a transformative experience that bridged the gap between academic learning and professional software engineering. The development of SmartLib provided an opportunity to apply theoretical knowledge of web development, database design, algorithms, and system architecture to a real, meaningful project.

The experience of designing a 24-table relational database, implementing a multi-tier Flask application with 17 Blueprints, integrating eight third-party services, and building intelligent features like mood-based recommendations and pandas-powered demand forecasting represents a significant milestone in my technical development. More importantly, it instilled a professional discipline: writing clean, maintainable code, handling errors gracefully, logging for production visibility, and designing systems that can scale.

I am grateful for the guidance and mentorship received during this period, which helped shape not just the technical quality of SmartLib, but also my understanding of what it means to build software that genuinely serves users. This internship has prepared me to contribute effectively to any software engineering team working on complex, impactful products.

---

*Document generated by automated analysis of SmartLib source code.*
*Version: 1.0.0 | Date: June 2026*
*Author: Thirumalai | SmartLib — A next-generation library experience built for the Indian reader.*
