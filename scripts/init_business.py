#!/usr/bin/env python3
"""Initialize a new trade business configuration JSON file."""

import argparse
import json
import re
from pathlib import Path

TRADE_SCHEMA_MAP = {
    "roofing": "RoofingContractor",
    "plumbing": "Plumber",
    "electrical": "Electrician",
    "hvac": "HVACBusiness",
    "landscaping": "HomeAndConstructionBusiness",
    "building": "GeneralContractor",
    "renovation": "GeneralContractor",
    "painting": "HousePainter",
    "carpentry": "HomeAndConstructionBusiness",
}


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def build_config(args: argparse.Namespace) -> dict:
    trade_key = args.trade.strip().lower()
    schema_type = TRADE_SCHEMA_MAP.get(trade_key, "HomeAndConstructionBusiness")
    suburbs = [s.strip() for s in args.suburbs.split(",") if s.strip()]
    service_names = [s.strip() for s in args.services.split(",") if s.strip()]

    services = []
    for svc in service_names:
        services.append(
            {
                "name": svc,
                "slug": slugify(svc),
                "short_desc": f"Professional {svc.lower()} delivered on time with upfront fixed pricing.",
                "price_min": 500,
                "price_max": 5000,
                "unit": "per job",
            }
        )

    slug = slugify(args.name)
    return {
        "business_name": args.name,
        "owner_name": args.owner,
        "trade": args.trade,
        "schema_type": schema_type,
        "tagline": f"Trusted {args.city} {args.trade} Specialists",
        "phone": args.phone,
        "email": args.email or f"quotes@{slug}.com",
        "website_url": args.website or f"https://{slug}.com",
        "license_number": args.license or "Licensed & Insured",
        "abn": args.abn or "",
        "years_in_business": args.years,
        "city": args.city,
        "state": args.state,
        "country": args.country,
        "postcode": args.postcode,
        "street_address": args.address or f"{suburbs[0] if suburbs else args.city}",
        "service_areas": suburbs or [args.city],
        "brand": {
            "primary_color": args.primary_color,
            "accent_color": args.accent_color,
            "background_color": "#F8FAFC",
        },
        "booking_url": args.booking_url or f"https://cal.com/{slug}/quote",
        "google_review_url": args.review_url or f"https://g.page/r/{slug}/review",
        "crm_api_url": args.crm_api_url,
        "hours": "Mon-Sat 7:00am - 6:00pm",
        "guarantee": "100% Workmanship Guarantee",
        "services": services,
        "testimonials": [
            {
                "author": "Local Homeowner",
                "suburb": suburbs[0] if suburbs else args.city,
                "rating": 5,
                "service": service_names[0] if service_names else args.trade,
                "quote": f"Fast, reliable, and spotless finish. {args.name} kept us updated every step of the way.",
            }
        ],
        "projects": [
            {
                "title": f"Recent {service_names[0] if service_names else args.trade} Project",
                "suburb": suburbs[0] if suburbs else args.city,
                "service": service_names[0] if service_names else args.trade,
                "before_summary": "Worn and outdated setup needing an urgent, reliable upgrade.",
                "after_summary": "Completed on schedule with premium materials and full site clean-up.",
                "duration": "2 days",
            }
        ],
        "faqs": [
            {
                "q": "Do you provide free quotes?",
                "a": "Yes — we provide clear, fixed-price written quotes within 24 hours of inspection.",
            },
            {
                "q": "Are you licensed and insured?",
                "a": "Yes, fully licensed and covered by comprehensive public liability insurance.",
            },
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a trade business profile JSON.")
    parser.add_argument("--name", required=True, help="Business name")
    parser.add_argument("--trade", required=True, help="Trade category (e.g. Roofing, Plumbing)")
    parser.add_argument("--city", required=True, help="Primary city")
    parser.add_argument("--state", default="", help="State or region")
    parser.add_argument("--country", default="AU", help="Country code (e.g. AU, US, UK)")
    parser.add_argument("--postcode", default="", help="Postal/ZIP code")
    parser.add_argument("--address", default="", help="Street address")
    parser.add_argument("--owner", default="The Team", help="Owner name")
    parser.add_argument("--phone", default="+61 400 000 000", help="Phone number")
    parser.add_argument("--email", default="", help="Contact email")
    parser.add_argument("--website", default="", help="Website URL")
    parser.add_argument("--license", default="", help="Trade license number")
    parser.add_argument("--abn", default="", help="Business registration / ABN")
    parser.add_argument("--years", type=int, default=10, help="Years in business")
    parser.add_argument("--suburbs", default="", help="Comma-separated target suburbs")
    parser.add_argument("--services", default="General Repairs,Full Installations,Emergency Callouts", help="Comma-separated services")
    parser.add_argument("--primary-color", default="#0F2942", help="Primary hex color")
    parser.add_argument("--accent-color", default="#F59E0B", help="Accent hex color")
    parser.add_argument("--booking-url", default="", help="Calendar booking link")
    parser.add_argument("--review-url", default="", help="Google review link")
    parser.add_argument("--crm-api-url", default="http://localhost:8787/api/leads", help="CRM API endpoint")
    parser.add_argument("--output", required=True, help="Output JSON path")

    args = parser.parse_args()
    cfg = build_config(args)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    print(f"Created business profile at {out}")


if __name__ == "__main__":
    main()
