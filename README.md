# Tradies Growth Skill

An open-source, zero-dependency **Agent Skill & CLI toolkit** that builds and runs a complete digital growth system for local trade and home-service businesses (roofers, builders, plumbers, electricians, landscapers, renovators).

## What's in the Bundle

| Pillar | Script | Outputs |
| :--- | :--- | :--- |
| **1. Website & Lead Capture** | `scripts/generate_website.py` | Mobile-first HTML/CSS/JS site, instant quote estimator, suburb & service SEO landing pages, JSON-LD schema, `sitemap.xml`, UTM-aware CRM lead form |
| **2. Local SEO & Paid Ads** | `scripts/generate_seo_and_ads.py` | Google Business Profile pack, suburb × service `keywords.csv`, Google Ads Editor RSA CSV (<=30/90 char validated) + negative keywords, Meta Local Ads pack |
| **3. Content Creation** | `scripts/generate_content.py` | 30-day multi-channel content calendar (MD + CSV), short-form video scripts (Reels/TikTok/Shorts), 1080×1080 branded SVG testimonial cards |
| **4. CRM & Automation** | `scripts/crm_server.py`, `scripts/automation_runner.py`, `scripts/generate_playbook.py` | SQLite CRM web dashboard + REST API, <60s speed-to-lead SMS/email queue, auto-stopping nurture sequences, 3-step Google review harvest, 6-month handover SOP |

## Install as an Agent Skill

Works with **Antigravity**, **Claude Code**, **Codex**, and any tool supporting the `SKILL.md` standard.

```bash
# Antigravity (global)
git clone https://github.com/<your-username>/tradies-growth-skill.git ~/.gemini/config/skills/tradies-growth

# Or project-scoped (.agents/skills/)
git clone https://github.com/<your-username>/tradies-growth-skill.git .agents/skills/tradies-growth
```

## Quickstart (Standalone CLI — Python 3.9+, No Dependencies)

```bash
# 1. Build the entire bundle using the sample trade business
python3 scripts/build_bundle.py \
  --config examples/sample_tradie.json \
  --output ./demo-dist

# 2. Launch the local CRM dashboard & lead capture API (http://127.0.0.1:8787)
python3 scripts/crm_server.py \
  --config examples/sample_tradie.json \
  --db ./demo-dist/crm/crm.db

# 3. Preview the generated website (in another terminal)
python3 -m http.server 8080 --directory ./demo-dist/website

# 4. Run the automation queue (dry-run by default; pass --live with Twilio/SMTP/Webhook env vars)
python3 scripts/automation_runner.py --db ./demo-dist/crm/crm.db
```

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](./LICENSE).
