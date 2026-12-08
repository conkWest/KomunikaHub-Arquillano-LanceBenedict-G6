# KomunikaHub Design System

## Identity & Context
- **Product:** KomunikaHub (Community Broadcast & Incident Coordination Portal), built for barangay and HOA communities.
- **Users:** Residents (frequently on entry-level phones over mobile data, sometimes outdoors) and barangay staff triaging incident tickets on desktop or tablet.
- **Tone:** Official, calm, trustworthy, plain language. Clear hierarchy over visual flair.
- **Dial:** `ENERGY 1 / RHYTHM 2 / MOTION 1`
  - **ENERGY 1 (Calm):** Public-service authority, flat surfaces, restrained color, high legibility.
  - **RHYTHM 2 (Consistent with intentional breaks):** Summary strips, two-column working layouts, and full-width tables/forms vary by screen job rather than repeating identical card grids.
  - **MOTION 1 (Hover and focus states only):** No decorative loops, pulses, or entrance animations. All transitions respect `prefers-reduced-motion: reduce`.
- **Identity Motif:** Deep civic slate-navy top bar underlined by a 3px warm civic brass rule (`#F4C467`), paired with crisp tabular numerals (`font-variant-numeric: tabular-nums`) on ticket codes (`KH-YYYY-NNNNN`), counts, and timestamps.

## Palette & Verified Contrast (WCAG AA)
All pairings were verified with `.agents/skills/antislop-human/contrast-check.py` (normal text >= 4.5:1, non-text UI boundaries >= 3.0:1).

### Core Palette (2 core colors + 1 accent + neutrals)
| Token | Hex | Role | Verified Contrast |
|---|---|---|---|
| `--kh-navy` | `#1B365D` | Core 1: navbar, primary headings, primary CTA buttons, links | `#FFFFFF` on `#1B365D` = 12.12:1 (PASS) |
| `--kh-navy-hover` | `#132744` | Hover/active state for primary buttons and links | `#FFFFFF` on `#132744` = 14.99:1 (PASS) |
| `--kh-brass` | `#F4C467` | Single deliberate accent: 3px civic header bar, active nav underline, logout highlight on navy | `#F4C467` on `#1B365D` = 7.47:1 (PASS) |
| `--kh-canvas` | `#F5F3EE` | Core 2 (warm stone neutral): page background, reduces glare on phones | `#1C232B` on `#F5F3EE` = 14.30:1 (PASS) |
| `--kh-surface` | `#FFFFFF` | Card, table, and form container background | `#1C232B` on `#FFFFFF` = 15.85:1 (PASS) |
| `--kh-surface-subtle` | `#ECEAE3` | Table headers and secondary list headers | `#1C232B` on `#ECEAE3` > 12:1 (PASS) |
| `--kh-ink` | `#1C232B` | Primary body copy and headings | 15.85:1 on card, 14.30:1 on canvas |
| `--kh-muted` | `#4F5863` | Secondary metadata, helper text, timestamps | 7.22:1 on card, 6.51:1 on canvas |
| `--kh-border` | `#D3CFC5` | Card and table hairline dividers | Subtle structural edge |
| `--kh-input-border` | `#76736A` | Form control borders (meets WCAG 1.4.11 >= 3:1) | `#76736A` on `#FFFFFF` = 4.74:1 (PASS) |

### Semantic Status, Urgency & Action Tokens
Every status and urgency badge pairs color with an explicit text label (never color-only).

| Meaning | Background | Text | Border | Verified Contrast |
|---|---|---|---|---|
| Status: Pending | `#EFECE4` | `#433F38` | `#B8B0A0` | 8.86:1 (PASS) |
| Status: In Progress | `#E1ECF7` | `#16426B` | `#9BBCE0` | 8.66:1 (PASS) |
| Status: Resolved | `#E2F1E8` | `#145334` | `#8EC7A6` | 7.76:1 (PASS) |
| Urgency: Low | `#F1F2F4` | `#3E4650` | `#C5CBD3` | 8.53:1 (PASS) |
| Urgency: Medium | `#E3F0F5` | `#134E63` | `#96C3D4` | 7.86:1 (PASS) |
| Urgency: High | `#FCECD2` | `#7C3A00` | `#E2AA5A` | 7.34:1 (PASS) |
| Urgency: Critical / Danger | `#B91C1C` | `#FFFFFF` | `#991B1B` | 6.47:1 (PASS) |
| Action: Success / Resolve | `#145334` | `#FFFFFF` | `#0F3F27` | 9.06:1 (PASS) |
| Remark: Public | `#E3F0F5` | `#134E63` | `#96C3D4` | 7.86:1 (PASS) |
| Remark: Internal | `#2D3748` | `#FFFFFF` | `#1A202C` | 11.99:1 (PASS) |
| Error text on card | `#FFFFFF` | `#B91C1C` | N/A | 6.47:1 (PASS) |

