#!/usr/bin/env python3
"""Shared SQLite database layer for Tradies Growth CRM & Automation Engine."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

STAGES = [
    "New Lead",
    "Contacted",
    "Quote Sent",
    "Won",
    "Job Completed",
    "Review Requested",
    "Lost",
]


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def iso(dt: datetime) -> str:
    return dt.replace(microsecond=0).isoformat()


def get_conn(db_path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: str | Path) -> None:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    with get_conn(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT DEFAULT '',
                suburb TEXT DEFAULT '',
                service TEXT DEFAULT '',
                notes TEXT DEFAULT '',
                stage TEXT DEFAULT 'New Lead',
                estimated_value REAL DEFAULT 0,
                booked_at TEXT DEFAULT '',
                utm_source TEXT DEFAULT 'direct',
                utm_medium TEXT DEFAULT 'website',
                utm_campaign TEXT DEFAULT 'organic',
                landing_page TEXT DEFAULT '/',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS queued_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lead_id INTEGER NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
                sequence TEXT NOT NULL,
                channel TEXT NOT NULL,
                recipient TEXT NOT NULL,
                subject TEXT DEFAULT '',
                body TEXT NOT NULL,
                send_after TEXT NOT NULL,
                stop_if_stage_not TEXT DEFAULT '',
                status TEXT DEFAULT 'pending',
                sent_at TEXT DEFAULT '',
                error TEXT DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS activity_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lead_id INTEGER NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
                event TEXT NOT NULL,
                detail TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );
            """
        )


def log_activity(conn: sqlite3.Connection, lead_id: int, event: str, detail: str = "") -> None:
    conn.execute(
        "INSERT INTO activity_log (lead_id, event, detail, created_at) VALUES (?, ?, ?, ?)",
        (lead_id, event, detail, iso(utc_now())),
    )


