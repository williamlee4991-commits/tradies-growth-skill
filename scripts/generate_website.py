#!/usr/bin/env python3
"""Generate a mobile-first, conversion-focused trade website with lead capture and local SEO pages."""

import argparse
import html
import json
import re
from pathlib import Path


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def esc(val: object) -> str:
    return html.escape(str(val or ""), quote=True)


def build_json_ld(cfg: dict) -> str:
    testimonials = cfg.get("testimonials", [])
    avg_rating = (
        round(sum(t.get("rating", 5) for t in testimonials) / len(testimonials), 1)
        if testimonials
        else 5.0
    )
    local_business = {
        "@context": "https://schema.org",
        "@type": cfg.get("schema_type", "HomeAndConstructionBusiness"),
        "name": cfg["business_name"],
        "description": cfg.get("tagline", ""),
        "url": cfg.get("website_url", ""),
        "telephone": cfg.get("phone", ""),
        "email": cfg.get("email", ""),
        "address": {
            "@type": "PostalAddress",
            "streetAddress": cfg.get("street_address", ""),
            "addressLocality": cfg.get("city", ""),
            "addressRegion": cfg.get("state", ""),
            "postalCode": cfg.get("postcode", ""),
            "addressCountry": cfg.get("country", "AU"),
        },
        "areaServed": [
            {"@type": "Place", "name": f"{suburb}, {cfg.get('city', '')}"}
            for suburb in cfg.get("service_areas", [])
        ],
        "openingHours": cfg.get("hours", ""),
        "aggregateRating": {
            "@type": "AggregateRating",
            "ratingValue": str(avg_rating),
            "reviewCount": str(max(len(testimonials), 1)),
        },
    }

    faqs = cfg.get("faqs", [])
    faq_schema = None
    if faqs:
        faq_schema = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": item["q"],
                    "acceptedAnswer": {"@type": "Answer", "text": item["a"]},
                }
                for item in faqs
            ],
        }

    blocks = [
        f'<script type="application/ld+json">\n{json.dumps(local_business, indent=2)}\n</script>'
    ]
    if faq_schema:
        blocks.append(
            f'<script type="application/ld+json">\n{json.dumps(faq_schema, indent=2)}\n</script>'
        )
    return "\n".join(blocks)


