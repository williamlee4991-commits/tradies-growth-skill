# 6-Month Growth & Handover Playbook — Apex Ridge Roofing

**Owner:** Lachlan Brooks  
**Trade:** Roofing | **Region:** Melbourne (Essendon, Moonee Ponds, Strathmore, Pascoe Vale, Ascot Vale, Keilor East)  
**CRM Dashboard:** `http://localhost:8787`  
**Booking Link:** https://cal.com/apex-ridge-roofing/site-inspection  
**Google Review Link:** https://g.page/r/example-apex-ridge-roofing/review

---

## 1. 6-Month Growth Roadmap

| Phase | Months | Focus | Concrete Milestones |
| :--- | :--- | :--- | :--- |
| **Foundation** | Month 1 | Conversion & Tracking | Launch website + suburb/service pages, connect lead forms to CRM, enable <60s SMS/email speed-to-lead, optimize Google Business Profile. |
| **Traction** | Month 2–3 | Local Demand & Proof | Launch Google Search Ads (top 2 services) + Meta Before/After ads, publish 3 posts/week from content calendar, collect first 15+ new 5-star Google reviews. |
| **Authority** | Month 4–5 | Scale & Retargeting | Expand suburb landing pages, prune negative keywords weekly, launch Meta retargeting for website visitors, turn top 3 jobs into video case studies. |
| **Handover** | Month 6 | Team Independence | Train owner/admin on daily 15-min CRM workflow, weekly review & GBP checklist, and monthly ad ROI review. Full asset ownership transferred. |

---

## 2. Daily 15-Minute Operating Routine (Owner / Admin)

1. **8:00 AM — Check New Leads in CRM:** Call every `New Lead` within 5 minutes (even though automated SMS already fired).
2. **12:30 PM — Move Pipeline Stages:** Update leads to `Contacted`, `Quote Sent`, or `Won` so nurture sequences stop automatically once a customer replies or books.
3. **5:00 PM — Trigger Reviews for Finished Jobs:** Click **"Job Completed + Request Review"** on every finished job so the 3-step review sequence fires while the homeowner is happiest.

---

## 3. Weekly 45-Minute Growth Routine

- [ ] Capture **3 before/after photo pairs** + **1 short 30-second video clip** on jobsites.
- [ ] Post **1 Google Business Profile update** with a fresh jobsite photo.
- [ ] Publish **3 social posts** from `content/content_calendar_30d.md` + 1 SVG quote card.
- [ ] Reply to **100% of Google reviews** within 48 hours (include suburb + service keyword naturally).
- [ ] Check `GET /api/stats` in the CRM: review lead count, quote-to-win rate, and cost per booked job.

---

## 4. Target KPIs

| Metric | Target Benchmark |
| :--- | :--- |
| Lead response time (automated SMS) | < 60 seconds |
| Human callback time | < 15 minutes (business hours) |
| Website visitor → lead conversion | 5% – 12% |
| Quote → won job close rate | 35% – 50% |
| Completed job → Google review rate | 30%+ |
| New 5-star Google reviews / month | 5 – 10+ |

---

## 5. Handover Checklist (Month 6 Sign-Off)

- [ ] Domain registrar, DNS, and static site hosting credentials owned by Apex Ridge Roofing
- [ ] Google Business Profile primary ownership confirmed
- [ ] Google Ads & Meta Business Manager ad accounts owned by client
- [ ] SQLite CRM database (`crm.db`) backed up automatically (daily cron / cloud sync)
- [ ] Twilio SMS & SMTP credentials rotated and documented in `.env`
- [ ] Admin team completed walkthrough of CRM dashboard and automation runner
