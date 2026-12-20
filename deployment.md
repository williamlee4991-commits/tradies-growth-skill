# Deployment & Live Automation Guide

## 1. Hosting the Generated Website
The `website/` folder is 100% static HTML/CSS/JS with zero build step. Deploy it to:
- **Cloudflare Pages / Netlify / Vercel:** Drag-and-drop `dist/website/` or connect your git repo.
- **GitHub Pages:** Publish `dist/website/` from your `gh-pages` branch.

Before deploying, update `crm_api_url` in `business.json` to your live CRM endpoint (or a Zapier/Make/n8n/Formspree webhook) and re-run `scripts/generate_website.py`.

## 2. Running Live SMS & Email Automations
`scripts/automation_runner.py` runs in `--dry-run` mode by default. To send real messages, set environment variables and pass `--live`:

### Option A: Twilio SMS + SMTP Email
```bash
export TWILIO_ACCOUNT_SID="ACxxxxxxxxxxxxxxxx"
export TWILIO_AUTH_TOKEN="your_auth_token"
export TWILIO_FROM_NUMBER="+61400000000"

export SMTP_HOST="smtp.gmail.com"
export SMTP_PORT="587"
export SMTP_USER="quotes@yourbusiness.com"
export SMTP_PASS="your_app_password"
export SMTP_FROM="quotes@yourbusiness.com"

python3 scripts/automation_runner.py --db ./client/dist/crm/crm.db --live
```

### Option B: Generic Webhook (Zapier / Make / n8n)
```bash
export AUTOMATION_WEBHOOK_URL="https://hooks.zapier.com/hooks/catch/..."
python3 scripts/automation_runner.py --db ./client/dist/crm/crm.db --live
```

### Cron Schedule (Every Minute for <60s Speed-to-Lead)
```cron
* * * * * /usr/bin/python3 /path/to/tradies-growth-skill/scripts/automation_runner.py --db /path/to/crm.db --live >> /var/log/tradies-automation.log 2>&1
```

## 3. Importing Ads
- **Google Ads:** Open Google Ads Editor → Account → Import → From File → select `seo-and-ads/google_ads_rsa.csv`. Paste `google_ads_negatives.txt` into Campaign Negative Keywords.
- **Meta Ads:** Follow `seo-and-ads/meta_ads_pack.md` to create a Leads campaign and connect the Instant Form webhook to `POST <your-crm-url>/api/leads`.