## Typography
- **Font family:** `"Segoe UI", -apple-system, BlinkMacSystemFont, "Noto Sans", Roboto, Arial, sans-serif`. Chosen so pages paint immediately on entry-level phones without waiting for external webfont downloads while staying crisp at 14px to 16px.
- **Fluid scale:**
  - Page `h1`: `clamp(1.375rem, 1.15rem + 0.9vw, 1.75rem)`, weight `700`, line-height `1.25`.
  - Section/card `h2`: `clamp(1.0625rem, 1rem + 0.3vw, 1.25rem)`, weight `600`, line-height `1.3`.
  - Body text: `1rem` (`16px`), line-height `1.5`.
  - Secondary / helper text: `0.875rem` (`14px`), line-height `1.45`.
- **Tabular numerals:** Applied to ticket codes (`KH-2026-00001`), dashboard counters, and date columns so numbers align vertically.

## Spacing, Radii & Elevation
- **Spacing scale:** `--kh-space-1: 0.25rem`, `--kh-space-2: 0.5rem`, `--kh-space-3: 1rem`, `--kh-space-4: 1.5rem`, `--kh-space-5: 2rem`. Tighter container padding on phones (`0.875rem`), standard breathing room on desktop (`1.5rem`).
- **Radius scale (no uniform pill-everything):**
  - `--kh-radius-sm: 4px` (badges, form inputs, table action buttons)
  - `--kh-radius-md: 6px` (primary buttons, alerts, filter bar)
  - `--kh-radius-lg: 8px` (cards, auth panels)
- **Elevation (selective shadows):**
  - Standard cards and tables sit flat with a `1px solid var(--kh-border)` edge so the page stays calm.
  - Subtle elevation (`0 2px 8px rgba(27, 54, 93, 0.08)`) is used only on the navbar and centered auth/error focal cards.

## Responsive Reflow (Three States, Not Two)
1. **Phone (`360px` to `575px`):**
   - Navbar collapses into a labeled `"Menu"` toggle button (`>= 44px` tap target) with `aria-controls` and `aria-expanded`.
   - Page header stacks title above primary action button (full-width CTA on narrow screens).
   - Dashboard KPI strip uses a 2x2 grid with compact padding; detail and dashboard sections stack cleanly in one column.
   - Filter bar stacks inputs 1 per row (`col-12`) with full-width Filter/Reset buttons (`min-height: 44px`).
   - Tables stay inside `.table-responsive` with non-wrapping ticket numbers and zero page-level horizontal overflow.
2. **Tablet (`576px` to `991px`):**
   - Filter bar reflows into a 2-to-3 column grid (`col-sm-6 col-md-4`).
   - Dashboard KPI strip displays 4 columns across (`col-sm-3`) when space allows, while secondary panels stack cleanly below the primary list without stretching single-column forms across the entire viewport.
   - Auth and profile forms stay centered at a readable measure (`max-width: 540px` / `640px`).
3. **Desktop (`992px+`):**
   - Full horizontal navbar with active page indicator.
   - Two-column asymmetric working views (`col-lg-7` primary record / `col-lg-5` staff action rail or status timeline).
   - Full-width Dispatch Panel table with all columns visible at once.

## Accessibility & Interaction Rules
- Visible skip link (`Skip to main content`) as the first focusable element in `base.html`.
- Landmarks on every page: `<header>` with `<nav>`, `<main id="main-content">`, and compact `<footer>`.
- Exactly one `<h1>` per page with no skipped heading levels (`h1` -> `h2` -> `h3`).
- Every form control has a visible `<label for="...">`, `min-height: 44px` touch target on mobile, clear `:focus-visible` outline (`3px solid #1B365D` with `2px` offset, or `#F4C467` on navy), and explicit text error messages paired with `aria-invalid="true"`.
- Base CSS sets `cursor: pointer` on all enabled interactive elements and `cursor: not-allowed` on disabled controls.
- Every image specifies dimensions (`width`/`height` or `aspect-ratio`) and meaningful `alt` text.

## Decision Reasons (R-31)
- **Color:** Deep civic slate-navy and warm stone paper communicate official barangay authority while reducing eye strain outdoors on entry-level screens.
- **Accent:** Warm brass (`#F4C467`) appears only in the civic header rule and active nav indicator so it signals location without competing with status badges.
- **Typography:** Native system sans avoids webfont download stalls on slow mobile networks; tabular numerals keep ticket codes and counts aligned.
- **Layout:** Asymmetric `7/5` splits put the primary ticket record or pending queue first and keep staff controls or audit timelines secondary.
- **Cards:** Flat bordered containers group distinct ticket sections and staff actions without making the whole page float.
- **Badges:** Tinted backgrounds with high-contrast text and crisp borders keep tables scannable, while solid crimson reserves maximum urgency for Critical tickets.
