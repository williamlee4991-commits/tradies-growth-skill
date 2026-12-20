#!/usr/bin/env python3
"""Generate Local SEO assets (GBP pack, JSON-LD, keyword matrix) and Google/Meta ad campaigns."""

import argparse
import csv
import json
import re
from pathlib import Path


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def fit(text: str, limit: int) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    trimmed = text[: limit - 1].rsplit(" ", 1)[0]
    return trimmed if trimmed else text[:limit]


def generate_gbp_pack(cfg: dict) -> str:
    areas = ", ".join(cfg.get("service_areas", [cfg["city"]]))
    services = "\n".join(f"- **{s['name']}** — {s.get('short_desc', '')}" for s in cfg.get("services", []))
    desc = fit(
        f"{cfg['business_name']} is a licensed, insured {cfg['trade'].lower()} team serving {cfg['city']} "
        f"({areas}) with {cfg.get('years_in_business', 10)}+ years of experience. We specialize in "
        f"{', '.join(s['name'] for s in cfg.get('services', []))}. Upfront fixed quotes, punctual arrival, "
        f"and our {cfg.get('guarantee', 'workmanship guarantee')}. Call {cfg['phone']} for a free inspection.",
        750,
    )

    qa_lines = []
    for faq in cfg.get("faqs", []):
        qa_lines.append(f"**Q:** {faq['q']}\n**A:** {faq['a']}\n")

    return f"""# Google Business Profile (GBP) Optimization Pack — {cfg['business_name']}

## 1. Exact NAP (Use Identically Across Every Directory)
- **Name:** {cfg['business_name']}
- **Address:** {cfg.get('street_address', '')}, {cfg['city']} {cfg.get('state', '')} {cfg.get('postcode', '')}
- **Phone:** {cfg['phone']}
- **Website:** {cfg.get('website_url', '')}
- **Hours:** {cfg.get('hours', '')}

## 2. Categories
- **Primary Category:** {cfg['trade']} Contractor
- **Secondary Categories:** {', '.join(s['name'] for s in cfg.get('services', [])[:4])}

## 3. GBP Business Description ({len(desc)} / 750 chars)
> {desc}

## 4. Services List to Enter in GBP
{services}

## 5. Seed Q&A Bank (Post & Answer From Owner Account)
{chr(10).join(qa_lines) if qa_lines else "- Add top 5 customer questions about pricing, warranties, and response times."}

## 6. Weekly GBP Post Template
- **Headline:** Recent {cfg['trade']} Job Completed in {cfg.get('service_areas', [cfg['city']])[0]}!
- **Body:** Just wrapped up another job for a happy homeowner in {cfg.get('service_areas', [cfg['city']])[0]}. Need a fixed-price quote for {cfg.get('services', [{'name': cfg['trade']}])[0]['name'].lower()}? Call {cfg['phone']} or book online.
- **CTA Button:** Call Now / Book Online ({cfg.get('booking_url', cfg.get('website_url', ''))})
- **Photo:** Upload 1 before photo + 1 after photo (geo-tagged on phone at job site).

## 7. Local Citation Checklist
- [ ] Google Business Profile (verified + 10+ real jobsite photos)
- [ ] Apple Business Connect & Bing Places
- [ ] Facebook Business Page & Instagram Professional Account
- [ ] Local trade directories (hipages, ServiceSeeking, Oneflare, Yellow Pages / Yelp / Angi)
- [ ] Chamber of Commerce & trade association listing ({cfg.get('license_number', 'License')})
"""


def generate_keywords_csv(cfg: dict, path: Path) -> int:
    base_url = cfg.get("website_url", "https://example.com").rstrip("/")
    rows = []
    for svc in cfg.get("services", []):
        svc_name = svc["name"].lower()
        rows.append((f"{svc_name} {cfg['city'].lower()}", "commercial", f"{base_url}/services/{svc['slug']}.html"))
        rows.append((f"best {svc_name} near me", "commercial", f"{base_url}/services/{svc['slug']}.html"))
        rows.append((f"{svc_name} cost {cfg['city'].lower()}", "informational", f"{base_url}/#estimator"))
        for suburb in cfg.get("service_areas", []):
            rows.append((f"{svc_name} {suburb.lower()}", "commercial", f"{base_url}/areas/{slugify(suburb)}.html"))
    for suburb in cfg.get("service_areas", []):
        rows.append((f"emergency {cfg['trade'].lower()} {suburb.lower()}", "emergency", f"{base_url}/areas/{slugify(suburb)}.html"))

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Keyword", "Intent", "Target URL"])
        writer.writerows(rows)
    return len(rows)


