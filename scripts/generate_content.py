#!/usr/bin/env python3
"""Generate a 30-day trade content calendar, short-form video scripts, and SVG testimonial cards."""

import argparse
import csv
import html
import json
import textwrap
from pathlib import Path


def generate_calendar(cfg: dict, md_path: Path, csv_path: Path) -> int:
    services = [s["name"] for s in cfg.get("services", [{"name": cfg["trade"]}])]
    suburbs = cfg.get("service_areas", [cfg["city"]])
    pillars = [
        ("Before & After Proof", "Instagram / Facebook Carousel + GBP", "Post split-screen photo of {svc} in {suburb} with 3 bullet points on what was fixed."),
        ("30s Jobsite Video Tip", "Reels / TikTok / Shorts", "Film a quick walkthrough showing a common {svc} issue homeowners miss in {city}."),
        ("5-Star Review Spotlight", "Instagram / Facebook / GBP", "Share a branded testimonial quote card from a happy client in {suburb}."),
        ("Meet the Crew / Process", "Instagram Stories / Facebook", "Show how {biz} protects the property, uses quality materials, and cleans up spotless."),
        ("Direct Local Offer / CTA", "Facebook / GBP Update", "Announce open quote/inspection slots in {suburb} this week. Link to {url}/#quote."),
    ]

    rows = []
    for day in range(1, 31):
        pillar, channel, template = pillars[(day - 1) % len(pillars)]
        svc = services[(day - 1) % len(services)]
        suburb = suburbs[(day - 1) % len(suburbs)]
        brief = template.format(
            svc=svc,
            suburb=suburb,
            city=cfg["city"],
            biz=cfg["business_name"],
            url=cfg.get("website_url", ""),
        )
        rows.append((f"Day {day:02d}", pillar, channel, svc, suburb, brief))

    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Day", "Pillar", "Channel", "Service Focus", "Suburb Tag", "Post Brief"])
        writer.writerows(rows)

    md_lines = [
        f"# 30-Day Content Calendar — {cfg['business_name']}\n",
        "| Day | Pillar | Channel | Focus | Suburb | Post Brief |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in rows:
        md_lines.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |")
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return len(rows)


def generate_video_scripts(cfg: dict, path: Path) -> None:
    owner = cfg.get("owner_name", "the owner")
    biz = cfg["business_name"]
    city = cfg["city"]
    phone = cfg["phone"]
    services = cfg.get("services", [{"name": cfg["trade"], "price_min": 500, "price_max": 5000}])
    suburb = cfg.get("service_areas", [city])[0]

    scripts = [
        (
            f"1. The Expensive Mistake ({services[0]['name']})",
            f"Stop scrolling if you own a home in {city} — this tiny issue just cost a homeowner thousands.",
            f"Show close-up of a worn/damaged jobsite before starting work.",
            f"Hi, I'm {owner} from {biz}. We're in {suburb} today on a {services[0]['name'].lower()} job. Most people wait until they see visible damage, and by then the repair bill doubles. Catching it early takes a quick inspection.",
            f"Want peace of mind? Tap the link in bio or call {phone} for a free fixed-price quote.",
        ),
        (
            "2. 30-Second Before & After Transformation",
            f"Watch how we transformed this {suburb} property in just a few days.",
            "Fast 3-second 'before' clip → snap transition → slow pan of finished job.",
            f"Here's what we walked into on Monday morning... and here's the finished result. Zero shortcuts, {cfg.get('guarantee', 'backed by our warranty')}, and we left the site cleaner than we found it.",
            f"Comment 'QUOTE' or hit the link in bio if you want a ballpark price for your place.",
        ),
        (
            f"3. What Does {services[0]['name']} Actually Cost in {city}?",
            f"Nobody likes guessing trade prices, so here's what {services[0]['name'].lower()} actually costs in {city}.",
            f"{owner} talking to camera next to the work vehicle.",
            f"For a standard home, most jobs land between ${services[0].get('price_min', 500):,} and ${services[0].get('price_max', 5000):,}, depending on size and access. That's why we put an instant estimator on our site and give fixed written quotes with zero hidden extras.",
            f"Try the estimator on our website or call {phone} to book a free site check.",
        ),
        (
            "4. How to Spot a Dodgy Quote",
            f"Before you accept the cheapest {cfg['trade'].lower()} quote in {city}, check these 3 things.",
            "Hold up a sample material or checklist on site.",
            f"One: check their license ({cfg.get('license_number', 'always verify licensing')}). Two: make sure the quote is itemized in writing. Three: ask what warranty they put on workmanship. At {biz}, we back every job with our {cfg.get('guarantee', 'written guarantee')}.",
            f"Save this video for later, or message us for an honest second opinion.",
        ),
    ]

    lines = [f"# Short-Form Video Scripts (Reels / TikTok / Shorts) — {biz}\n"]
    for title, hook, visual, body, cta in scripts:
        lines.append(
            f"## {title}\n"
            f"- **0–3s Hook:** \"{hook}\"\n"
            f"- **Visual / B-Roll:** {visual}\n"
            f"- **Body (5–30s):** \"{body}\"\n"
            f"- **CTA (30–40s):** \"{cta}\"\n"
        )
    path.write_text("\n".join(lines), encoding="utf-8")


def generate_testimonial_svgs(cfg: dict, out_dir: Path) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    primary = cfg.get("brand", {}).get("primary_color", "#0F2942")
    accent = cfg.get("brand", {}).get("accent_color", "#F59E0B")
    count = 0

    for idx, rev in enumerate(cfg.get("testimonials", []), start=1):
        wrapped = textwrap.wrap(f'"{rev["quote"]}"', width=34)[:6]
        tspans = []
        y = 380
        for line in wrapped:
            tspans.append(
                f'<text x="90" y="{y}" fill="#FFFFFF" font-family="Arial, Helvetica, sans-serif" '
                f'font-size="44" font-weight="600">{html.escape(line)}</text>'
            )
            y += 62

        stars = "★" * int(rev.get("rating", 5))
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080" viewBox="0 0 1080 1080">
  <rect width="1080" height="1080" fill="{primary}"/>
  <rect x="60" y="60" width="960" height="960" rx="28" fill="none" stroke="{accent}" stroke-width="6" opacity="0.7"/>
  <text x="90" y="170" fill="{accent}" font-family="Arial, Helvetica, sans-serif" font-size="34" font-weight="700" letter-spacing="3">{html.escape(cfg['business_name'].upper())}</text>
  <text x="90" y="270" fill="{accent}" font-family="Arial, Helvetica, sans-serif" font-size="64">{stars}</text>
  {''.join(tspans)}
  <text x="90" y="860" fill="#FFFFFF" font-family="Arial, Helvetica, sans-serif" font-size="36" font-weight="700">— {html.escape(rev['author'])}</text>
  <text x="90" y="910" fill="#CBD5E1" font-family="Arial, Helvetica, sans-serif" font-size="28">{html.escape(rev.get('suburb', cfg['city']))} • {html.escape(rev.get('service', cfg['trade']))}</text>
  <text x="90" y="980" fill="{accent}" font-family="Arial, Helvetica, sans-serif" font-size="26" font-weight="700">{html.escape(cfg['phone'])}  |  {html.escape(cfg.get('website_url', ''))}</text>
</svg>
"""
        (out_dir / f"testimonial_{idx:02d}.svg").write_text(svg, encoding="utf-8")
        count += 1
    return count


def generate_content(cfg: dict, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    days = generate_calendar(
        cfg, out_dir / "content_calendar_30d.md", out_dir / "content_calendar_30d.csv"
    )
    generate_video_scripts(cfg, out_dir / "video_scripts.md")
    cards = generate_testimonial_svgs(cfg, out_dir / "testimonial_cards")
    return {"calendar_days": days, "testimonial_cards": cards}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate trade content calendar, video scripts, and quote cards.")
    parser.add_argument("--config", required=True, help="Path to business.json")
    parser.add_argument("--output", required=True, help="Output directory")
    args = parser.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    summary = generate_content(cfg, Path(args.output))
    print(f"Generated content pack in {args.output}: {summary}")


if __name__ == "__main__":
    main()
