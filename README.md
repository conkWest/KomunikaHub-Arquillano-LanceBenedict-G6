# KomunikaHub – Community Broadcast & Incident Coordination Portal

Django + PostgreSQL (Supabase) web portal for barangay/HOA communities.
CSIT327 / IT317 – G6, Cebu Institute of Technology University.

## Standard features (PD1)
Registration (Resident self-registration only; staff accounts created via Django Admin), login/logout, role-based dashboards (Resident / Barangay Staff), user profile with photo.

## Core feature (PD2 & PD3 Hardening): Incident Ticketing and Resolution Workflow
Residents report community incidents; barangay staff triage and resolve them.

**Residents**
- File a ticket (title, category, zone, location, description, up to 3 photos)
- Track their own tickets with a timestamped status history and public staff remarks
- Edit a ticket or remove photos while it is Pending and unassigned

**Barangay staff**
- Dispatch panel with filters: status, urgency, zone, category, keyword
- Set urgency, assign or reassign a field team, post internal or public remarks
- Advance status one step at a time: Pending > In Progress > Resolved
  (a team is required to start; a resolution summary is required to resolve)

**Rules enforced** (SDD BR-09, BR-19 to BR-35): max 5 open tickets per resident, 20-char minimum
description, verified JPEG/PNG/WebP photos up to 5 MB (max 3), unique ticket number `KH-YYYY-NNNNN`,
forward-only status, one active team per ticket, immutable audit log, closed tickets locked,
residents see only their own tickets and only public remarks, staff accounts cannot be self-registered.

## Setup
1. `git clone <repo-url> && cd <repo>`
2. `python -m venv .venv` and activate it
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and fill in your Supabase credentials (or leave `DB_HOST=` blank for local SQLite)
5. `python manage.py migrate`
6. `python manage.py seed_demo` (zones, categories, field teams, demo accounts)
7. `python manage.py createsuperuser`
8. `python manage.py runserver` then open http://127.0.0.1:8000/

## Running the Automated Tests
Run the full test suite with:
```bash
python manage.py test
```
Tests automatically run against an isolated in-memory SQLite database so they never modify your live Supabase database. You can also run:
```bash
python manage.py test --settings=komunikahub.test_settings
```

## Database Recovery (Supabase Paused or Recreated)
Free-tier Supabase projects pause after inactivity.
1. **Restore a paused project**: Open [supabase.com/dashboard](https://supabase.com/dashboard), select your project, click **Restore project**, and wait for the status to become **Active**.
2. **Recreate if deleted / past restore window**: Create a new Supabase project, click **Connect -> Session pooler** (port `5432`), and update only these variables in `.env`:
   - `DB_NAME` (usually `postgres`)
   - `DB_USER` (e.g., `postgres.<project-ref>`)
   - `DB_PASSWORD`
   - `DB_HOST` (e.g., `aws-0-<region>.pooler.supabase.com`)
   - `DB_PORT` (`5432`)
3. **Rebuild schema and seed reference data** on a fresh database:
   ```bash
   python manage.py migrate
   python manage.py seed_demo
   python manage.py createsuperuser
   ```
4. **Local fallback**: If Supabase is unavailable, set `DB_HOST=` (empty) in `.env` and `komunikahub/settings.py` automatically falls back to local `db.sqlite3`. Restore `DB_HOST` to switch back to PostgreSQL.

## Demo accounts (password `Komunika#2026`)
| Role | Username |
|---|---|
| Barangay Staff | `staff_demo` |
| Resident | `resident_demo`, `resident_demo2` |

## Branching
`main` (stable) <- `develop` <- `fix/*`, `hardening/*`, `test/*`, `feature/*` via Pull Requests.
