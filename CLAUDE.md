# saunainstall.com — static site

## What this folder is
A static marketing + flow prototype for saunainstall.com, a marketplace connecting sauna owners with installation contractors. Deployed to Vercel as plain static files (no build step).

## Files
- `index.html` — homepage (served at `/`)
- `list-project.html` — sauna owner flow (served at `/list-project`): project details → name + email (no account) → check your email → emailed link opens proposals → create account to hire; owner login (`#login`) → owner dashboard with proposals
- `contractors.html` — contractor flow (served at `/contractors`): pricing ($24.99/mo, first month free, unlimited bids) → sign-up → find projects by zip/city → payment (Stripe Checkout) → bid on project → contractor login (`#login`) → dashboard
- `privacy.html`, `terms.html` — Privacy Policy and Terms of Service for Sauna Install LLC (served at `/privacy` and `/terms`). Plain static pages (not design-tool bundles); keep in sync with the Google Docs drafts in the saunainstall-site Drive folder.
- `team.html` — staff page (served at `/team`, not linked anywhere on the site, noindex) for held job payments: release, hold, cancel & refund. Only emails in the Supabase table `private.admin_emails` (info@saunainstall.com) can use it.
- `projects.html` — public list of open projects (served at `/projects`): sauna type, city/state/ZIP, install date and bid count only, filterable by ZIP/state, install date and sauna type. No login needed; contractors sign up to bid. Data from the Supabase function `public_projects()`.
- `resources.html` — Resources section (served at `/resources`, linked in every header): cards for each guide.
- `resources/*.html` — the guides (served at `/resources/<slug>`), plain static pages with sources listed at the end. For a new guide, copy one of these, then add a card on `resources.html` and a line in `sitemap.xml`. The three homepage Resources cards link to guides through `RESOURCES` in `tools/wire-below.py`.
- `credentials.html` — contractor page (served at `/credentials`, noindex, linked from the contractor dashboard) to upload optional license, insurance and bond documents for verified badges. Files go to the private Supabase storage bucket `credentials` (`<user id>/<kind>-<time>.<ext>`); rows in `public.contractor_credentials` (status pending → approved/rejected). Staff review them on `/team` (Contractor credentials section). Approved, unexpired credentials show as Licensed / Insured / Bonded badges on proposals in the owner dashboard (`public.contractor_badges()`).
- `reset-password.html` — password reset (served at `/reset-password`, noindex): asks for an email and sends a Supabase recovery link; the link opens this page to choose a new password. `?for=contractor|owner|admin` sets where "Log in" goes. `js/si.js` forwards recovery links that land on other pages here.
- `robots.txt`, `sitemap.xml` — search engine files (keep the sitemap in step with public pages).
- `support.html` — customer support page (served at `/support`); its URL is the customer support URL given to Stripe.
- `images/` — site photos. Must be deployed; the homepage "What we install" cards load from `/images/`.
- Stock photo credits: `images/resources-empty-backyard.jpg` is by Giorgio Trovato, Unsplash License (https://unsplash.com/photos/a-grassy-yard-with-a-fence-and-a-house-in-the-background-xink7jYt7hQ). Copyright-free stock is fine; never use AI-made images.
- `favicon.ico`, `favicon.svg`, `apple-touch-icon.png`, `icon-192.png`, `icon-512.png`, `site.webmanifest` — site icons (the diamond logo). Every page's `<head>` links them; after a design-tool re-export, re-add the icon `<link>` tags (browsers still fall back to `/favicon.ico`).
- `vercel.json` — enables clean URLs (`/contractors` instead of `/contractors.html`)
- `design-source/` — the editable design files these pages were compiled from. Reference only; do NOT deploy this folder.

The three root `.html` files are self-contained bundles (fonts, scripts, markup inlined). Do not hand-edit them for large changes; new versions come from the design tool as full-file replacements. Small text fixes directly in these files are fine.

## Publishing (Vercel, no GitHub)
1. Ensure the Vercel CLI is installed: `npm install -g vercel` (requires Node.js).
2. From this folder, run `vercel login` once if not authenticated.
3. Deploy: `vercel --prod`
   - First run: link to the existing project for saunainstall.com (or create it). Framework: Other. No build command. Output directory: `.` (root).
   - Exclude `design-source/` from deploys — see `.vercelignore`.
4. Domain: in the Vercel dashboard → Project → Settings → Domains, add `saunainstall.com` and `www.saunainstall.com`, then add the DNS records Vercel shows at the domain registrar.

## Publishing (GitHub + Vercel, optional)
If the user prefers Git-based deploys: initialize git here, push to the GitHub repo `saunainstall.com`, and import that repo in Vercel. Every push then redeploys automatically.

## Updating the site
The user will download a new version of the three `.html` files from the design tool. To update:
1. Replace `index.html`, `list-project.html`, `contractors.html` (and `design-source/` if provided) with the new files.
2. Run `vercel --prod` (or commit + push if using GitHub).

## Backend (Supabase + Stripe)
- `js/si.js` — dependency-free connector loaded by `index.html`, `contractors.html` and `list-project.html` (exposes `window.SI`; while someone is logged in it swaps the header's log-in links for "My proposals" / "My bids" plus a small "Log out"): accounts, projects, bids, reviews (Supabase project "Saunainstall Project", ref `knpxvuicsjlhruqpdmzy`) and membership checkout / billing portal (Supabase edge functions `create-checkout`, `billing-portal`, `stripe-webhook`).
- Database access is enforced by row-level security in Supabase; Stripe and Resend keys live in Supabase Vault, never in this repo.
- **After replacing `contractors.html` or `list-project.html` with a new design-tool export, re-apply the wiring** (otherwise forms go back to demo-only):
  ```
  python3 tools/unpack.py contractors.html /tmp/c.tpl.html && python3 tools/wire-backend.py contractors /tmp/c.tpl.html /tmp/c.new.html && python3 tools/repack.py contractors.html /tmp/c.new.html
  python3 tools/unpack.py index.html /tmp/i.tpl.html && python3 tools/wire-backend.py index /tmp/i.tpl.html /tmp/i.new.html && python3 tools/repack.py index.html /tmp/i.new.html
  python3 tools/unpack.py list-project.html /tmp/h.tpl.html && python3 tools/wire-backend.py homeowner /tmp/h.tpl.html /tmp/h.new.html && python3 tools/repack.py list-project.html /tmp/h.new.html
  ```
  Then apply the job-payment wiring on top (same unpack → wire → repack pattern, using the files wire-backend produced):
  ```
  python3 tools/wire-payments.py contractors /tmp/c.new.html /tmp/c.pay.html && python3 tools/repack.py contractors.html /tmp/c.pay.html
  python3 tools/wire-payments.py homeowner /tmp/h.new.html /tmp/h.pay.html && python3 tools/repack.py list-project.html /tmp/h.pay.html
  python3 tools/wire-payments.py index /tmp/i.new.html /tmp/i.pay.html && python3 tools/repack.py index.html /tmp/i.pay.html
  ```
  Then the site-wide changes (no eyebrows, no arrows in calls to action, blank form fields, Resources in the header, links to /projects, homeowner multi-project dashboard):
  ```
  python3 tools/wire-site.py contractors /tmp/c.pay.html /tmp/c.site.html && python3 tools/repack.py contractors.html /tmp/c.site.html
  python3 tools/wire-site.py homeowner /tmp/h.pay.html /tmp/h.site.html && python3 tools/repack.py list-project.html /tmp/h.site.html
  python3 tools/wire-site.py index /tmp/i.pay.html /tmp/i.site.html && python3 tools/repack.py index.html /tmp/i.site.html
  ```
  Then the forgot-password links and the page titles / share tags:
  ```
  python3 tools/wire-auth.py contractors /tmp/c.site.html /tmp/c.auth.html && python3 tools/repack.py contractors.html /tmp/c.auth.html
  python3 tools/wire-auth.py homeowner /tmp/h.site.html /tmp/h.auth.html && python3 tools/repack.py list-project.html /tmp/h.auth.html
  python3 tools/unpack.py index.html /tmp/i.x.html && python3 tools/wire-home.py /tmp/i.x.html /tmp/i.home.html && python3 tools/repack.py index.html /tmp/i.home.html
  python3 tools/wire-seo.py index index.html && python3 tools/wire-seo.py contractors contractors.html && python3 tools/wire-seo.py homeowner list-project.html
  for p in index:index contractors:contractors homeowner:list-project; do k=${p%%:*}; f=${p#*:}; python3 tools/unpack.py $f.html /tmp/$k.t.html && python3 tools/wire-trust.py $k /tmp/$k.t.html /tmp/$k.u.html && python3 tools/repack.py $f.html /tmp/$k.u.html; done
  python3 tools/unpack.py index.html /tmp/i.p.html && python3 tools/wire-purchase.py index /tmp/i.p.html /tmp/i.q.html && python3 tools/repack.py index.html /tmp/i.q.html
  python3 tools/unpack.py list-project.html /tmp/h.p.html && python3 tools/wire-purchase.py homeowner /tmp/h.p.html /tmp/h.q.html && python3 tools/wire-stripe.py homeowner /tmp/h.q.html /tmp/h.r.html && python3 tools/repack.py list-project.html /tmp/h.r.html
  python3 tools/unpack.py contractors.html /tmp/c.p.html && python3 tools/wire-stripe.py contractors /tmp/c.p.html /tmp/c.q.html && python3 tools/repack.py contractors.html /tmp/c.q.html
  python3 tools/unpack.py index.html /tmp/i.h.html && python3 tools/wire-hero.py /tmp/i.h.html /tmp/i.k.html && python3 tools/repack.py index.html /tmp/i.k.html
  python3 tools/unpack.py list-project.html /tmp/h.b.html && python3 tools/wire-badges.py homeowner /tmp/h.b.html /tmp/h.c.html && python3 tools/repack.py list-project.html /tmp/h.c.html
  python3 tools/unpack.py contractors.html /tmp/c.b.html && python3 tools/wire-badges.py contractors /tmp/c.b.html /tmp/c.c.html && python3 tools/repack.py contractors.html /tmp/c.c.html
  for p in contractors:contractors homeowner:list-project; do k=${p%%:*}; f=${p#*:}; python3 tools/unpack.py $f.html /tmp/$k.l.html && python3 tools/wire-lake.py $k /tmp/$k.l.html /tmp/$k.m.html && python3 tools/repack.py $f.html /tmp/$k.m.html; done
  ```
  Then the homepage below the hero and the email-only owner listing:
  ```
  python3 tools/unpack.py index.html /tmp/i.w.html && python3 tools/wire-below.py /tmp/i.w.html /tmp/i.x2.html && python3 tools/repack.py index.html /tmp/i.x2.html
  python3 tools/unpack.py list-project.html /tmp/h.w.html && python3 tools/wire-guest.py /tmp/h.w.html /tmp/h.x2.html && python3 tools/repack.py list-project.html /tmp/h.x2.html
  python3 tools/unpack.py contractors.html /tmp/c.w.html && python3 tools/wire-pro.py /tmp/c.w.html /tmp/c.x2.html && python3 tools/repack.py contractors.html /tmp/c.x2.html
  ```
  Last, the brand colors (Lake palette, chosen Dec 2026), on every exported bundle:
  ```
  for f in index.html contractors.html list-project.html; do python3 tools/recolor.py lake $f $f.tmp && mv $f.tmp $f; done
  ```
  All these scripts report any edit that no longer matches the new design; fix those before publishing.
- Brand colors: the Lake palette (deep blue #1D4F7C, orange #F08A3C, ink #121A26, ground #F5F7FA), chosen to look distinct from Sun Valley Saunas. `tools/recolor.py lake in out` maps the design tool's original wood palette to it; new plain pages use the Lake colors directly. Icons (favicon, app icons) are Lake blue.
- `tools/wire-home.py`: homepage hero shows no rating or install-count stats; the brand row lists the brands our installers assemble (`BRANDS` in the script; text names until logo files are on hand).
- `tools/wire-trust.py`: tap-to-call (360) 797-9041 in every header (`PHONE_*` in the script; plain pages have it as `a.call`), no italic serif accents anywhere, and on the homepage the 100% Satisfaction Guarantee card (shield) on the hero photo plus the trust row (guarantee, payment held, licensed/insured/bonded).
- `tools/wire-purchase.py`: the homepage hero form asks "Have you purchased a sauna?" (Yes, it's here / Yes, on the way / Not yet) plus ZIP and opens `/list-project?zip=&purchased=`; the owner flow asks the same question at the top of the project step and saves it in `projects.sauna_purchased` (`here` | `on_the_way` | `not_yet`); "Not yet" owners can skip brand and model. The homepage's old pop-up quote form (demo only, saved nothing) is no longer opened.
- `tools/wire-hero.py`: homepage hero is design A "Lake Night" (chosen Dec 2026): navy hero with dotted texture and orange glow, install photo on a slanted edge, "Nationwide" on an orange highlight, the "Have you purchased a sauna?" card with icon answers, guarantee card on the photo, and a navy header on the homepage (CSS in `<style id="si-hero-a">`). On phones the photo moves below the form.
- `tools/wire-stripe.py`: "Secure payments by Stripe" badge, linked to stripe.com, only on the two payment steps (contractor membership checkout, homeowner "Pay" box). Stripe's mark terms allow its marks only where Stripe's services are used.
- Terms of Service Section 07 is the 100% Satisfaction Guarantee and Section 05 "Credentials and badges": contractors do NOT need a license, insurance or bond to join; those who send proof on /credentials get Licensed / Insured / Bonded badges after staff approve it on /team; keep the homepage guarantee card, trust row and FAQ in line with them.
- Site-wide look = the saunainstall design system "Lake Night" (Claude design system artifact https://claude.ai/artifact/Pdht2ZjukqUSXGDHVaQZSY): navy #0E2236 header and title bands with dot texture and glows, Hanken Grotesk 800 headlines, white cards with a 6px orange top edge, orange primary action with ink text. Plain pages get it from `python3 tools/wire-plain.py support.html privacy.html terms.html projects.html resources.html reset-password.html team.html` (`<style id="si-lake">`); the two flows from `tools/wire-lake.py` (navy header, orange primary buttons, orange card edges; the runtime renders inline colors as rgb(), so its selectors use rgb()). New plain pages: copy `credentials.html`'s structure.
- Design rules for new pages and edits: no italic accent words in headings, no eyebrow labels above headings, no arrows in buttons or links, no placeholder text in form fields.
- `tools/wire-below.py`: homepage below the hero (approved Dec 10, 2026): how it works, "Your money stays protected" band with the guarantee card, what we install (real photos), "Pick the right installer" (badges explained, example proposal), for installers, FAQ (`<details>`), final call to action, footer. CSS in `<style id="si-below">`. No made-up installers, reviews or stats.
- Email-only listing (`tools/wire-guest.py` + Supabase function `guest`, table `public.guest_listings`): owners list a project with name and email only (phone optional), no account. The project is saved with `owner_id` null and status `unconfirmed`; the email holds a secret link (`/list-project?p=<token>`) that confirms the email (status → `open`), and later opens the proposals. Hire or Edit from the link asks for a password: `guest` action `register` creates the account (email already proven) and takes over every confirmed guest listing with that email. Logging in also takes them over (`public.claim_guest_projects()`). The login page has "Email me my link" (`guest` action `links`). `notify` sends `guest_confirm` / `guest_links` and sends new-proposal emails for guest projects to the guest email with the link. The token is never returned to the browser that lists the project.
- `tools/wire-pro.py` (contractor flow): honest copy (no "every day" or "verified installers" claims; the install-date column is labelled Install date; "Membership active" instead of "Card verified") and the dashboard setting "Email me new projects" (`contractors.alert_scope`: areas | region (same first 3 ZIP digits) | state | all | off; default region), saved by `SI.saveAlertScope`.
- New-project alerts: trigger `projects_alert` (on a project becoming `open`, once per project via `public.project_alerts_sent`) calls `notify` type `project_alert`, which emails every installer matched by `public.alert_recipients()` (`private.project_alert_match`) through the Resend batch API. Members get "View & bid"; non-members get "Start my free month". Each email has a one-click unsubscribe link to `alerts-off.html` (`/alerts-off?t=<token>`, noindex) → `public.alerts_unsubscribe(token)`; tokens live in `public.alert_tokens` (not readable by browsers).
- `alerts-off.html` — one-click "turn off project alerts" page from the alert emails (served at `/alerts-off`, noindex).
- Homeowners can list many projects on one account (e.g. a spa with several saunas): the dashboard shows a project switcher when there is more than one, "List another project" starts a blank listing, and "Edit project details" updates the same project.

## Job payments (Stripe Connect)
- Homeowners pay the accepted bid price through saunainstall when they hire (bank account shown first as recommended, or card) — Supabase edge function `job-payments` (action `pay`) creates a Stripe Checkout Session; payment state lives in the `payments` table.
- saunainstall holds the payment until it is released by: the homeowner's star rating (trigger on `reviews`), auto-release 7 days after the later of the install date and the installer's start date (`payments.auto_release_on`), or an admin on `/team`. Admins can also put a payment on hold or cancel & refund (price minus Stripe's fee). Card disputes put unreleased payments on hold automatically.
- Platform Stripe payouts must be **manual** so held money stays in the Stripe balance; withdraw only the "Safe to withdraw" amount shown on `/team`.
- Edge function sources live in `supabase/functions/` (job-payments, stripe-webhook, notify, guest); deploy them with the Supabase tools, not Vercel.
- Separate charges and transfers: the platform collects the payment, then transfers price minus the exact Stripe fee to the contractor's Express connected account (Sauna Install pays Connect account/payout fees and is liable for negative balances). Contractors set up payouts from their dashboard (`connect_link` / `connect_status` / `connect_dashboard`).
- `stripe-webhook` records payment success/processing/failure, disputes and refunds; `notify` emails reminders, receipts, payout notices and dispute alerts (source in `supabase/functions/notify/`, not deployed by Vercel).
- Database schedules (pg_cron): `payment-reminders` (pay-to-confirm email 24h after hiring if unpaid; rate-&-release email the day after the job date) and `release-payouts` (hourly: flags due auto-releases, then sends every released payout that hasn't gone out).

## Current limitations
- Marketplace emails are sent by the Supabase edge function `notify` through Resend (from notifications@saunainstall.com), triggered by database changes to `bids`: new proposal → homeowner; accepted → contractor (with homeowner contact); declined / not selected → contractor. Auth emails (sign-up confirmation, password reset) go through Resend SMTP configured in Supabase.