def queue_message(
    conn: sqlite3.Connection,
    lead_id: int,
    sequence: str,
    channel: str,
    recipient: str,
    body: str,
    delay_minutes: int = 0,
    subject: str = "",
    stop_if_stage_not: str = "",
) -> None:
    if not recipient:
        return
    send_at = iso(utc_now() + timedelta(minutes=delay_minutes))
    conn.execute(
        """
        INSERT INTO queued_messages
            (lead_id, sequence, channel, recipient, subject, body, send_after, stop_if_stage_not)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (lead_id, sequence, channel, recipient, subject, body, send_at, stop_if_stage_not),
    )


def create_lead(db_path: str | Path, data: dict, cfg: dict) -> dict:
    now = iso(utc_now())
    biz = cfg.get("business_name", "Our Team")
    phone = cfg.get("phone", "")
    booking_url = cfg.get("booking_url", "")
    name = str(data.get("name", "")).strip()
    lead_phone = str(data.get("phone", "")).strip()
    lead_email = str(data.get("email", "")).strip()
    suburb = str(data.get("suburb", "")).strip()
    service = str(data.get("service", "")).strip() or cfg.get("trade", "Service")

    if not name or not lead_phone:
        raise ValueError("Lead 'name' and 'phone' are required.")

    # Estimate default value from service midpoint if not provided
    est_val = float(data.get("estimated_value") or 0)
    if est_val == 0:
        for s in cfg.get("services", []):
            if s["name"].lower() == service.lower():
                est_val = (s.get("price_min", 0) + s.get("price_max", 0)) / 2
                break

    with get_conn(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO leads
                (name, phone, email, suburb, service, notes, stage, estimated_value,
                 utm_source, utm_medium, utm_campaign, landing_page, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, 'New Lead', ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                name,
                lead_phone,
                lead_email,
                suburb,
                service,
                str(data.get("notes", "")).strip(),
                est_val,
                str(data.get("utm_source", "direct")),
                str(data.get("utm_medium", "website")),
                str(data.get("utm_campaign", "organic")),
                str(data.get("landing_page", "/")),
                now,
                now,
            ),
        )
        lead_id = cur.lastrowid
        log_activity(conn, lead_id, "lead_created", f"{service} in {suburb} ({data.get('utm_source', 'direct')})")

        first_name = name.split()[0]
        # 1. Speed-to-lead (<60s) SMS & Email
        sms_instant = (
            f"Hi {first_name}, thanks for contacting {biz} about {service}! "
            f"We'll call you shortly. Want to lock in an inspection slot now? {booking_url} or reply here."
        )
        queue_message(conn, lead_id, "speed_to_lead", "sms", lead_phone, sms_instant, delay_minutes=0)
        if lead_email:
            queue_message(
                conn,
                lead_id,
                "speed_to_lead",
                "email",
                lead_email,
                f"Hi {first_name},\n\nWe received your quote request for {service} in {suburb or cfg.get('city', '')}.\n"
                f"Book an inspection slot directly here: {booking_url}\nOr call us on {phone}.\n\n— {biz}",
                delay_minutes=0,
                subject=f"Your {service} Quote Request — {biz}",
            )

        # 2. Lead Nurture Sequence (auto-cancels if stage moves past 'New Lead')
        queue_message(
            conn,
            lead_id,
            "lead_nurture",
            "sms",
            lead_phone,
            f"Hi {first_name}, just checking in from {biz} — did you still need a fixed quote for {service}? Happy to swing by this week: {booking_url}",
            delay_minutes=24 * 60,
            stop_if_stage_not="New Lead",
        )
        queue_message(
            conn,
            lead_id,
            "lead_nurture",
            "sms",
            lead_phone,
            f"Hey {first_name}, {cfg.get('owner_name', biz)} here. We have 2 quote slots left near {suburb or cfg.get('city', 'you')} this week. Reply YES if you'd like one.",
            delay_minutes=72 * 60,
            stop_if_stage_not="New Lead",
        )

        row = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
        return dict(row)


def trigger_review_sequence(db_path: str | Path, lead_id: int, cfg: dict) -> dict:
    biz = cfg.get("business_name", "Our Team")
    review_url = cfg.get("google_review_url", "")
    with get_conn(db_path) as conn:
        lead = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
        if not lead:
            raise KeyError(f"Lead {lead_id} not found")

        first_name = lead["name"].split()[0]
        conn.execute(
            "UPDATE leads SET stage = 'Review Requested', updated_at = ? WHERE id = ?",
            (iso(utc_now()), lead_id),
        )
        log_activity(conn, lead_id, "review_sequence_queued", f"Google review link queued for {lead['phone']}")

        # Step 1: Immediate SMS + Email
        queue_message(
            conn,
            lead_id,
            "review_harvest",
            "sms",
            lead["phone"],
            f"Hi {first_name}, thanks for choosing {biz}! If you're happy with the {lead['service']}, a quick 30-second Google review helps our local team hugely: {review_url}",
            delay_minutes=0,
        )
        if lead["email"]:
            queue_message(
                conn,
                lead_id,
                "review_harvest",
                "email",
                lead["email"],
                f"Hi {first_name},\n\nThank you for trusting {biz} with your {lead['service']}.\n"
                f"If everything looks great, would you mind leaving us a quick Google review?\n{review_url}\n\n"
                f"If anything wasn't 10/10, please reply directly to this email so {cfg.get('owner_name', 'we')} can make it right immediately.\n\n— {biz}",
                delay_minutes=0,
                subject=f"How did we do on your {lead['service']}? — {biz}",
            )

        # Step 2: Day 3 gentle reminder
        queue_message(
            conn,
            lead_id,
            "review_harvest",
            "sms",
            lead["phone"],
            f"Hey {first_name}, quick friendly nudge from {biz} — if you have 30 seconds to share your experience on Google, here's the direct link: {review_url}. Thanks again!",
            delay_minutes=72 * 60,
        )

        updated = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
        return dict(updated)