def generate_google_ads(cfg: dict, csv_path: Path, neg_path: Path) -> int:
    base_url = cfg.get("website_url", "https://example.com").rstrip("/")
    rows = []
    for svc in cfg.get("services", []):
        ad_group = f"{svc['name']} - {cfg['city']}"
        headlines = [
            fit(f"{svc['name']} {cfg['city']}", 30),
            fit(f"{cfg['business_name']}", 30),
            fit("Free On-Site Quotes", 30),
            fit(f"Local {cfg['trade']} Experts", 30),
            fit("Fixed Price. No Surprises.", 30),
            fit("5-Star Local Reviews", 30),
            fit(f"Call {cfg['phone']}", 30),
            fit("Licensed & Fully Insured", 30),
        ]
        descriptions = [
            fit(f"Trusted {cfg['city']} {cfg['trade'].lower()} team. {cfg.get('guarantee', 'Guaranteed work')}. Request a free quote.", 90),
            fit(f"{svc.get('short_desc', '')} Serving {', '.join(cfg.get('service_areas', [])[:3])}.", 90),
            fit(f"Fast local turnaround & clear written quotes within 24 hours. Book your inspection today.", 90),
        ]
        final_url = f"{base_url}/services/{svc['slug']}.html?utm_source=google&utm_medium=cpc&utm_campaign={slugify(ad_group)}"
        rows.append(
            [
                f"Search - {cfg['trade']} - {cfg['city']}",
                ad_group,
                final_url,
                *headlines[:6],
                *descriptions[:3],
            ]
        )

    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "Campaign",
                "Ad Group",
                "Final URL",
                "Headline 1",
                "Headline 2",
                "Headline 3",
                "Headline 4",
                "Headline 5",
                "Headline 6",
                "Description 1",
                "Description 2",
                "Description 3",
            ]
        )
        writer.writerows(rows)

    negatives = [
        "diy",
        "how to",
        "jobs",
        "careers",
        "apprenticeship",
        "salary",
        "course",
        "training",
        "free",
        "cheap",
        "bunnings",
        "home depot",
        "youtube",
        "reddit",
        "wholesale",
        "supplies",
    ]
    neg_path.write_text("\n".join(negatives) + "\n", encoding="utf-8")
    return len(rows)


def generate_meta_ads_pack(cfg: dict) -> str:
    areas = ", ".join(cfg.get("service_areas", [cfg["city"]]))
    top_svc = cfg.get("services", [{"name": cfg["trade"], "short_desc": ""}])[0]
    rev = cfg.get("testimonials", [{"quote": "Outstanding job from start to finish.", "author": "Local Client", "suburb": cfg["city"]}])[0]
    return f"""# Meta (Facebook & Instagram) Local Ads Pack — {cfg['business_name']}

## Campaign Setup
- **Objective:** Leads (Instant Form or Website Conversion to `{cfg.get('website_url', '')}/#quote`)
- **Geo Targeting:** 15 km radius around {cfg.get('street_address', cfg['city'])}, {cfg['city']} ({areas})
- **Age / Demo:** Homeowners 28–65+
- **Daily Starter Budget:** $25–$50/day (split across 3 ad angles below)
- **UTM Template:** `?utm_source=meta&utm_medium=paid_social&utm_campaign={slugify(cfg['trade'])}_leads`

---

## Ad Angle 1: Before / After Transformation (Highest CTR)
- **Creative:** Split-screen Before/After photo or 15s pan video of a local job in {areas.split(',')[0]}.
- **Primary Text:**
  Homeowners in {cfg['city']} — look at the difference a proper {top_svc['name'].lower()} makes.
  No cut corners, no surprise add-ons, backed by our {cfg.get('guarantee', 'workmanship guarantee')}.
  Tap below to get a free, fixed-price written quote within 24 hours.
- **Headline:** Free {top_svc['name']} Quote in {cfg['city']}
- **CTA:** Get Quote

## Ad Angle 2: Local Social Proof (Warm Retargeting & Cold Trust)
- **Creative:** Photo of the crew/ute on-site + 5-star review overlay.
- **Primary Text:**
  "{rev['quote']}" — {rev['author']}, {rev.get('suburb', cfg['city'])} ⭐⭐⭐⭐⭐
  Need a reliable {cfg['trade'].lower()} team in {areas}? We show up when we say we will and leave your property spotless.
- **Headline:** 5-Star Rated Local {cfg['trade']}
- **CTA:** Book Now

## Ad Angle 3: Direct Problem / Urgency Offer
- **Creative:** Short selfie video by {cfg.get('owner_name', 'the owner')} pointing out a common costly issue.
- **Primary Text:**
  Putting off {top_svc['name'].lower()} usually costs twice as much after the next storm/season.
  We have inspection slots open in {cfg['city']} this week — book a free check and fixed quote with {cfg['business_name']}.
- **Headline:** Free Inspection Slots This Week
- **CTA:** Get Quote

---

## Instant Lead Form Qualification Questions (Higher Quality Leads)
1. **What service do you need?** (Multiple choice: {', '.join(s['name'] for s in cfg.get('services', []))})
2. **Which suburb is the property in?** (Short text)
3. **When are you looking to get this done?** (Urgent / Within 2 weeks / Within 1–3 months)
4. **Auto-fill:** Full Name, Phone Number, Email
5. **Webhook:** Connect Meta Lead Ads (via Zapier/Make/n8n) to `POST {cfg.get('crm_api_url', 'http://localhost:8787/api/leads')}` for instant <60s SMS follow-up.
"""


def generate_seo_and_ads(cfg: dict, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "gbp_optimization.md").write_text(generate_gbp_pack(cfg), encoding="utf-8")
    kw_count = generate_keywords_csv(cfg, out_dir / "keywords.csv")
    ad_count = generate_google_ads(
        cfg, out_dir / "google_ads_rsa.csv", out_dir / "google_ads_negatives.txt"
    )
    (out_dir / "meta_ads_pack.md").write_text(generate_meta_ads_pack(cfg), encoding="utf-8")
    return {"keywords": kw_count, "google_ad_groups": ad_count}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Local SEO & Paid Ads assets.")
    parser.add_argument("--config", required=True, help="Path to business.json")
    parser.add_argument("--output", required=True, help="Output directory")
    args = parser.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    summary = generate_seo_and_ads(cfg, Path(args.output))
    print(f"Generated SEO & Ads pack in {args.output}: {summary}")


if __name__ == "__main__":
    main()
