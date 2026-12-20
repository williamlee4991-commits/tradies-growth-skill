#!/usr/bin/env python3
"""End-to-end tests for the Tradies Growth Skill bundle."""

import csv
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from automation_runner import process_queue  # noqa: E402
from build_bundle import build_all  # noqa: E402
from crm_db import create_lead, get_conn  # noqa: E402
from crm_server import dispatch_request  # noqa: E402


class TestTradiesGrowthBundle(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "dist"
        self.sample_cfg_path = ROOT / "examples" / "sample_tradie.json"
        self.cfg = json.loads(self.sample_cfg_path.read_text(encoding="utf-8"))

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_full_bundle_generation(self) -> None:
        summary = build_all(self.sample_cfg_path, self.out)

        # 1. Website & Lead Capture
        self.assertGreaterEqual(summary["website_pages"], 11)
        index_html = (self.out / "website" / "index.html").read_text(encoding="utf-8")
        self.assertIn("Apex Ridge Roofing", index_html)
        self.assertIn("application/ld+json", index_html)

        # Validate embedded JSON-LD parses cleanly
        ld_blocks = re.findall(
            r'<script type="application/ld\+json">\s*(.*?)\s*</script>',
            index_html,
            flags=re.DOTALL,
        )
        self.assertEqual(len(ld_blocks), 2)
        for block in ld_blocks:
            parsed = json.loads(block)
            self.assertEqual(parsed["@context"], "https://schema.org")

        self.assertTrue((self.out / "website" / "sitemap.xml").exists())
        self.assertTrue((self.out / "website" / "lead-capture.js").exists())

        # 2. Local SEO & Paid Ads (check Google Ads character limits)
        rsa_path = self.out / "seo-and-ads" / "google_ads_rsa.csv"
        with rsa_path.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), len(self.cfg["services"]))
        for row in rows:
            for i in range(1, 7):
                self.assertLessEqual(len(row[f"Headline {i}"]), 30)
            for i in range(1, 4):
                self.assertLessEqual(len(row[f"Description {i}"]), 90)

        # 3. Content & Playbook
        self.assertEqual(summary["content"]["calendar_days"], 30)
        self.assertEqual(summary["content"]["testimonial_cards"], len(self.cfg["testimonials"]))
        self.assertTrue((self.out / "content" / "testimonial_cards" / "testimonial_01.svg").exists())
        self.assertTrue((self.out / "playbook" / "handover_playbook.md").exists())

    def test_crm_api_and_automation_engine(self) -> None:
        build_all(self.sample_cfg_path, self.out)
        db_path = self.out / "crm" / "crm.db"

        # Dashboard HTML renders
        status, ctype, html_body = dispatch_request("GET", "/", None, db_path, self.cfg)
        self.assertEqual(status, 200)
        self.assertIn("text/html", ctype)
        self.assertIn("Tradies Growth CRM", html_body)

        # POST /api/leads
        status, _, lead = dispatch_request(
            "POST",
            "/api/leads",
            {
                "name": "Jordan Lee",
                "phone": "+61 411 222 333",
                "email": "jordan@example.com",
                "suburb": "Essendon",
                "service": "Roof Restoration",
                "utm_source": "google",
            },
            db_path,
            self.cfg,
        )
        self.assertEqual(status, 201)
        self.assertEqual(lead["stage"], "New Lead")

        # Run automation queue (immediate speed-to-lead SMS + email fire in dry-run)
        res = process_queue(db_path, live=False)
        self.assertEqual(res["dry_run"], 2)

        # Book appointment via API
        status, _, booked = dispatch_request(
            "POST",
            f"/api/leads/{lead['id']}/book",
            {"booked_at": "2026-12-21T09:00:00+11:00"},
            db_path,
            self.cfg,
        )
        self.assertEqual(status, 200)
        self.assertEqual(booked["stage"], "Contacted")

        # Trigger review request via API
        status, _, updated = dispatch_request(
            "POST", f"/api/leads/{lead['id']}/request-review", None, db_path, self.cfg
        )
        self.assertEqual(status, 200)
        self.assertEqual(updated["stage"], "Review Requested")

        # Process immediate review SMS + email
        res2 = process_queue(db_path, live=False)
        self.assertEqual(res2["dry_run"], 2)

        # Verify stats endpoint
        status, _, stats = dispatch_request("GET", "/api/stats", None, db_path, self.cfg)
        self.assertEqual(status, 200)
        self.assertEqual(stats["total_leads"], 1)
        self.assertEqual(stats["won_count"], 1)

    def test_nurture_cancels_when_lead_progresses(self) -> None:
        build_all(self.sample_cfg_path, self.out)
        db_path = self.out / "crm" / "crm.db"
        lead = create_lead(
            db_path,
            {"name": "Sam Patel", "phone": "+61 422 333 444", "suburb": "Strathmore"},
            self.cfg,
        )
        # Fast-forward all messages to be due now and move lead to Contacted
        with get_conn(db_path) as conn:
            conn.execute("UPDATE leads SET stage = 'Contacted' WHERE id = ?", (lead["id"],))
            conn.execute("UPDATE queued_messages SET send_after = '2000-01-01T00:00:00+00:00'")

        result = process_queue(db_path, live=False)
        self.assertEqual(result["cancelled"], 2)  # 2 nurture SMS cancelled automatically
        self.assertEqual(result["dry_run"], 1)  # 1 immediate SMS still processed


if __name__ == "__main__":
    unittest.main()
