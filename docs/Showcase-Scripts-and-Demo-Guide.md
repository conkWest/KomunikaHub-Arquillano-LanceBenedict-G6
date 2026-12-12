# KomunikaHub Final Showcase Scripts & Demo Runbooks

Use this guide to record all three required videos cleanly without missing a single rubric item.

**Pre-Recording Checklist (All 3 Videos):**
- Resolution at least **720p** (1080p recommended), clear microphone audio.
- Wake the live Render site 1 minute before recording by opening `https://komunikahub-arquillano-lancebenedict-g6.onrender.com` so there is no cold-start delay.
- **Security rule:** NEVER open `.env`, never show `SECRET_KEY`, database passwords, or S3 keys on screen. Keep `.env` closed in VS Code before hitting Record.
- Exact filenames to upload:
  1. `KomunikaHub-Arquillano-LanceBenedict-G6-Presentation.mp4`
  2. `KomunikaHub-Arquillano-LanceBenedict-G6-Demo-User.mp4`
  3. `KomunikaHub-Arquillano-LanceBenedict-G6-Demo-Code.mp4`
- Set Google Drive / OneDrive / YouTube Unlisted sharing to **"Anyone with the link can VIEW."**

---

## Part 2: Final Project Video Presentation (5 to 7 minutes)
**Setup:** Open `docs/KomunikaHub-Arquillano-LanceBenedict-G6-PitchDeck.pdf` full-screen with your webcam Picture-in-Picture visible for the **entire** video.

- **Slide 1 - Title (0:00 - 0:25):**
  "Good day. I am Lance Benedict Arquillano from IT317 G6, and this is KomunikaHub, a Community Broadcast and Incident Coordination Portal deployed live on Render at `komunikahub-arquillano-lancebenedict-g6.onrender.com`."
- **Slide 2 - The Problem (0:25 - 1:05):**
  Explain who faces the problem (barangay/HOA residents on entry-level phones and barangay dispatch staff) and why paper logbooks and group chats fail (no ticket tracking numbers, lost reports, no photo evidence, no accountability).
- **Slide 3 - Solution & Roles (1:05 - 1:50):**
  Walk through Resident vs. Barangay Staff roles. Emphasize that public registration always enforces `role='resident'` server-side and residents can only see their own tickets.
- **Slide 4 - Core Feature (1:50 - 2:45):**
  Explain the 3-stage Incident Ticketing & Resolution Workflow (`Pending -> In Progress -> Resolved`) and why it is the core of KomunikaHub: max 5 open tickets per resident, Pillow-verified photos up to 5 MB, forward-only status transitions, team required before starting, resolution summary required to resolve, and closed tickets locked.
- **Slides 5 & 6 - ERD & Data Design (2:45 - 4:30) *(Spend extra time here!)*:**
  - Point to **IncidentTicket** in the center of the ERD and explain how it connects to **CustomUser** (reporter), **Zone**, and **IncidentCategory** (`1 : 0..*`).
  - Point to the 4 child workflow tables: **TicketAttachment** (`1 : 0..3` photos), **TicketAssignment** (linking **FieldTeam** and staff `assigned_by`, with a partial `UniqueConstraint` where `released_at IS NULL` so only one team is active at a time), **TicketStatusLog** (append-only immutable audit trail with a forward-only `CheckConstraint`), and **TicketRemark** (`Internal` vs `Public` visibility).
  - Explain **why** we designed it this way: every FK uses `ON DELETE PROTECT` and reference tables use `is_active` soft deactivation so historical community records and audit logs can never be accidentally wiped.
- **Slides 7 & 8 - Information Flow & Tech Stack (4:30 - 5:20):**
  Trace Input -> Processing (thin views + `@transaction.atomic` service layer) -> Stored Records (Supabase PostgreSQL Session Pooler + Supabase Storage S3) -> Outputs (Dashboards & Dispatch Panel). Mention Django 6.1.3, Gunicorn, WhiteNoise, Render HTTPS, and WCAG AA civic CSS.
- **Slides 9 & 10 - Deployed Screenshots (5:20 - 5:50):**
  Briefly highlight the live Resident Dashboard, Ticket Detail with Supabase S3 photo, Staff Dashboard, and Dispatch Panel.
- **Slides 11 & 12 - Challenges, Lessons & Future Work (5:50 - 6:35):**
  Mention solving Render IPv4 vs Supabase IPv6 via Session Pooler, persistent media via Supabase Storage S3, fixing mobile Back-button `ERR_CACHE_MISS` with Post-Redirect-Get, and future roadmap (Community Announcements, SMS/email alerts, GIS map pinning). Thank the viewers.

