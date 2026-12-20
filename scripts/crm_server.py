#!/usr/bin/env python3
"""Zero-dependency SQLite CRM & Lead Automation HTTP server with built-in pipeline UI."""

from __future__ import annotations

import argparse
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from crm_db import (
    STAGES,
    create_lead,
    get_conn,
    init_db,
    iso,
    log_activity,
    trigger_review_sequence,
    utc_now,
)

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Tradies Growth CRM</title>
  <style>
    body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #F1F5F9; color: #0F172A; }
    header { background: #0F2942; color: #fff; padding: 16px 24px; display: flex; justify-content: space-between; align-items: center; }
    header h1 { margin: 0; font-size: 1.2rem; }
    .wrap { max-width: 1200px; margin: 24px auto; padding: 0 20px; }
    .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 14px; margin-bottom: 24px; }
    .stat { background: #fff; padding: 16px; border-radius: 10px; border: 1px solid #E2E8F0; }
    .stat .label { font-size: 0.8rem; color: #64748B; text-transform: uppercase; font-weight: 700; }
    .stat .val { font-size: 1.6rem; font-weight: 800; margin-top: 4px; color: #0F2942; }
    .panel { background: #fff; border-radius: 10px; border: 1px solid #E2E8F0; padding: 20px; margin-bottom: 20px; overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; font-size: 0.9rem; }
    th, td { text-align: left; padding: 10px 12px; border-bottom: 1px solid #E2E8F0; }
    th { font-size: 0.78rem; text-transform: uppercase; color: #64748B; }
    select, input, button { padding: 6px 10px; border-radius: 6px; border: 1px solid #CBD5E1; font-size: 0.85rem; }
    button { background: #0F2942; color: #fff; border: none; cursor: pointer; font-weight: 600; }
    button.accent { background: #F59E0B; color: #111827; }
    button:hover { opacity: 0.9; }
    .add-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; }
  </style>
</head>
<body>
  <header>
    <h1 id="biz-title">Tradies Growth CRM</h1>
    <button class="accent" onclick="refreshAll()">Refresh</button>
  </header>
  <div class="wrap">
    <div class="stats" id="stats"></div>

    <div class="panel">
      <h3 style="margin-top:0;">Add Manual Lead</h3>
      <form id="manual-lead" class="add-grid">
        <input name="name" placeholder="Full Name *" required />
        <input name="phone" placeholder="Phone *" required />
        <input name="email" placeholder="Email" />
        <input name="suburb" placeholder="Suburb" />
        <input name="service" placeholder="Service" />
        <button type="submit" class="accent">+ Add Lead</button>
      </form>
    </div>

    <div class="panel">
      <h3 style="margin-top:0;">Lead Pipeline</h3>
      <table>
        <thead>
          <tr><th>ID</th><th>Client</th><th>Suburb / Service</th><th>Source</th><th>Est. Value</th><th>Stage</th><th>Actions</th></tr>
        </thead>
        <tbody id="leads-body"></tbody>
      </table>
    </div>

    <div class="panel">
      <h3 style="margin-top:0;">Queued Automation Messages (SMS / Email)</h3>
      <table>
        <thead>
          <tr><th>ID</th><th>Lead</th><th>Sequence</th><th>Channel</th><th>Recipient</th><th>Status</th><th>Send After</th></tr>
        </thead>
        <tbody id="msg-body"></tbody>
      </table>
    </div>
  </div>
  <script>
    const STAGES = __STAGES_JSON__;
    async function refreshAll() {
      const [stats, leads, msgs] = await Promise.all([
        fetch('/api/stats').then(r => r.json()),
        fetch('/api/leads').then(r => r.json()),
        fetch('/api/messages').then(r => r.json())
      ]);
      document.getElementById('biz-title').textContent = stats.business_name + ' — Growth CRM';
      document.getElementById('stats').innerHTML = `
        <div class="stat"><div class="label">Total Leads</div><div class="val">${stats.total_leads}</div></div>
        <div class="stat"><div class="label">Pipeline Value</div><div class="val">$${Math.round(stats.pipeline_value).toLocaleString()}</div></div>
        <div class="stat"><div class="label">Won / Completed</div><div class="val">${stats.won_count}</div></div>
        <div class="stat"><div class="label">Pending Automations</div><div class="val">${stats.pending_messages}</div></div>
      `;
      document.getElementById('leads-body').innerHTML = leads.map(l => `
        <tr>
          <td>#${l.id}</td>
          <td><strong>${l.name}</strong><br/><small>${l.phone} ${l.email ? '• ' + l.email : ''}</small></td>
          <td>${l.suburb || '-'}<br/><small>${l.service || '-'}</small></td>
          <td>${l.utm_source}</td>
          <td>$${Math.round(l.estimated_value || 0).toLocaleString()}</td>
          <td>
            <select onchange="updateStage(${l.id}, this.value)">
              ${STAGES.map(s => `<option value="${s}" ${s === l.stage ? 'selected' : ''}>${s}</option>`).join('')}
            </select>
          </td>
          <td><button class="accent" onclick="requestReview(${l.id})">Request Review</button></td>
        </tr>
      `).join('');
      document.getElementById('msg-body').innerHTML = msgs.slice(0, 25).map(m => `
        <tr>
          <td>#${m.id}</td><td>#${m.lead_id}</td><td>${m.sequence}</td><td>${m.channel.toUpperCase()}</td>
          <td>${m.recipient}</td><td><strong>${m.status}</strong></td><td>${m.send_after}</td>
        </tr>
      `).join('');
    }
    async function updateStage(id, stage) {
      await fetch('/api/leads/' + id, {
        method: 'PATCH', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ stage })
      });
      refreshAll();
    }
    async function requestReview(id) {
      await fetch('/api/leads/' + id + '/request-review', { method: 'POST' });
      refreshAll();
    }
    document.getElementById('manual-lead').addEventListener('submit', async (e) => {
      e.preventDefault();
      const data = Object.fromEntries(new FormData(e.target).entries());
      await fetch('/api/leads', {
        method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
      });
      e.target.reset();
      refreshAll();
    });
    refreshAll();
  </script>
</body>
</html>
"""


def dispatch_request(
    method: str, path: str, body: dict | None, db_path: Path, cfg: dict
) -> tuple[int, str, object]:
    """Pure request router returning (status_code, content_type, payload)."""
    clean_path = urlparse(path).path
    data = body or {}

    if method == "GET":
        if clean_path in ("/", "/index.html"):
            html_doc = DASHBOARD_HTML.replace("__STAGES_JSON__", json.dumps(STAGES))
            return 200, "text/html; charset=utf-8", html_doc
        if clean_path == "/api/leads":
            with get_conn(db_path) as conn:
                rows = [dict(r) for r in conn.execute("SELECT * FROM leads ORDER BY id DESC").fetchall()]
            return 200, "application/json", rows
        if clean_path == "/api/messages":
            with get_conn(db_path) as conn:
                rows = [dict(r) for r in conn.execute("SELECT * FROM queued_messages ORDER BY id DESC").fetchall()]
            return 200, "application/json", rows
        if clean_path == "/api/stats":
            with get_conn(db_path) as conn:
                total = conn.execute("SELECT COUNT(*) FROM leads").fetchone()[0]
                pipeline = conn.execute(
                    "SELECT COALESCE(SUM(estimated_value), 0) FROM leads WHERE stage NOT IN ('Lost')"
                ).fetchone()[0]
                won = conn.execute(
                    "SELECT COUNT(*) FROM leads WHERE stage IN ('Won', 'Job Completed', 'Review Requested')"
                ).fetchone()[0]
                pending = conn.execute(
                    "SELECT COUNT(*) FROM queued_messages WHERE status = 'pending'"
                ).fetchone()[0]
            return 200, "application/json", {
                "business_name": cfg.get("business_name", "Tradies Growth"),
                "total_leads": total,
                "pipeline_value": pipeline,
                "won_count": won,
                "pending_messages": pending,
            }
        return 404, "application/json", {"error": "Not found"}

    if method == "POST":
        if clean_path == "/api/leads":
            try:
                return 201, "application/json", create_lead(db_path, data, cfg)
            except ValueError as exc:
                return 400, "application/json", {"error": str(exc)}

        m_rev = re.fullmatch(r"/api/leads/(\d+)/request-review", clean_path)
        if m_rev:
            try:
                return 200, "application/json", trigger_review_sequence(db_path, int(m_rev.group(1)), cfg)
            except KeyError as exc:
                return 404, "application/json", {"error": str(exc)}

        m_book = re.fullmatch(r"/api/leads/(\d+)/book", clean_path)
        if m_book:
            lead_id = int(m_book.group(1))
            booked_at = str(data.get("booked_at") or iso(utc_now()))
            with get_conn(db_path) as conn:
                cur = conn.execute(
                    "UPDATE leads SET booked_at = ?, stage = 'Contacted', updated_at = ? WHERE id = ?",
                    (booked_at, iso(utc_now()), lead_id),
                )
                if cur.rowcount == 0:
                    return 404, "application/json", {"error": "Lead not found"}
                log_activity(conn, lead_id, "appointment_booked", booked_at)
                row = dict(conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone())
            return 200, "application/json", row

        return 404, "application/json", {"error": "Not found"}

    if method == "PATCH":
        m = re.fullmatch(r"/api/leads/(\d+)", clean_path)
        if not m:
            return 404, "application/json", {"error": "Not found"}
        lead_id = int(m.group(1))
        updates = []
        params = []
        for field in ("stage", "notes", "estimated_value", "suburb", "service"):
            if field in data:
                if field == "stage" and data[field] not in STAGES:
                    return 400, "application/json", {"error": f"Invalid stage. Use one of: {STAGES}"}
                updates.append(f"{field} = ?")
                params.append(data[field])
        if not updates:
            return 400, "application/json", {"error": "No valid fields to update"}
        updates.append("updated_at = ?")
        params.append(iso(utc_now()))
        params.append(lead_id)

        with get_conn(db_path) as conn:
            cur = conn.execute(f"UPDATE leads SET {', '.join(updates)} WHERE id = ?", params)
            if cur.rowcount == 0:
                return 404, "application/json", {"error": "Lead not found"}
            log_activity(conn, lead_id, "lead_updated", json.dumps(data))
            row = dict(conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone())
        return 200, "application/json", row

    return 405, "application/json", {"error": "Method not allowed"}


def make_handler(db_path: Path, cfg: dict):
    class CRMHandler(BaseHTTPRequestHandler):
        def _cors(self) -> None:
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, PATCH, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")

        def _read_json(self) -> dict:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0:
                return {}
            return json.loads(self.rfile.read(length).decode("utf-8"))

        def _handle(self, method: str) -> None:
            body = self._read_json() if method in ("POST", "PATCH") else None
            status, ctype, payload = dispatch_request(method, self.path, body, db_path, cfg)
            raw = (
                payload.encode("utf-8")
                if isinstance(payload, str)
                else json.dumps(payload).encode("utf-8")
            )
            self.send_response(status)
            self._cors()
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_OPTIONS(self) -> None:
            self.send_response(204)
            self._cors()
            self.end_headers()

        def do_GET(self) -> None:
            self._handle("GET")

        def do_POST(self) -> None:
            self._handle("POST")

        def do_PATCH(self) -> None:
            self._handle("PATCH")

        def log_message(self, fmt: str, *args) -> None:
            pass

    return CRMHandler


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Tradies Growth CRM & Automation server.")
    parser.add_argument("--config", required=True, help="Path to business.json")
    parser.add_argument("--db", required=True, help="Path to SQLite crm.db")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host")
    parser.add_argument("--port", type=int, default=8787, help="Bind port")
    args = parser.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    db_path = Path(args.db)
    init_db(db_path)

    server = ThreadingHTTPServer((args.host, args.port), make_handler(db_path, cfg))
    print(f"Tradies Growth CRM running at http://{args.host}:{args.port} (DB: {db_path})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down CRM server.")
        server.server_close()


if __name__ == "__main__":
    main()
