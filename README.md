# KomunikaHub - Community Broadcast & Incident Coordination Portal

Django + PostgreSQL (Supabase) web portal for barangay and HOA communities.
CSIT327 / IT317 - G6, Cebu Institute of Technology University.

## Deployment
- **Live Deployment Link:** *(update with your Render URL, e.g. `https://komunikahub.onrender.com`, once provisioned)*
- **GitHub Repository:** https://github.com/conkWest/KomunikaHub-Arquillano-LanceBenedict-G6
- **Hosting:** Render (Web Service deployed from `main` using `gunicorn` and WhiteNoise)
- **Database:** Supabase PostgreSQL (Session Pooler, port `5432`, SSL required)
- **Media Storage:** Supabase Storage (S3-compatible bucket via `django-storages` + `boto3`)

## Test Accounts (Password: `Komunika#2026`)
| Role | Username | Purpose |
|---|---|---|
| Barangay Staff | `staff_demo` | Triage tickets, set urgency, assign field teams, advance status, post remarks |
| Resident | `resident_demo` | File tickets with photos, track status history, view public remarks (seeded with sample tickets) |
| Resident | `resident_demo2` | Secondary resident account for isolation and multi-user testing |

## Standard Features (PD1)
Registration (Resident self-registration only; staff accounts created via Django Admin), login/logout, role-based dashboards (Resident / Barangay Staff), and user profile with photo upload.

## Core Feature (PD2 & PD3 Hardening): Incident Ticketing & Resolution Workflow
Residents report community incidents; barangay staff triage and resolve them.

**Residents**
- File a ticket (title, category, zone, location, description, up to 3 photos)
- Track their own tickets with a timestamped status history and public staff remarks
- Edit a ticket or remove photos while it is Pending and unassigned

**Barangay Staff**
- Dispatch panel with filters: keyword, status, urgency, zone, category
- Set urgency, assign or reassign a field team, post internal or public remarks
- Advance status one step at a time: Pending -> In Progress -> Resolved (a team is required to start; a resolution summary is required to resolve)

**Rules Enforced** (SDD BR-09, BR-19 to BR-35): max 5 open tickets per resident, 20-char minimum description, verified JPEG/PNG/WebP photos up to 5 MB (max 3), unique ticket number `KH-YYYY-NNNNN`, forward-only status, one active team per ticket, immutable audit log, closed tickets locked, residents see only their own tickets and only public remarks, staff accounts cannot be self-registered.

## Local Setup
1. `git clone https://github.com/conkWest/KomunikaHub-Arquillano-LanceBenedict-G6.git && cd KomunikaHub-Arquillano-LanceBenedict-G6`
2. `python -m venv .venv` and activate it
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and fill in your Supabase credentials (or leave `DB_HOST=` blank for local SQLite)
5. `python manage.py migrate`
6. `python manage.py seed_demo` (zones, categories, field teams, demo accounts, and sample tickets)
7. `python manage.py createsuperuser`
8. `python manage.py runserver` then open http://127.0.0.1:8000/

## Running the Automated Tests
```bash
python manage.py test
```
Tests run against an isolated in-memory SQLite database so they never modify your live Supabase database.

## Deployment Steps (Render + Supabase)
1. **Prepare Supabase Database (Session Pooler)**:
   - Open your Supabase project -> **Connect -> Session pooler** (port `5432`).
   - Note `DB_HOST`, `DB_USER` (`postgres.<project-ref>`), `DB_PASSWORD`, `DB_NAME` (`postgres`), and `DB_PORT` (`5432`).
2. **Prepare Supabase Storage (Persistent Media Uploads)**:
   - In Supabase -> **Storage**, create a public bucket named `komunikahub-media`.
   - Under **Storage -> Settings -> S3 Access Keys**, generate an Access Key ID and Secret Access Key, and note the S3 Endpoint URL (`https://<project-ref>.storage.supabase.co/storage/v1/s3`) and Region.
3. **Create the Render Web Service**:
   - In [dashboard.render.com](https://dashboard.render.com), click **New -> Web Service** (or **New -> Blueprint** using `render.yaml`).
   - Connect this GitHub repository and select branch **`main`**.
   - **Build Command:** `./build.sh` (installs dependencies, runs `collectstatic --noinput`, runs `migrate --noinput`, and runs `seed_demo`).
   - **Start Command:** `gunicorn komunikahub.wsgi:application --bind 0.0.0.0:$PORT --workers 2`
   - Set environment variables in Render (never commit secrets):
     - `PYTHON_VERSION=3.13.3`
     - `DEBUG=False`
     - `SECRET_KEY=<long-random-50+-char-string>`
     - `ALLOWED_HOSTS=<your-service>.onrender.com`
     - `CSRF_TRUSTED_ORIGINS=https://<your-service>.onrender.com`
     - `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`
     - `AWS_STORAGE_BUCKET_NAME`, `AWS_S3_ENDPOINT_URL`, `AWS_S3_REGION_NAME`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_S3_CUSTOM_DOMAIN`
4. **Create First Superuser & Verify Live Site**:
   - In Render Shell (or locally pointed at Supabase), run `python manage.py createsuperuser`.
   - Open your Render HTTPS URL in an incognito window: verify `/nonexistent-page/` renders the custom 404 page, register a resident, log in as `resident_demo` and `staff_demo`, submit a ticket with a photo, and advance its status.

## Database Keep-Alive & Recovery (Supabase Free Tier)
Free-tier Supabase projects pause after 7 days of inactivity, and Render free web services sleep after 15 minutes of inactivity.
- **Before demos / grading:** Open the Render URL and sign in at least once a few days prior (or weekly) so both Render wakes up and Supabase records activity. Expect the first load after sleep to take 30 to 60 seconds.
- **Restore a paused Supabase project:** Open [supabase.com/dashboard](https://supabase.com/dashboard), select your project, click **Restore project**, and wait until status is **Active**.
- **Recreate if deleted / past restore window:** Create a new Supabase project, update the `DB_*` (and `AWS_*` if using Storage) environment variables in Render and `.env`, then redeploy (Render's `./build.sh` automatically runs `migrate` and `seed_demo`) and run `python manage.py createsuperuser`.
- **Local fallback:** Leave `DB_HOST=` blank in `.env` to use local `db.sqlite3`.

## Branching
`main` (stable, deployed on Render) <- `develop` <- `feature/*`, `deploy/*`, `fix/*`, `hardening/*`, `test/*` via Pull Requests.