def render_css(cfg: dict) -> str:
    brand = cfg.get("brand", {})
    primary = brand.get("primary_color", "#0F2942")
    accent = brand.get("accent_color", "#F59E0B")
    bg = brand.get("background_color", "#F8FAFC")
    return f""":root {{
  --primary: {primary};
  --accent: {accent};
  --bg: {bg};
  --text: #0F172A;
  --muted: #475569;
  --card: #FFFFFF;
  --border: #E2E8F0;
  --radius: 12px;
}}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
  color: var(--text);
  background: var(--bg);
  line-height: 1.6;
  padding-bottom: 72px;
}}
a {{ color: inherit; text-decoration: none; }}
.container {{ max-width: 1120px; margin: 0 auto; padding: 0 20px; }}
.topbar {{
  background: var(--primary);
  color: #fff;
  padding: 14px 0;
  position: sticky;
  top: 0;
  z-index: 40;
  box-shadow: 0 2px 10px rgba(0,0,0,0.08);
}}
.topbar-inner {{ display: flex; align-items: center; justify-content: space-between; gap: 16px; }}
.brand {{ font-weight: 800; font-size: 1.15rem; letter-spacing: -0.02em; }}
.nav-links {{ display: flex; gap: 20px; font-size: 0.95rem; align-items: center; }}
.btn {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 12px 20px;
  border-radius: 8px;
  font-weight: 700;
  cursor: pointer;
  border: none;
  transition: transform 0.12s ease, opacity 0.12s ease;
}}
.btn:hover {{ opacity: 0.92; transform: translateY(-1px); }}
.btn-accent {{ background: var(--accent); color: #111827; }}
.btn-outline {{ background: transparent; border: 2px solid #fff; color: #fff; }}
.btn-primary {{ background: var(--primary); color: #fff; }}
.hero {{
  background: linear-gradient(135deg, var(--primary) 0%, #1E3A5F 100%);
  color: #fff;
  padding: 56px 0 64px;
}}
.hero-grid {{ display: grid; grid-template-columns: 1.2fr 1fr; gap: 36px; align-items: start; }}
.hero h1 {{ font-size: clamp(2rem, 4vw, 3rem); line-height: 1.15; margin: 0 0 16px; }}
.hero p {{ font-size: 1.1rem; color: #E2E8F0; margin: 0 0 24px; }}
.badges {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 20px; }}
.badge {{
  background: rgba(255,255,255,0.12);
  border: 1px solid rgba(255,255,255,0.22);
  padding: 6px 12px;
  border-radius: 999px;
  font-size: 0.85rem;
  font-weight: 600;
}}
.lead-card {{
  background: var(--card);
  color: var(--text);
  padding: 24px;
  border-radius: var(--radius);
  box-shadow: 0 20px 40px rgba(0,0,0,0.2);
}}
.lead-card h2 {{ margin: 0 0 6px; font-size: 1.35rem; }}
.lead-card .sub {{ color: var(--muted); font-size: 0.9rem; margin: 0 0 16px; }}
.field {{ margin-bottom: 12px; }}
.field label {{ display: block; font-size: 0.85rem; font-weight: 600; margin-bottom: 4px; }}
.field input, .field select, .field textarea {{
  width: 100%;
  padding: 10px 12px;
  border: 1px solid var(--border);
  border-radius: 8px;
  font-size: 0.95rem;
  font-family: inherit;
}}
.form-status {{ margin-top: 12px; font-size: 0.9rem; font-weight: 600; }}
.form-status.ok {{ color: #047857; }}
.form-status.err {{ color: #B91C1C; }}
section {{ padding: 56px 0; }}
.section-title {{ font-size: 1.85rem; margin: 0 0 8px; }}
.section-sub {{ color: var(--muted); margin: 0 0 28px; }}
.grid-3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 20px; }}
.grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 20px; }}
.card {{
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 22px;
}}
.card h3 {{ margin: 0 0 8px; }}
.price-tag {{ color: var(--primary); font-weight: 700; font-size: 0.95rem; margin-top: 12px; }}
.estimator {{
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 28px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
  align-items: center;
}}
.estimate-box {{
  background: var(--bg);
  border: 2px dashed var(--primary);
  border-radius: var(--radius);
  padding: 24px;
  text-align: center;
}}
.estimate-range {{ font-size: 2rem; font-weight: 800; color: var(--primary); margin: 8px 0; }}
.stars {{ color: #F59E0B; letter-spacing: 2px; margin-bottom: 8px; }}
.ba-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 12px; }}
.ba-box {{ background: var(--bg); padding: 12px; border-radius: 8px; font-size: 0.9rem; }}
.ba-label {{ font-weight: 700; font-size: 0.75rem; text-transform: uppercase; color: var(--muted); }}
.area-pills {{ display: flex; flex-wrap: wrap; gap: 10px; }}
.area-pill {{
  background: var(--card);
  border: 1px solid var(--border);
  padding: 8px 14px;
  border-radius: 999px;
  font-weight: 600;
  font-size: 0.9rem;
}}
.area-pill:hover {{ border-color: var(--primary); color: var(--primary); }}
details {{
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 16px 20px;
  margin-bottom: 12px;
}}
summary {{ font-weight: 700; cursor: pointer; }}
footer {{
  background: var(--primary);
  color: #CBD5E1;
  padding: 40px 0;
  font-size: 0.9rem;
}}
.mobile-bar {{
  display: none;
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: var(--primary);
  padding: 10px 16px;
  gap: 10px;
  z-index: 50;
  box-shadow: 0 -4px 16px rgba(0,0,0,0.18);
}}
.mobile-bar a {{ flex: 1; text-align: center; }}
@media (max-width: 820px) {{
  .hero-grid, .estimator, .ba-grid {{ grid-template-columns: 1fr; }}
  .nav-links {{ display: none; }}
  .mobile-bar {{ display: flex; }}
}}
"""


