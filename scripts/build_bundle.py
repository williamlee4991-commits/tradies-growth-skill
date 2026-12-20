#!/usr/bin/env python3
"""One-command orchestrator: builds the entire Tradies Growth bundle from business.json."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from crm_db import init_db
from generate_content import generate_content
from generate_playbook import generate_playbook
from generate_seo_and_ads import generate_seo_and_ads
from generate_website import generate_site


def build_all(config_path: str | Path, out_dir: str | Path) -> dict:
    cfg = json.loads(Path(config_path).read_text(encoding="utf-8"))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    urls = generate_site(cfg, out / "website")
    seo_summary = generate_seo_and_ads(cfg, out / "seo-and-ads")
    content_summary = generate_content(cfg, out / "content")
    playbook_path = out / "playbook" / "handover_playbook.md"
    generate_playbook(cfg, playbook_path)
    db_path = out / "crm" / "crm.db"
    init_db(db_path)

    return {
        "business_name": cfg["business_name"],
        "website_pages": len(urls),
        "seo_and_ads": seo_summary,
        "content": content_summary,
        "playbook": str(playbook_path),
        "crm_db": str(db_path),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the full Tradies Growth bundle.")
    parser.add_argument("--config", required=True, help="Path to business.json")
    parser.add_argument("--output", required=True, help="Output directory for the generated bundle")
    args = parser.parse_args()

    summary = build_all(args.config, args.output)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
