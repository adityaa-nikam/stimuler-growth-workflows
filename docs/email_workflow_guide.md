# Email Intelligence & Automation: Operations & Import Guide
*Workflow File: `workflows/email_intelligence.json`*
*Status: Ready for Import & Execution*

---

## 1. Workflow Node Sequence & Routing Topology

```mermaid
flowchart TD
    Trigger1["1A. Gmail Trigger<br>(label:INBOX is:unread)"] --> Norm["2. Normalize & Extract Email Metadata<br>(Message ID, Thread ID, Body, Context)"]
    Trigger2["1B. Manual Test Trigger"] --> SetFix["Set Sample Email Fixture"] --> Norm
    
    Norm --> CheckValid{"Is Valid Email?"}
    CheckValid -- No --> ErrResp["Format Error Response (HTTP 400)"]
    CheckValid -- Yes --> CheckMode{"TEST_MODE or Mock?"}
    
    CheckMode -- True --> MockLLM["3A. Deterministic Email Engine<br>(Playbook Triage & Drafting)"]
    CheckMode -- False --> LiveLLM["3B. Call Gemini API (gemini-3.8-flash)<br>(HTTP Request to Google AI Studio)"]
    
    MockLLM --> ValAI["4. Validate & Sanitize AI Output<br>(Schema, Safeguards, No Auto-Refunds)"]
    LiveLLM --> ValAI
    
    ValAI --> CheckSinks{"Is TEST_MODE Active?"}
    
    CheckSinks -- True --> MockSinks["5A. Mock Gmail Draft & Reminder Sink<br>(Simulates Draft, Threading & Follow-Up)"]
    CheckSinks -- False --> LiveSinks["5B. Production Sinks:<br>1. Gmail API (Create Threaded Draft)<br>2. Google Sheets (Log Follow-Up Tracking)"]
    
    MockSinks --> ExecRep["6. Generate Email Execution Report"]
    LiveSinks --> ExecRep

    SchedTrigger["Schedule: Follow-Up & Sent Check<br>(Every 4 Hours)"] --> InspectLife["Inspect Sent & Follow-Up Lifecycle States<br>(Evaluates Sent, Reply Suppression & Due Reminders)"]
```

---

## 2. Step-by-Step n8n Import Guide

### Option A: Import via n8n Web UI
1. Open your n8n web instance (`http://localhost:5678` or n8n Cloud).
2. Click **Workflows** in the sidebar.
3. Click the **Three Dots (...)** in the upper-right corner and select **Import from File**.
4. Choose `workflows/email_intelligence.json`.
5. The full workflow will appear on your canvas with all 16 nodes, error paths, and connections.

### Option B: Local Docker Runner
```bash
docker run -it --rm \
  --name n8n \
  -p 5678:5678 \
  -v ~/.n8n:/home/node/.n8n \
  -e GENERIC_TIMEZONE="Asia/Kolkata" \
  -e TZ="Asia/Kolkata" \
  n8nio/n8n
```

---

## 3. Email Ingestion & Testing Paths

### Path 1: Manual Test Trigger (Offline / Zero Credentials)
1. Select the **Manual Test Trigger** node and click **Test Step**.
2. The workflow executes `Set Sample Email Fixture`, normalizes the inbound payload (`email_01_b2b_bootcamp_collab.json`), and routes it through the deterministic engine.
3. Returns a complete execution report containing:
   - Triage Category (`PARTNERSHIP_B2B`, Priority: `HIGH`)
   - Executive Summary
   - Personalized, style-matched response draft addressed to Lucas Silva
   - Follow-up reminder deadline (`now + 48 hours`)
   - Simulated Gmail draft ID (with threading flag enabled)

### Path 2: Production Gmail Trigger
- In production, the **Gmail Trigger (Inbound Emails)** node polls your inbox for `label:INBOX is:unread`.
- Fetches full message payload, sender headers, and thread ID.

---

## 4. Critical Safeguards & Operational Guardrails

### 1. The Human-in-the-Loop Rule (Zero Auto-Send)
- **All generated emails are created as Gmail Drafts.**
- The workflow **never** calls `gmail.send`. The human growth operator opens their Gmail Drafts folder, verifies the response, and clicks Send with one click.

### 2. Thread Context & In-Thread Reply Linking
- When creating drafts in Gmail, the workflow passes `options: { threadId: $json.thread_id }`.
- This ensures the draft is attached directly to the existing email thread, rather than opening a disconnected new email.

### 3. Support & Billing Safeguard (`SUPPORT_BILLING`)
- **Prohibited:** The AI must never promise refunds, state dollar amounts, or fabricate policies.
- If an email reports duplicate charges (like `email_04_support_subscription_refund.json`), the workflow:
  - Flags `CRITICAL_GUARDRAIL_NO_AUTO_REFUND_PROMISE`.
  - Replaces any unauthorized refund text with: *"A support specialist is reviewing the account ledger and will update you within 24 hours."*
  - Applies label `Growth/Support_Escalated` for human support desk review.

### 4. Spam & Cold Solicitation Safety (`SPAM_SOLICITATION`)
- Flagged solicitations (SEO services, crypto pitches, link swaps) are marked `response_required: false` with an empty draft body.
- The workflow archives the message or applies a review label without generating draft clutter.

---

## 5. Follow-Up Reminder Lifecycle (6-State Machine & Branches)

The workflow strictly enforces non-linear transitions:
```text
draft_created → awaiting_approval
awaiting_approval → sent | cancelled
sent → reply_received | follow_up_due
reply_received → completed (follow-up suppressed)
follow_up_due → completed (reminder triggered)
```

1. **Draft Stage (`awaiting_approval`):** When a response draft is created, a tracking record is logged with status `awaiting_approval`. **The follow-up timer remains inactive (`deadline: null`)** during this stage because creating a draft is NOT sending an email.
2. **Draft Cancellation (`cancelled`):** If the growth operator rejects or deletes the draft in Gmail, the status transitions to `cancelled` and the lifecycle terminates cleanly.
3. **Approval & Send (`sent`):** The periodic poller checks Gmail's Sent mailbox (`from:me threadId:...`). Once a matching sent message is confirmed, status transitions to `sent` and the follow-up timer activates (`sent_at + follow_up_after_hours`).
4. **Reply Suppression (`reply_received`):** If a customer reply is detected in the thread before the deadline, the record transitions to `reply_received` and then `completed`. **The follow-up is suppressed!**
5. **Overdue Reminder (`follow_up_due`):** If no reply is detected past the deadline, the status transitions to `follow_up_due`, notifying the operator.

### 6. Gmail Threading & Verification Status
- In production, `node-gmail-create-draft` passes:
  - `resource: "draft"`
  - `operation: "create"`
  - `subject: "Re: " + original_subject`
  - `options: { threadId: $json.thread_id }`
- **Verification Status:** `UNVERIFIED` for actual Gmail in-thread UI placement until tested in a live inbox with active Google OAuth credentials. In test mode, options and headers are verified via mock schema assertions.