def render_js(cfg: dict) -> str:
    services_data = {
        s["name"]: {"min": s.get("price_min", 500), "max": s.get("price_max", 5000)}
        for s in cfg.get("services", [])
    }
    config_json = json.dumps(
        {
            "crmApiUrl": cfg.get("crm_api_url", "http://localhost:8787/api/leads"),
            "bookingUrl": cfg.get("booking_url", ""),
            "phone": cfg.get("phone", ""),
            "services": services_data,
        },
        indent=2,
    )
    return f"""const TRADIE_CONFIG = {config_json};

function getUtmParams() {{
  const params = new URLSearchParams(window.location.search);
  return {{
    utm_source: params.get("utm_source") || "direct",
    utm_medium: params.get("utm_medium") || "website",
    utm_campaign: params.get("utm_campaign") || "organic",
    landing_page: window.location.pathname
  }};
}}

function initEstimator() {{
  const svcEl = document.getElementById("est-service");
  const sizeEl = document.getElementById("est-size");
  const outEl = document.getElementById("est-output");
  if (!svcEl || !sizeEl || !outEl) return;

  const multipliers = {{ small: 0.85, medium: 1.0, large: 1.35 }};
  const update = () => {{
    const svc = TRADIE_CONFIG.services[svcEl.value] || {{ min: 500, max: 3000 }};
    const mult = multipliers[sizeEl.value] || 1.0;
    const low = Math.round((svc.min * mult) / 50) * 50;
    const high = Math.round((svc.max * mult) / 50) * 50;
    outEl.textContent = `$${{low.toLocaleString()}} – $${{high.toLocaleString()}}`;
  }};
  svcEl.addEventListener("change", update);
  sizeEl.addEventListener("change", update);
  update();
}}

function initLeadForms() {{
  document.querySelectorAll("form[data-lead-form]").forEach((form) => {{
    form.addEventListener("submit", async (e) => {{
      e.preventDefault();
      const statusEl = form.querySelector(".form-status");
      const btn = form.querySelector("button[type='submit']");
      const data = Object.fromEntries(new FormData(form).entries());

      if (!data.name || !data.phone) {{
        statusEl.className = "form-status err";
        statusEl.textContent = "Please enter your name and phone number.";
        return;
      }}

      btn.disabled = true;
      btn.textContent = "Sending...";
      const payload = {{ ...data, ...getUtmParams() }};

      try {{
        const res = await fetch(TRADIE_CONFIG.crmApiUrl, {{
          method: "POST",
          headers: {{ "Content-Type": "application/json" }},
          body: JSON.stringify(payload)
        }});
        if (!res.ok) throw new Error("CRM returned " + res.status);
        form.reset();
        statusEl.className = "form-status ok";
        statusEl.innerHTML =
          "Quote request received! We'll be in touch shortly. " +
          (TRADIE_CONFIG.bookingUrl
            ? `<a href="${{TRADIE_CONFIG.bookingUrl}}" target="_blank" style="text-decoration:underline;">Book an inspection slot now &rarr;</a>`
            : "");
      }} catch (err) {{
        statusEl.className = "form-status err";
        statusEl.innerHTML =
          `Could not reach the booking server right now. Please call us directly on <a href="tel:${{TRADIE_CONFIG.phone}}" style="text-decoration:underline;">${{TRADIE_CONFIG.phone}}</a>.`;
      }} finally {{
        btn.disabled = false;
        btn.textContent = "Get My Free Quote";
      }}
    }});
  }});
}}

document.addEventListener("DOMContentLoaded", () => {{
  initEstimator();
  initLeadForms();
}});
"""


def render_lead_form(cfg: dict, default_service: str = "", default_suburb: str = "") -> str:
    options = []
    for svc in cfg.get("services", []):
        sel = " selected" if svc["name"] == default_service else ""
        options.append(f'<option value="{esc(svc["name"])}"{sel}>{esc(svc["name"])}</option>')
    return f"""<div class="lead-card" id="quote">
  <h2>Request Your Free Quote</h2>
  <p class="sub">Fast local response &bull; Fixed-price written quote &bull; No obligation</p>
  <form data-lead-form>
    <div class="field">
      <label for="lead-name">Full Name *</label>
      <input id="lead-name" name="name" type="text" required placeholder="e.g. Alex Taylor" />
    </div>
    <div class="field">
      <label for="lead-phone">Mobile Phone *</label>
      <input id="lead-phone" name="phone" type="tel" required placeholder="e.g. 0412 345 678" />
    </div>
    <div class="field">
      <label for="lead-email">Email</label>
      <input id="lead-email" name="email" type="email" placeholder="alex@example.com" />
    </div>
    <div class="field">
      <label for="lead-suburb">Suburb *</label>
      <input id="lead-suburb" name="suburb" type="text" required value="{esc(default_suburb)}" placeholder="e.g. {esc(cfg.get('service_areas', ['Local'])[0])}" />
    </div>
    <div class="field">
      <label for="lead-service">Service Needed</label>
      <select id="lead-service" name="service">{"".join(options)}</select>
    </div>
    <div class="field">
      <label for="lead-notes">Brief Job Details</label>
      <textarea id="lead-notes" name="notes" rows="2" placeholder="Tell us about your job or urgency..."></textarea>
    </div>
    <button type="submit" class="btn btn-accent" style="width:100%;">Get My Free Quote</button>
    <div class="form-status" aria-live="polite"></div>
  </form>
</div>"""


