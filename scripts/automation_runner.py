#!/usr/bin/env python3
"""Process due SMS/Email automation messages from the CRM SQLite queue.

Supports --dry-run (default) for safe testing, or --live using environment variables:
  - Twilio SMS: TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_FROM_NUMBER
  - SMTP Email: SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, SMTP_FROM
  - Generic Webhook (Zapier/Make/n8n): AUTOMATION_WEBHOOK_URL
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import smtplib
import urllib.parse
import urllib.request
from email.message import EmailMessage
from pathlib import Path

from crm_db import get_conn, init_db, iso, log_activity, utc_now


def send_sms_twilio(to_number: str, body: str) -> None:
    sid = os.environ["TWILIO_ACCOUNT_SID"]
    token = os.environ["TWILIO_AUTH_TOKEN"]
    from_num = os.environ["TWILIO_FROM_NUMBER"]
    url = f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json"
    data = urllib.parse.urlencode({"From": from_num, "To": to_number, "Body": body}).encode()
    auth = base64.b64encode(f"{sid}:{token}".encode()).decode()
    req = urllib.request.Request(url, data=data, headers={"Authorization": f"Basic {auth}"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        if resp.status >= 300:
            raise RuntimeError(f"Twilio HTTP {resp.status}")


def send_email_smtp(to_addr: str, subject: str, body: str) -> None:
    host = os.environ["SMTP_HOST"]
    port = int(os.environ.get("SMTP_PORT", "587"))
    user = os.environ["SMTP_USER"]
    password = os.environ["SMTP_PASS"]
    sender = os.environ.get("SMTP_FROM", user)
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = to_addr
    msg["Subject"] = subject or "Update on your quote request"
    msg.set_content(body)
    with smtplib.SMTP(host, port, timeout=15) as smtp:
        smtp.starttls()
        smtp.login(user, password)
        smtp.send_message(msg)


def send_webhook(payload: dict) -> None:
    url = os.environ["AUTOMATION_WEBHOOK_URL"]
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        if resp.status >= 300:
            raise RuntimeError(f"Webhook HTTP {resp.status}")


def process_queue(db_path: str | Path, live: bool = False) -> dict:
    init_db(db_path)
    now_iso = iso(utc_now())
    summary = {"sent": 0, "dry_run": 0, "cancelled": 0, "failed": 0}

    with get_conn(db_path) as conn:
        rows = conn.execute(
            """
            SELECT q.*, l.stage AS current_stage
            FROM queued_messages q
            JOIN leads l ON l.id = q.lead_id
            WHERE q.status = 'pending' AND q.send_after <= ?
            ORDER BY q.id ASC
            """,
            (now_iso,),
        ).fetchall()

        for row in rows:
            # Stop nurture sequences if the lead has already progressed
            if row["stop_if_stage_not"] and row["current_stage"] != row["stop_if_stage_not"]:
                conn.execute(
                    "UPDATE queued_messages SET status = 'cancelled' WHERE id = ?",
                    (row["id"],),
                )
                summary["cancelled"] += 1
                continue

            if not live:
                print(
                    f"[DRY-RUN] #{row['id']} ({row['sequence']}) {row['channel'].upper()} -> "
                    f"{row['recipient']}: {row['body']}"
                )
                conn.execute(
                    "UPDATE queued_messages SET status = 'dry_run_sent', sent_at = ? WHERE id = ?",
                    (now_iso, row["id"]),
                )
                log_activity(conn, row["lead_id"], f"dry_run_{row['channel']}", row["sequence"])
                summary["dry_run"] += 1
                continue

            try:
                if os.environ.get("AUTOMATION_WEBHOOK_URL"):
                    send_webhook(dict(row))
                elif row["channel"] == "sms":
                    send_sms_twilio(row["recipient"], row["body"])
                elif row["channel"] == "email":
                    send_email_smtp(row["recipient"], row["subject"], row["body"])
                else:
                    raise ValueError(f"Unsupported channel: {row['channel']}")

                conn.execute(
                    "UPDATE queued_messages SET status = 'sent', sent_at = ? WHERE id = ?",
                    (now_iso, row["id"]),
                )
                log_activity(conn, row["lead_id"], f"sent_{row['channel']}", row["sequence"])
                summary["sent"] += 1
            except Exception as exc:
                conn.execute(
                    "UPDATE queued_messages SET status = 'failed', error = ? WHERE id = ?",
                    (str(exc), row["id"]),
                )
                summary["failed"] += 1

    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Process due CRM automation messages.")
    parser.add_argument("--db", required=True, help="Path to SQLite crm.db")
    parser.add_argument("--live", action="store_true", help="Actually dispatch SMS/Email/Webhooks (default is dry-run)")
    args = parser.parse_args()

    result = process_queue(args.db, live=args.live)
    print(f"Automation runner complete: {result}")


if __name__ == "__main__":
    main()
