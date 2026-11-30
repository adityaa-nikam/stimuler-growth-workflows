# Stimuler Growth Automation: Demo Day Checklist
*File: `demo-artifacts/demo_checklist.md`*  

Use this quick checklist to guide an interactive, 10-minute technical walkthrough:

---

### Phase A: Setup & Foundation (1 Minute)
- [ ] Open terminal in the repository root (`stimuler-growth-workflows/`).
- [ ] Confirm `TEST_MODE=true` in `.env` and `config/settings.example`.
- [ ] Run automated regression suite: `python scripts/verify_foundation.py` (Must output 5/5 PASSED).
- [ ] Run live credential diagnostics: `python scripts/test_live_credentials.py` (Verify Fireflies, Gemini, and Groq connectivity).

---

### Phase B: Meeting-to-Execution Walkthrough (3 Minutes)
- [ ] **Action Item vs. Calendar Event:** Run `python scripts/test_meeting_workflow.py`.
  - Point out that *"Configure 30 pilot licenses by Nov 20"* remained an action item.
  - Point out that *"Review meeting Dec 1 at 4:00 PM IST"* became a scheduled calendar event.
- [ ] **Uncertainty & Missing Data:** Inspect Fixture 2 (`meeting_02_latam_partnership.md`).
  - Demonstrate that Mateo Gomez's email was missing from raw notes, resulting in `to: []` and an uncertainty alert, with **zero hallucinated email addresses**.
- [ ] **Idempotency:** Show the n8n Data Table duplicate check (`ProcessedMeetings`), demonstrating that re-running the same meeting payload produces `DUPLICATE_SKIPPED`.

---

### Phase C: Email Intelligence & Guardrails (3 Minutes)
- [ ] **Inbound Triage & Brand Voice:** Run `python scripts/test_email_workflow.py`.
  - Show CodeRise Brazil B2B email triage (classified as `PARTNERSHIP_B2B`, high priority).
  - Show draft reply matching operator style (concise, bulleted, offering a 15-student pilot sandbox).
- [ ] **Billing Safeguard:** Inspect Fixture 4 (`email_04_support_subscription_refund.json`).
  - Show that Diego Alvarez's double-billing email triggered `CRITICAL_GUARDRAIL_NO_AUTO_REFUND_PROMISE`.
  - Show that zero unauthorized refund commitments were generated.
- [ ] **Non-Linear Lifecycle:** Walk through the 6-state machine:
  - `awaiting_approval` has `follow_up_deadline: null`.
  - Timer strictly starts on `sent`.
  - Early reply before deadline **suppresses** follow-up notifications.

---

### Phase D: Trend-to-Campaign Generation (3 Minutes)
- [ ] **Live 4-Country RSS Ingestion:** Run `python scripts/test_trend_workflow.py`.
  - Show real HTTP 200 responses from Google Trends RSS across India, Indonesia, Brazil, and Argentina.
- [ ] **Synthetic Data Hygiene:** Show that demo fixtures are explicitly tagged with `provenance: "synthetic_fixture"`, with zero fabricated view counts.
- [ ] **ICE Prioritization Math:** Show the 10 brainstormed campaign concepts and the transparent formula: $\text{ICE} = (\text{Impact} + \text{Confidence} + \text{Ease}) / 3$.
- [ ] **Generated Campaign Assets:** Inspect winning assets for *The 2-Second LatAm Tech Screen Drill*:
  - 3 Reel hooks (Pain, Data, Curiosity).
  - Complete 35-second scene-by-scene script.
  - 6-slide Instagram carousel educational outline.
  - Creator collaboration outreach with fictional demo persona.

