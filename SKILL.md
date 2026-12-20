---
name: tradies-growth
description: >-
  Generate and run a complete digital growth bundle for trade and home-service businesses
  (builders, roofers, plumbers, electricians, landscapers, renovators). Use when the user
  wants to build a trade business website with lead capture, local SEO & Google/Meta ads pack,
  30-day social content & video scripts, SQLite CRM with automated SMS/email follow-up and
  Google review harvesting, or a 6-month handover playbook.
---

# Tradies Growth Bundle Skill

This skill packages a complete, zero-dependency Python 3 growth stack for local trade and
construction businesses:

1. **Website & Lead Capture** — Mobile-first static site, instant quote estimator, suburb & service SEO landing pages, JSON-LD schema, sitemap, and UTM-aware lead form.
2. **Local SEO & Paid Ads** — Google Business Profile optimization pack, suburb × service keyword CSV, Google Ads Editor RSA CSV (character-limit validated) + negative keywords, and Meta Local Ads pack.
3. **Content Creation** — 30-day multi-channel content calendar, short-form video scripts (Reels/TikTok/Shorts), and branded 1080×1080 SVG testimonial quote cards.
4. **CRM, Review & Lead Automation** — SQLite-backed CRM HTTP server with pipeline dashboard, <60s speed-to-lead SMS/email queue, multi-day nurture sequences, Google review harvest automation, and 6-month handover playbook.

## Workflow

### Step 1: Create or Customize the Business Profile

Start from [sample_tradie.json](./examples/sample_tradie.json) or scaffold a new profile using [init_business.py](./scripts/init_business.py):

```bash
python3 scripts/init_business.py \
  --name "Summit Plumbing Co" \
  --trade "Plumbing" \
  --city "Melbourne" \
  --state "VIC" \
  --suburbs "Essendon,Moonee Ponds,Strathmore" \
  --services "Emergency Plumbing,Hot Water Systems,Blocked Drains" \
  --phone "+61 400 111 222" \
  --output ./client/business.json
```

Fill in real services, pricing ranges, testimonials, before/after projects, `booking_url`, and `google_review_url` in `business.json`.

### Step 2: Build the Full Growth Bundle

Run [build_bundle.py](./scripts/build_bundle.py) to generate all four pillars and initialize the CRM database:

```bash
python3 scripts/build_bundle.py \
  --config ./client/business.json \
  --output ./client/dist
```

Outputs created under `./client/dist/`:
- `website/` — `index.html`, `services/*.html`, `areas/*.html`, `styles.css`, `lead-capture.js`, `sitemap.xml`, `robots.txt`
- `seo-and-ads/` — `gbp_optimization.md`, `keywords.csv`, `google_ads_rsa.csv`, `google_ads_negatives.txt`, `meta_ads_pack.md`
- `content/` — `content_calendar_30d.md`, `content_calendar_30d.csv`, `video_scripts.md`, `testimonial_cards/*.svg`
- `playbook/handover_playbook.md` — 6-month roadmap & daily/weekly operating SOP
- `crm/crm.db` — SQLite database for leads, activity log, and queued SMS/email automations

You can also run individual generators (`scripts/generate_website.py`, `scripts/generate_seo_and_ads.py`, `scripts/generate_content.py`, `scripts/generate_playbook.py`) when updating a single pillar.

### Step 3: Run the Local CRM & Automation Engine

Start the CRM dashboard and lead-capture API via [crm_server.py](./scripts/crm_server.py):

```bash
python3 scripts/crm_server.py \
  --config ./client/business.json \
  --db ./client/dist/crm/crm.db \
  --port 8787
```

Process due speed-to-lead, nurture, and review-request messages via [automation_runner.py](./scripts/automation_runner.py) (safe dry-run by default; add `--live` once Twilio/SMTP/Webhook env vars are configured):

```bash
python3 scripts/automation_runner.py --db ./client/dist/crm/crm.db
```

### Step 4: Verify Outputs

Run the test suite to confirm all generators, JSON-LD blocks, ad character limits, CRM endpoints, and automation sequences pass:

```bash
python3 -m unittest discover -s tests -v
```

For production hosting, Twilio/SMTP credentials, and cron setup, read [deployment.md](./references/deployment.md).
