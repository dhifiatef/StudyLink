# Study Link Platform — Student Registration & Commission Management System

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-4.2-green.svg)](https://www.djangoproject.com/)
[![License](https://img.shields.io/badge/License-Proprietary-red.svg)]()

A dynamic, secure, scalable, and production-ready Web Application built for **Study Link Agency Sdn. Bhd.** to manage university/institute student applications, track application lifecycles through an audit timeline, and manage partner commission payouts.

---

## 🌟 Key Features

1. **Role-Based Access Control (RBAC)**:
   - 👑 **Super Admin / Owner**: Full control over staff provisioning, account toggles, password resets, financial analytics, and system audit logs.
   - 🛡️ **Manager**: Oversight on all student tickets, approvals, commission validations, and reporting.
   - 📢 **Marketing Employee**: Student profile creation, ticket applications, document uploads, and commission tracking.
   - 📝 **Registration / Operations Staff**: Visa & EMGS processing, issue reporting, and milestone tracking.
2. **Student Registration Tickets & Lifecycle Timeline**:
   - Step-by-step chronological **Process Timeline** recording dates, timestamps, employee authors, and detailed status change notes.
   - Live EMGS / Visa progress tracker (15%, 35%, 70%, 100% VAL).
   - Fast filtering tabs: `ALL`, `Pending`, `Urgent 🔥`, `Completed`, `Commission Received 🟢`, `Commission Pending 🟠`.
3. **Commission Management Module**:
   - Dynamic synchronization with student tickets.
   - Highlighted visual status badges:
     - 🟢 **Commission Received**: Paid by the institution (records Payment Reference / Bank TT number, Payment Date, Amount, Notes).
     - 🟠 **Commission Pending**: Application approved, awaiting university invoice settlement.
     - 🔴 **Cancelled / Rejected**.
4. **Dynamic Dashboard & BI Analytics**:
   - 100% dynamically calculated KPI cards (Total Students, Registrations this Month, Registered Students, Pending Applications, Total Commission, Commission Received, Commission Pending, This Month's Inflow).
   - Interactive **Chart.js** visualizations: Monthly Trends, University Market Share Doughnut, and Marketing Employee Leaderboard with conversion rates.
5. **Secure Document Vault**:
   - Upload and validation for Passport Copies, Academic Certificates, Transcripts, Offer Letters, and Payment Receipts with strict size limits (10MB) and format whitelist.
6. **Data Export & Reporting Center**:
   - Filter by Date Range, University, Marketing Staff, and Status.
   - One-click exports to **CSV** and **Excel (`.xlsx`)** with customized corporate styles.
7. **Complete Audit Trail**:
   - `ActivityLog` tracking user actions, affected objects, IP addresses, and timestamps.

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.9+ installed
- Virtualenv package

### 2. Installation & Setup

```bash
# Clone or navigate to the project directory
cd study_link_platform

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run database migrations
python manage.py makemigrations
python manage.py migrate

# Seed realistic demo data (Universities, Programs, Staff accounts, Tickets & Commissions)
python manage.py seed_demo_data

# Start development server
python manage.py runserver
```

Open your browser and visit: **`http://127.0.0.1:8000/`**

---

## 👥 Demo User Accounts

| Role | Username | Password | Email |
|---|---|---|---|
| **Super Admin / Owner** | `admin` | `Admin@123456` | `admin@studylink.com` |
| **Operations Manager** | `sarah.manager` | `Manager@123456` | `sarah.manager@studylink.com` |
| **Marketing Advisor 1** | `ahmed.mkt` | `Market@123456` | `ahmed.mkt@studylink.com` |
| **Marketing Advisor 2** | `sara.mkt` | `Market@123456` | `sara.mkt@studylink.com` |
| **Registration / EMGS Staff** | `reg.staff` | `Staff@123456` | `operations@studylink.com` |

---

## 🧪 Running Automated Tests

Run the comprehensive unit & integration test suite:

```bash
python manage.py test tests
```

---

## 📁 Modular Clean Architecture

```
study_link_platform/
├── config/             # Master settings, routing, WSGI/ASGI
├── accounts/           # Custom User model, Roles, Team Management & Auth
├── students/           # Student Master profiles with indexed queries
├── universities/       # Partner Universities, Institutes, Academic Programs & Commission Rules
├── registrations/      # Student Registration Tickets, Lifecycle Timeline & EMGS Tracking
├── commissions/        # Financial Commission Tracking, Payouts & Settlement Modals
├── documents/          # Document Storage & Security Validation
├── dashboard/          # Dynamic KPI aggregations & Performance Views
├── analytics/          # Chart.js BI visual intelligence & Agent Leaderboards
├── notifications/      # Real-time in-app notification engine
├── reports/            # Filterable Report Hub & Exporters (CSV, Excel .xlsx)
├── activity_logs/      # Compliance Audit Logging
├── core/               # Shared Utilities, Error Handlers (400, 403, 404, 500), Demo Seed Command
├── static/             # Study Link Corporate Design Tokens, CSS, JS, and Brand Assets
└── templates/          # DRY Django Template Inheritance
```

---

## 🔒 Security & Production Readiness

- **Passwords**: Hashed with Django PBKDF2 algorithm.
- **CSRF & XSS**: Protected via Django middleware & security headers.
- **File Uploads**: Validated by extension and memory limit capped at 10 MB.
- **Database Abstraction**: Built on Django ORM with indexed foreign keys (`student_id`, `ticket_id`, `passport_number`, `status`), allowing effortless migration to PostgreSQL.
- **Production Settings**: Configured to read `SECRET_KEY`, `DEBUG`, and database parameters from environment variables (`.env`).