def render_page_shell(
    cfg: dict,
    title: str,
    meta_desc: str,
    body_html: str,
    asset_prefix: str = "",
    json_ld: str = "",
) -> str:
    phone_href = re.sub(r"[^+\d]", "", cfg.get("phone", ""))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(meta_desc)}" />
  <link rel="stylesheet" href="{asset_prefix}styles.css" />
  {json_ld}
</head>
<body>
  <header class="topbar">
    <div class="container topbar-inner">
      <a class="brand" href="{asset_prefix}index.html">{esc(cfg['business_name'])}</a>
      <nav class="nav-links">
        <a href="{asset_prefix}index.html#services">Services</a>
        <a href="{asset_prefix}index.html#estimator">Instant Estimate</a>
        <a href="{asset_prefix}index.html#projects">Projects</a>
        <a href="{asset_prefix}index.html#reviews">Reviews</a>
        <a class="btn btn-accent" href="tel:{esc(phone_href)}">Call {esc(cfg['phone'])}</a>
      </nav>
    </div>
  </header>

  {body_html}

  <footer>
    <div class="container">
      <strong>{esc(cfg['business_name'])}</strong> &bull; {esc(cfg.get('street_address', ''))}, {esc(cfg.get('city', ''))} {esc(cfg.get('state', ''))} {esc(cfg.get('postcode', ''))}<br />
      Phone: <a href="tel:{esc(phone_href)}">{esc(cfg['phone'])}</a> &bull; Email: <a href="mailto:{esc(cfg.get('email', ''))}">{esc(cfg.get('email', ''))}</a><br />
      {esc(cfg.get('license_number', ''))} {(' &bull; ABN ' + esc(cfg['abn'])) if cfg.get('abn') else ''} &bull; {esc(cfg.get('hours', ''))}
    </div>
  </footer>

  <div class="mobile-bar">
    <a class="btn btn-outline" href="tel:{esc(phone_href)}">Call Now</a>
    <a class="btn btn-accent" href="#quote">Free Quote</a>
  </div>

  <script src="{asset_prefix}lead-capture.js"></script>
</body>
</html>
"""


def generate_index(cfg: dict) -> str:
    phone_href = re.sub(r"[^+\d]", "", cfg.get("phone", ""))
    services_html = []
    est_options = []
    for svc in cfg.get("services", []):
        est_options.append(f'<option value="{esc(svc["name"])}">{esc(svc["name"])}</option>')
        services_html.append(
            f"""<div class="card">
  <h3><a href="services/{esc(svc['slug'])}.html">{esc(svc['name'])}</a></h3>
  <p>{esc(svc.get('short_desc', ''))}</p>
  <div class="price-tag">Typical range: ${svc.get('price_min', 0):,} – ${svc.get('price_max', 0):,} {esc(svc.get('unit', ''))}</div>
</div>"""
        )

    projects_html = []
    for proj in cfg.get("projects", []):
        projects_html.append(
            f"""<div class="card">
  <h3>{esc(proj['title'])}</h3>
  <div style="color:var(--muted);font-size:0.9rem;">{esc(proj.get('suburb', ''))} &bull; {esc(proj.get('service', ''))} &bull; Completed in {esc(proj.get('duration', ''))}</div>
  <div class="ba-grid">
    <div class="ba-box"><div class="ba-label">Before</div>{esc(proj.get('before_summary', ''))}</div>
    <div class="ba-box"><div class="ba-label">After</div>{esc(proj.get('after_summary', ''))}</div>
  </div>
