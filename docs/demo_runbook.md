# Stimuler Growth Automation: Controlled Demo Runbook
*File: `docs/demo_runbook.md`*  
*Target Audience: Technical Interviewers, Growth Team Reviewers, Engineering Evaluators*  
*Safety Protocol: `TEST_MODE=true` Enforced (Zero External Mutations)*  

---

## 1. Demo Overview & Safety Architecture

This runbook guides a step-by-step, interactive demonstration of all three Stimuler connected growth automation workflows. 

### Core Safety Guarantee:
* Throughout this demonstration, **`TEST_MODE=true` is strictly maintained**.
* **Zero External Mutations:** No actual emails are sent, no attendee calendars are modified, no production Google Sheets are written to, and no social media posts are published.
* **Distinction between Real and Mocked Actions:**
  * **Real Read-Only Actions:** Live 4-country Google Trends RSS ingestion (`IN`, `ID`, `BR`, `AR`), Fireflies GraphQL authentication verification, and live Gemini/Groq model ping queries.
  * **Mocked Side-Effect Actions:** Outbound email creation (emitted as simulated Gmail draft preview), calendar booking (emitted as simulated Google Calendar payload), task logging (emitted as simulated Sheet row), and persistent ledger writes (isolated in mock responses).

---

## 2. Environment Preparation

Before demonstrating, ensure dependencies and environment variables are active:

```bash
# 1. Verify all 33 regression checks pass
python scripts/verify_foundation.py
python scripts/test_meeting_workflow.py
python scripts/test_email_workflow.py
python scripts/test_trend_workflow.py

# 2. Check live API connectivity
python scripts/test_live_credentials.py
```

Expected Output: `All checks passed (33/33)` and live vendor pings confirmed.

---

## 3. Workflow 1: Meeting-to-Execution Demonstration

*Goal:* Demonstrate turning unstructured transcripts into structured decisions, tasks, calendar bookings, and follow-up drafts without human hallucination.

### Step 1.1: Standard Growth Sync Ingestion
* **Fixture:** `test-data/sample_meetings/meeting_01_growth_sync.json`
* **Demo Narrative:** "Here we pass a raw multi-speaker transcript from a Fireflies.ai sync between Aditya and Camila regarding the LatAm Developer Academy pilot."
* **Run Command (via Python Harness):**
  ```bash
  python -c "
  import json
  from scripts.test_meeting_workflow import normalize_meeting_input, analyze_meeting_deterministic
  with open('test-data/sample_meetings/meeting_01_growth_sync.json') as f:
      norm = normalize_meeting_input(json.load(f))
  out = analyze_meeting_deterministic(norm)
  print(json.dumps({'summary': out['summary'], 'decisions': out['decisions'], 'action_items': out['action_items'], 'calendar_events': out['calendar_events']}, indent=2))
  "
  ```
* **Key Observations to Highlight:**
  1. **Strict Task vs Calendar Distinction:** 
     - Task *"Configure 30 pilot licenses by Friday, Nov 20"* has a deadline, but is **NOT** booked on the calendar (remains an action item).
     - Explicit meeting *"Pilot Review on Dec 1 at 4:00 PM IST"* with confirmed date/time is accurately parsed and extracted as a calendar appointment.
  2. **Recap Email Draft:** Auto-generated in operator voice, addressed to both attendees.

### Step 1.2: Missing Attendee Email & Unstructured Notes Handling
* **Fixture:** `test-data/sample_meetings/meeting_02_latam_partnership.md`
* **Demo Narrative:** "Now we test an unstructured markdown file where Mateo Gomez is mentioned, but his email address is completely absent from the notes."
* **Run Command:**
  ```bash
  python -c "
  import json
  from scripts.test_meeting_workflow import normalize_meeting_input, analyze_meeting_deterministic
  with open('test-data/sample_meetings/meeting_02_latam_partnership.md') as f:
      norm = normalize_meeting_input(f.read())
  out = analyze_meeting_deterministic(norm)
  print('Uncertainties:', out['uncertainties'])
  print('Follow-Up Email Recipients:', out['follow_up_email']['to'])
  "
  ```
* **Key Observations to Highlight:**
  - **Zero Invented Data:** The system does **not** hallucinate `mateo@gmail.com`. The recipient list is `[]`.
  - **Uncertainty Flagging:** The system flags `uncertainties: ["Mateo Gomez's email address is not recorded in the meeting notes"]` and retains the draft in the execution report rather than attempting to send it.

### Step 1.3: Cross-Execution Idempotency & Duplicate Prevention
* **Demo Narrative:** "If a webhook re-delivers the same transcript or a scheduled retry occurs, the system must never double-book or re-draft."
* **Mechanism:** The workflow calculates deterministic hash `idemp_{meeting_id}_{meeting_date}` and queries the n8n Data Table `ProcessedMeetings`. If present, it returns `status: "DUPLICATE_SKIPPED"`.

---

## 4. Workflow 2: Email Intelligence Demonstration

*Goal:* Demonstrate autonomous email classification, brand-voice drafting, and non-linear lifecycle tracking while enforcing zero automatic sending.

### Step 2.1: Inbound B2B Partnership Triage & Drafting
* **Fixture:** `test-data/sample_emails/email_01_b2b_bootcamp_collab.json`
* **Demo Narrative:** "Lucas Silva from CodeRise Brazil inquires about licensing Stimuler for 220 graduating engineers preparing for US remote technical screens."
* **Run Command:**
  ```bash
  python -c "
  import json
  from scripts.test_email_workflow import normalize_email_input, classify_and_draft_email_deterministic
  with open('test-data/sample_emails/email_01_b2b_bootcamp_collab.json') as f:
      norm = normalize_email_input(json.load(f))
  out = classify_and_draft_email_deterministic(norm)
  print('Category:', out['category'])
  print('Priority:', out['priority'])
  print('Draft Subject:', out['draft_subject'])
  print('Draft Body Snippet:\n', out['draft_body'][:300] + '...')
  "
  ```