---

## Part 3.1: User-Level Demo Runbook (5 to 8 minutes)
**Setup:** Open an incognito/clean browser window pointing to **`https://komunikahub-arquillano-lancebenedict-g6.onrender.com`** (make sure the address bar is visible throughout!). Keep one valid JPG/PNG image (< 5 MB) and one fake `.txt` file ready on your desktop.

1. **Custom 404 & Sign In (0:00 - 0:45):**
   - Visit `https://komunikahub-arquillano-lancebenedict-g6.onrender.com/invalid-page/` to show the custom 404 page (`DEBUG=False`).
   - Click **Go to Sign In**, log in as **`resident_demo`** (`Komunika#2026`).
2. **Resident Dashboard & Create with Validation Error (0:45 - 2:30):**
   - Show the Resident Dashboard (live counts, recent tickets, public updates).
   - Click **Report an Incident**.
   - **Validation Error Demo:** Enter a 5-character description (e.g. `"short"`) and click **Submit ticket**. Point out the clear validation error (`The description must be at least 20 characters long.`).
   - Fill in valid details (Title, Category, Zone, Location, 20+ char description) and attach your real PNG/JPG photo -> click **Submit ticket**.
   - **Read:** Show the created ticket detail page (`KH-2026-NNNNN`), the uploaded photo loaded from Supabase Storage, status `Pending`, and the initial Status History log.
3. **Resident Update & Delete Photo (2:30 - 3:30):**
   - Click **Edit ticket** (allowed because it is still Pending and unassigned).
   - Update the title/location and click **Save changes** (Update).
   - Click **Edit ticket** again -> click **Remove** on the photo -> confirm (Delete photo), then re-upload or return to detail.
4. **Blocked Access Attempt (3:30 - 4:15):**
   - While still logged in as `resident_demo`, type `/tickets/dispatch/` in the URL bar -> show the custom **403 Access Denied** page (wrong role blocked).
   - Also visit `/tickets/4/` (a ticket belonging to `resident_demo2`) -> show **404 Page Not Found** (cross-user record isolation).
   - Click **Sign out** (POST-only logout).
5. **Barangay Staff Dispatch Workflow (4:15 - 7:00):**
   - Log in as **`staff_demo`** (`Komunika#2026`).
   - Show **Staff Dashboard** (total counts, newest pending tickets, open by urgency, busiest zones).
   - Open **Dispatch Panel**, test a filter (e.g. Status = `Pending` or Zone = `Z-01`), then click **Manage** on the ticket you just created.
   - **Set Urgency:** Change urgency to `High` -> click **Set urgency**.
   - **Validation Guard (optional bonus):** Click **Move to In Progress** before assigning a team -> show error (`Assign an active field team before moving the ticket to In Progress.`).
   - **Assign Team:** Select a field team (e.g. `Electrical Response Team`) -> click **Assign**.
   - **Advance to In Progress:** Add a status note -> click **Move to In Progress**. Show updated badge and Status History audit entry.
   - **Remarks (Create & Delete):** Post a `Public` remark (visible to resident) and an `Internal` remark, then click **Delete** on the Internal remark to show remark deletion.
   - **Resolve & Lock:** Enter a Resolution summary -> click **Move to Resolved**. Show that the ticket is now locked (`This ticket is Resolved and closed...`).
6. **Resident Final Check (7:00 - 7:30):**
   - Sign out, sign back in as `resident_demo`, open the ticket, and show the `Resolved` badge, Resolution summary, Public staff remark, and full Status History timeline.

---

## Part 3.2: Code-Level Demo Runbook (8 to 12 minutes)
**Setup:** Open VS Code (increase font size: `Ctrl + +` so code is easy to read at 720p) and open your Supabase Dashboard -> **Table Editor** & **SQL Editor** in a browser tab. **Make sure `.env` is closed!**

**Chosen Action to Trace End-to-End:** **Resident Creating an Incident Ticket (`POST /tickets/new/`)**

1. **Template Layer (0:00 - 1:30):**
   - Open `templates/tickets/ticket_form.html` and `templates/tickets/_field.html`.
   - Point out `<form method="post" enctype="multipart/form-data" novalidate>`, `{% csrf_token %}`, and how each field renders with its `<label for>` and `.kh-field-error` alert.