</div>"""
        )

    reviews_html = []
    for rev in cfg.get("testimonials", []):
        stars = "&#9733;" * int(rev.get("rating", 5))
        reviews_html.append(
            f"""<div class="card">
  <div class="stars">{stars}</div>
  <p>&ldquo;{esc(rev['quote'])}&rdquo;</p>
  <strong>{esc(rev['author'])}</strong> &bull; <span style="color:var(--muted);">{esc(rev.get('suburb', ''))} ({esc(rev.get('service', ''))})</span>
</div>"""
        )

    areas_html = [
        f'<a class="area-pill" href="areas/{slugify(suburb)}.html">{esc(suburb)}</a>'
        for suburb in cfg.get("service_areas", [])
    ]

    faqs_html = [
        f"<details><summary>{esc(f['q'])}</summary><p>{esc(f['a'])}</p></details>"
        for f in cfg.get("faqs", [])
    ]

    body = f"""<section class="hero">
    <div class="container hero-grid">
      <div>
        <h1>{esc(cfg.get('tagline', cfg['business_name']))}</h1>
        <p>Local {esc(cfg['trade'].lower())} specialists serving {esc(cfg['city'])} and surrounding suburbs for {esc(cfg.get('years_in_business', 10))}+ years. Upfront pricing, reliable arrival times, and {esc(cfg.get('guarantee', 'guaranteed workmanship'))}.</p>
        <div style="display:flex;gap:12px;flex-wrap:wrap;">
          <a class="btn btn-accent" href="tel:{esc(phone_href)}">Call {esc(cfg['phone'])}</a>
          <a class="btn btn-outline" href="#estimator">Try Instant Estimator</a>
        </div>
        <div class="badges">
          <span class="badge">{esc(cfg.get('license_number', 'Licensed & Insured'))}</span>
          <span class="badge">{esc(cfg.get('guarantee', 'Workmanship Warranty'))}</span>
          <span class="badge">5-Star Local Reviews</span>
        </div>
      </div>
      {render_lead_form(cfg)}
    </div>
  </section>

  <section id="services">
    <div class="container">
      <h2 class="section-title">Our {esc(cfg['trade'])} Services</h2>
      <p class="section-sub">Fixed-price quotes and premium materials across {esc(cfg['city'])}.</p>
      <div class="grid-3">{"".join(services_html)}</div>
    </div>
  </section>

  <section id="estimator" style="background:#fff;border-top:1px solid var(--border);border-bottom:1px solid var(--border);">
    <div class="container">
      <h2 class="section-title">Instant Ballpark Quote Estimator</h2>
      <p class="section-sub">Get a rough price guide in seconds before booking a free on-site inspection.</p>
      <div class="estimator">
        <div>
          <div class="field">
            <label for="est-service">Select Service</label>
            <select id="est-service">{"".join(est_options)}</select>
          </div>
          <div class="field">
            <label for="est-size">Property / Job Size</label>
            <select id="est-size">
              <option value="small">Small (Unit / Minor Job)</option>
              <option value="medium" selected>Medium (Standard 3-Bed Home)</option>
              <option value="large">Large (4+ Bed / Complex Job)</option>
            </select>
          </div>
        </div>
        <div class="estimate-box">
          <div style="font-size:0.85rem;font-weight:700;text-transform:uppercase;color:var(--muted);">Estimated Range</div>
          <div class="estimate-range" id="est-output">$0 – $0</div>
          <a class="btn btn-primary" href="#quote">Lock In Exact Fixed Quote</a>
        </div>
      </div>
    </div>
  </section>

  <section id="projects">
    <div class="container">
      <h2 class="section-title">Recent Local Projects</h2>
      <p class="section-sub">Real before-and-after results for homeowners near you.</p>
      <div class="grid-2">{"".join(projects_html)}</div>
    </div>
  </section>

  <section id="reviews" style="background:#fff;border-top:1px solid var(--border);border-bottom:1px solid var(--border);">
    <div class="container">
      <h2 class="section-title">What Local Homeowners Say</h2>
      <p class="section-sub">Verified feedback from customers across {esc(cfg['city'])}.</p>
      <div class="grid-3">{"".join(reviews_html)}</div>
    </div>
  </section>

  <section id="areas">
    <div class="container">
      <h2 class="section-title">Areas We Service</h2>
      <p class="section-sub">Dedicated local teams across {esc(cfg['city'])} and neighbouring suburbs.</p>
      <div class="area-pills">{"".join(areas_html)}</div>
    </div>
  </section>

  <section id="faq">
    <div class="container">
      <h2 class="section-title">Frequently Asked Questions</h2>
      {"".join(faqs_html)}
    </div>
  </section>"""

    return render_page_shell(
        cfg=cfg,
        title=f"{cfg['business_name']} | {cfg['trade']} in {cfg['city']}",
        meta_desc=cfg.get("tagline", ""),
        body_html=body,
        asset_prefix="",
        json_ld=build_json_ld(cfg),
    )


def generate_service_page(cfg: dict, svc: dict) -> str:
    body = f"""<section class="hero">
    <div class="container hero-grid">
      <div>
        <h1>{esc(svc['name'])} in {esc(cfg['city'])}</h1>
        <p>{esc(svc.get('short_desc', ''))}</p>
        <p><strong>Typical investment:</strong> ${svc.get('price_min', 0):,} – ${svc.get('price_max', 0):,} {esc(svc.get('unit', ''))}</p>
        <div class="badges">
          <span class="badge">{esc(cfg.get('license_number', 'Licensed & Insured'))}</span>
          <span class="badge">{esc(cfg.get('guarantee', 'Workmanship Guarantee'))}</span>
        </div>
      </div>
      {render_lead_form(cfg, default_service=svc['name'])}
    </div>
  </section>"""
    return render_page_shell(
        cfg=cfg,
        title=f"{svc['name']} {cfg['city']} | {cfg['business_name']}",
        meta_desc=f"{svc.get('short_desc', '')} Serving {cfg['city']} and surrounding suburbs.",
        body_html=body,
        asset_prefix="../",
    )


def generate_area_page(cfg: dict, suburb: str) -> str:
    svc_items = "".join(
        f'<li><strong><a href="../services/{esc(s["slug"])}.html">{esc(s["name"])}</a>:</strong> {esc(s.get("short_desc", ""))}</li>'
        for s in cfg.get("services", [])
    )
    body = f"""<section class="hero">
    <div class="container hero-grid">
      <div>
        <h1>Local {esc(cfg['trade'])} in {esc(suburb)}</h1>
        <p>{esc(cfg['business_name'])} provides fast, fixed-price {esc(cfg['trade'].lower())} across {esc(suburb)} and greater {esc(cfg['city'])}.</p>
        <ul>{svc_items}</ul>
      </div>
      {render_lead_form(cfg, default_suburb=suburb)}
    </div>
  </section>"""
    return render_page_shell(
        cfg=cfg,
        title=f"{cfg['trade']} in {suburb} | {cfg['business_name']}",
        meta_desc=f"Trusted local {cfg['trade'].lower()} services in {suburb}, {cfg['city']}. Free quotes and {cfg.get('guarantee', 'guaranteed work')}.",
        body_html=body,
        asset_prefix="../",
    )


def generate_site(cfg: dict, out_dir: Path) -> list[str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "services").mkdir(exist_ok=True)
    (out_dir / "areas").mkdir(exist_ok=True)

    (out_dir / "styles.css").write_text(render_css(cfg), encoding="utf-8")
    (out_dir / "lead-capture.js").write_text(render_js(cfg), encoding="utf-8")
    (out_dir / "index.html").write_text(generate_index(cfg), encoding="utf-8")

    urls = ["/"]
    for svc in cfg.get("services", []):
        rel = f"services/{svc['slug']}.html"
        (out_dir / rel).write_text(generate_service_page(cfg, svc), encoding="utf-8")
        urls.append(f"/{rel}")

    for suburb in cfg.get("service_areas", []):
        rel = f"areas/{slugify(suburb)}.html"
        (out_dir / rel).write_text(generate_area_page(cfg, suburb), encoding="utf-8")
        urls.append(f"/{rel}")

    base = cfg.get("website_url", "https://example.com").rstrip("/")
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(f"  <url><loc>{base}{u}</loc></url>" for u in urls)
        + "\n</urlset>\n"
    )
    (out_dir / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (out_dir / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n", encoding="utf-8"
    )
    return urls


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate trade business static website.")
    parser.add_argument("--config", required=True, help="Path to business.json")
    parser.add_argument("--output", required=True, help="Output directory for website")
    args = parser.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    urls = generate_site(cfg, Path(args.output))
    print(f"Generated website ({len(urls)} pages) in {args.output}")


if __name__ == "__main__":
    main()