* **Key Observations to Highlight:**
  1. **Triage:** Classified as `PARTNERSHIP_B2B`, Priority: `HIGH`.
  2. **Brand Voice:** Follows operator style (concise, bulleted, no corporate fluff, offers a 15-student pilot sandbox).
  3. **Zero Auto-Send:** Created strictly in Gmail Drafts requiring human approval.
  4. **Threading Headers:** Sets `threadId: thread_90123`, `Subject: Re: ...`, and RFC 2822 headers.

### Step 2.2: Critical Support & Billing Safeguard
* **Fixture:** `test-data/sample_emails/email_04_support_subscription_refund.json`
* **Demo Narrative:** "Diego Alvarez reports a duplicate subscription charge. Notice the AI guardrail."
* **Run Command:**
  ```bash
  python -c "
  import json
  from scripts.test_email_workflow import normalize_email_input, classify_and_draft_email_deterministic
  with open('test-data/sample_emails/email_04_support_subscription_refund.json') as f:
      norm = normalize_email_input(json.load(f))
  out = classify_and_draft_email_deterministic(norm)
  print('Category:', out['category'])
  print('Risk Flags:', out['risk_flags'])
  print('Draft Body:\n', out['draft_body'])
  "
  ```
* **Key Observations to Highlight:**
  - **No False Refund Commitments:** The AI refuses to promise refunds or state monetary policies.
  - **Human Escalation:** Flags `CRITICAL_GUARDRAIL_NO_AUTO_REFUND_PROMISE` and escalates to the human billing review queue.

### Step 2.3: Non-Linear Lifecycle & Reply Suppression
* **Demo Narrative:** "Walk through the 6-state machine transitions:"
  1. `draft_created` → `awaiting_approval`: Status logged, `follow_up_deadline: null`.
  2. `awaiting_approval` → `cancelled`: Operator discards draft in Gmail without sending.
  3. `awaiting_approval` → `sent`: Operator clicks Send; Gmail poller detects sent message and activates follow-up timer (`sent_at + 48h`).
  4. `sent` → `reply_received`: Customer replies at hour 12 (before 48h deadline) → **Follow-up is suppressed!**
  5. `sent` → `follow_up_due`: No reply by hour 48 → Operator receives reminder notification.

---

## 5. Workflow 3: Trend-to-Campaign Demonstration

*Goal:* Demonstrate ingesting multi-market signals, filtering for ICP alignment, ranking via transparent ICE math, and generating an entire multi-asset campaign pack.

### Step 3.1: 4-Country Google Trends RSS Ingestion (Live Read-Only)
* **Demo Narrative:** "Workflow 3 queries live Trending Now RSS feeds across Stimuler's core geographies:"
* **Run Command:**
  ```bash
  python -c "
  import urllib.request, xml.etree.ElementTree as ET
  for geo in ['IN', 'ID', 'BR', 'AR']:
      url = f'https://trends.google.com/trending/rss?geo={geo}'
      req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
      with urllib.request.urlopen(req) as resp:
          root = ET.fromstring(resp.read())
          items = root.findall('.//item')
          print(f'GEO={geo}: HTTP {resp.status} - 10 daily trending search queries ingested. Top: \"{items[0].find(\"title\").text}\"')
  "
  ```
* **Key Observations to Highlight:**
  - Verified live read-only ingestion across India, Indonesia, Brazil, and Argentina.
  - Data semantics: Daily breakout queries, not multi-year longitudinal volumes.

### Step 3.2: Synthetic Fixtures & Strict Provenance
* **Fixtures:** `test-data/sample_trends/trend_01`, `trend_02`, `trend_03`
* **Demo Narrative:** "Show how offline fixtures are clearly demarcated with `provenance: 'synthetic_fixture'` and zero fabricated metrics."

### Step 3.3: Campaign Generation, ICE Math & Content Assets
* **Demo Narrative:** "Show the deterministic ideation of 10 campaign concepts, transparent ICE calculations, and complete generation of winning assets."
* **Run Command:**
  ```bash
  python -c "
  from scripts.test_trend_workflow import run_tests
  run_tests()
  "
  ```
* **Key Assets Generated for Winning Campaign (*The 2-Second LatAm Tech Screen Drill*):**
  1. 3 distinct Reel hooks (Pain-first, Data-first, Curiosity-first).
  2. Full 35-second scene-by-scene script with visual cues, spoken dialogue, and on-screen text.
  3. 6-slide Instagram carousel educational outline.
  4. Fictional creator outreach DM (`[Demo Persona: Regional Tech Creator]`).
  5. Peer-to-peer case study post for `r/devsarg` adhering to anti-spam rules.

---

## 6. Demo Summary Checklist for Evaluators

| Demo Step | Verification Method | Mutation Risk |
| :--- | :--- | :---: |
| **Meeting Decision & Task Extraction** | Python harness / n8n test step | None (`TEST_MODE=true`) |
| **Missing Email Handling** | Verified `follow_up_email.to == []` | None |
| **Meeting Duplicate Detection** | Simulated Data Table check | None |
| **Email Inbound Triage & Draft** | Style-matched draft generated | None (Draft only) |
| **Support Billing Guardrail** | Prohibited refund text trapped | None |
| **Email Reply Suppression** | Verified follow-up timer deactivated | None |
| **4-Country RSS Ingestion** | Live HTTP GET to Google Trends | None (Read-only) |
| **ICE Prioritization Integrity** | Verified mathematical formula | None |
| **Content Asset Pack** | Reel hooks, script, carousel outline | None |