2. **URL Routing & View Layer (1:30 - 3:30):**
   - Open `komunikahub/urls.py` (line 18: `path('tickets/', include('tickets.urls'))`) and `tickets/urls.py` (line 8: `path('new/', views.ticket_create, name='ticket_create')`).
   - Open `tickets/permissions.py` (`@resident_required` wrapping `@login_required`, raising `PermissionDenied` -> HTTP 403 for non-residents).
   - Open `tickets/views.py` (`ticket_create`, lines 50-65): show how it binds `TicketForm`, validates `form.is_valid()`, delegates business logic to `services.create_ticket(...)`, catches `ValidationError`, and redirects to `ticket_detail` (PRG).
   - Briefly show `tickets/forms.py` (`TicketForm.clean_photos`, `clean_title`, `clean_description`): Pillow binary verification (`Image.open(f)` + `img.verify()`) and min-length checks.
3. **Service Layer & Atomic Transaction (3:30 - 5:15):**
   - Open `tickets/services.py` (`create_ticket`, lines 46-65):
     - `@transaction.atomic` ensures ticket creation, `ticket_no` generation (`KH-YYYY-NNNNN`), initial `TicketStatusLog`, and `TicketAttachment` rows all commit together or roll back cleanly.
     - Enforces BR-19 (`is_resident`), BR-21 (`open_ticket_count(reporter) >= 5`), BR-22 (`KH-YYYY-NNNNN`), BR-31 (initial `Pending` log), and BR-23 (`add_photos`).
4. **Model Layer & Database Constraints (5:15 - 7:15):**
   - Open `tickets/models.py`:
     - Show `IncidentTicket` fields, `MinLengthValidator`, `on_delete=models.PROTECT` FKs, `CheckConstraint`s (`ticket_status_valid`, `ticket_urgency_valid`, `ticket_resolved_needs_summary`), and `indexes`.
     - Show `TicketAttachment` (`attachment_mime_valid`, `attachment_size_valid`), `TicketAssignment` (partial `UniqueConstraint` for one active team), and `TicketStatusLog` (`status_log_forward_only` + immutable `save()`/`delete()`).
5. **Live Database BEFORE & AFTER + ORM-to-SQL Explanation (7:15 - 11:00):**
   - In Supabase **SQL Editor**, run the **BEFORE** query:
     ```sql
     SELECT id, ticket_no, title, status, urgency, reporter_id, zone_id, category_id, created_at
     FROM tickets_incidentticket
     ORDER BY id DESC LIMIT 5;
     ```
     And show `tickets_ticketstatuslog` and `tickets_ticketattachment` row counts.
   - Switch to the live Render app (`https://komunikahub-arquillano-lancebenedict-g6.onrender.com/tickets/new/`), submit 1 new ticket with a photo as `resident_demo`.
   - Return to Supabase **SQL Editor** and re-run the **AFTER** query, plus show the joined record:
     ```sql
     SELECT t.ticket_no, t.title, t.status, u.username AS reporter, z.code AS zone, c.name AS category
     FROM tickets_incidentticket t
     JOIN accounts_customuser u ON t.reporter_id = u.id
     JOIN tickets_zone z ON t.zone_id = z.id
     JOIN tickets_incidentcategory c ON t.category_id = c.id
     ORDER BY t.id DESC LIMIT 3;
     ```
   - Explain the exact **ORM -> SQL mapping** that ran during `create_ticket` and `my_tickets`:
     - `open_ticket_count`: `IncidentTicket.objects.filter(reporter=user).exclude(status='Resolved').count()` -> `SELECT COUNT(*) FROM tickets_incidentticket WHERE reporter_id = %s AND NOT (status = 'Resolved');`
     - `ticket.save()` -> `INSERT INTO tickets_incidentticket (...) VALUES (...) RETURNING id;` followed by `UPDATE tickets_incidentticket SET ticket_no = 'KH-2026-0000X' WHERE id = %s;`
     - `TicketStatusLog.objects.create(...)` -> `INSERT INTO tickets_ticketstatuslog (ticket_id, changed_by_id, old_status, new_status, remarks, changed_at) VALUES (...);`
     - `IncidentTicket.objects.filter(reporter=request.user).select_related('category', 'zone')` -> `SELECT ... FROM tickets_incidentticket INNER JOIN tickets_incidentcategory ... INNER JOIN tickets_zone ... WHERE reporter_id = %s ORDER BY created_at DESC;`
   - Conclude by summarizing how PK/FK `PROTECT`, `UNIQUE`, partial `UniqueConstraint`, and `CHECK` constraints keep the PostgreSQL data consistent even if someone bypassed the UI.
