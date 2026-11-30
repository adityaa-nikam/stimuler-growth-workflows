# Stimuler Growth Team Connected Workflows: System Architecture
*File: `docs/architecture.md`*
*Status: Approved Architecture Specification*

---

## 1. Executive Summary & Design Philosophy
This system is an automated, high-reliability operational backbone for Stimuler’s growth team. It connects existing communication, calendar, intelligence, and AI platforms via **n8n** to eliminate high-frequency repetitive tasks.

### Core Architectural Principles
1. **Simple Before Sophisticated:** We avoid custom microservices, vector databases, or complex multi-agent frameworks. Native n8n nodes handle orchestration, state, and branching.
2. **Deterministic LLM Structuring:** Prompts enforce strict JSON schemas. All LLM calls pass through schema validation before downstream nodes trigger external side-effects.
3. **Decoupled Identity Profiles:** Operator communication patterns (`config/operator_style.md`) and company positioning (`config/brand_voice.md`) are decoupled from workflow code and dynamically injected at runtime.
4. **Idempotency & Human Approval:** Outbound emails and sensitive calendar operations require explicit human approval and duplicate-prevention hashes.
5. **Safe Demo & Test Mode:** A global `TEST_MODE=true` flag intercepts all external mutations, routing payloads to verified test fixtures and mock sinks.

---

## 2. End-to-End System Topology

```mermaid
flowchart TB
    subgraph Triggers["Input & Ingestion Layer"]
        T1["Fireflies Webhook / Manual Meeting Audio"]
        T2["Gmail Inbound Webhook / Polling"]
        T3["Google Trends RSS / Reddit / News Feeds"]
    end

    subgraph n8nCore["n8n Orchestration Engine (Asia/Kolkata)"]
        direction TB
        ConfigLoader["Dynamic Config Loader<br>(operator_style.md + brand_voice.md)"]
        
        W1["Workflow 1: Meeting-to-Execution<br>Summarize → Decisions → Tasks → GCal → Email Draft"]
        W2["Workflow 2: Email Intelligence<br>Classify → Triage → Contextual Draft → Approval Gate"]
        W3["Workflow 3: Trend-to-Campaign<br>Research → ICE Score → Brief → Scripts (Video/Post)"]
        
        ErrorRouter["Global Error & Retry Handler<br>(Exponential Backoff + Fallback LLM)"]
    end

    subgraph LLM["LLM Processing Layer (Gemini & Groq)"]
        Gemini["Google Gemini 2.0 Flash<br>(Primary Engine)"]
        Groq["Groq LLaMA 3.3 70B<br>(High-Speed / Fallback Engine)"]
    end

    subgraph External["External Execution & Storage Sinks"]
        GSheets["Google Sheets<br>(Operational Audit Log)"]
        GCal["Google Calendar<br>(Scheduled Events)"]
        Gmail["Gmail API<br>(Drafts / Outbound)"]
        ElevenLabs["ElevenLabs API<br>(Voice Synthesis Preview)"]
    end

    Triggers --> ConfigLoader
    ConfigLoader --> W1 & W2 & W3
    W1 & W2 & W3 <--> LLM
    W1 & W2 & W3 -. Error .-> ErrorRouter
    
    W1 --> GCal & Gmail & GSheets
    W2 --> Gmail & GSheets
    W3 --> ElevenLabs & GSheets
```

---

## 3. Workflow Specifications

### Workflow 1: Meeting-to-Execution
* **Trigger:** Fireflies.ai webhook upon meeting processing completion, or manual JSON/markdown upload via n8n Webhook / Form.
* **Processing Steps:**
  1. Parse transcript / raw notes into normalized multi-speaker text.
  2. Load `config/operator_style.md` and `config/brand_voice.md`.
  3. LLM Call (`prompts/meeting_analysis.md` via Gemini 2.0 Flash): Extract executive summary, key decisions, prioritized action items, follow-up calendar meetings, and recap email draft.
  4. Parse and validate JSON schema.
  5. Check `TEST_MODE`:
     - *If true:* Log proposed tasks, calendar payload, and email draft to Execution Logger / Mock Sink.
     - *If false:*
       - Append action items to `OPERATIONAL_SHEET_ID`.
       - Create calendar events in Google Calendar with duplicate-prevention key (`meeting_id + start_time`).
       - Create draft email in Gmail for human review (or dispatch if approval disabled).
* **Output:** Operational status report containing scheduled event IDs, created task IDs, and Gmail draft link.

### Workflow 2: Email Intelligence
* **Trigger:** Gmail trigger on incoming unread emails labeled `INBOX` (or manual test payload).
* **Processing Steps:**
  1. Ingest email headers, sender address, subject, and clean body text.
  2. Check idempotency table to ensure thread has not been processed within `IDEMPOTENCY_WINDOW_HOURS`.
  3. LLM Classification Call (`prompts/email_classification.md`): Categorize into `PARTNERSHIP_B2B`, `CREATOR_INFLUENCER`, `USER_FEEDBACK_PRODUCT`, `STUDENT_EXAM_PREP`, `SUPPORT_BILLING`, or `SPAM_SOLICITATION`.
  4. Route by category:
     - If `SPAM_SOLICITATION`: Auto-label and archive.
     - If `SUPPORT_BILLING`: Forward to human support queue without automated reply.
     - If actionable inquiry: Proceed to drafting.
  5. LLM Drafting Call (`prompts/email_drafting.md`): Combine email context, `operator_style.md`, and `brand_voice.md` to produce a personalized, style-matched markdown/HTML response.
  6. Human Approval Gate:
     - Always create draft in Gmail (`threads.createDraft`) rather than sending directly.
     - Record metadata and draft link to Google Sheets audit log.
* **Output:** Timestamped classification record, triage status, and ready-to-review Gmail draft.

### Workflow 3: Trend-to-Campaign
* **Trigger:** Scheduled trigger (e.g. Weekly Monday 09:00 AM IST) or manual webhook trigger.
* **Processing Steps:**
  1. Ingest trend feeds: Google Trends RSS for key geographies (Indonesia, Brazil, LatAm, Global ESL), Reddit RSS feeds (`r/devsarg`, `r/brdev`, `r/IELTS`), and curated market signals.
  2. LLM Trend Analysis Call (`prompts/trend_analysis.md`): Filter out general noise; score relevance to Stimuler’s core audience; identify psychological pain points.
  3. LLM Campaign Ideation & Ranking (`prompts/campaign_generation.md`): Formulate 3–5 campaign hooks and calculate normalized ICE (Impact, Confidence, Ease) scores; select the top-ranked brief.
  4. LLM Content Generation Call (`prompts/content_generation.md`): Transform the winning brief into a 35-second short-form video script (TikTok/Reels/Shorts) and a community seeding discussion post.
  5. Optional Audio Synthesis: If voice demonstration adds value, trigger ElevenLabs API to generate a sample audio track of the script's pronunciation test.
  6. Log approved campaign brief, scripts, and assets to Google Sheets / Notion archive.
* **Output:** Complete Campaign Pack (Brief + Video Script + Community Post + Optional Audio File).

---

## 4. Shared Technical Subsystems

### A. Dynamic Configuration Loader
Instead of embedding style and voice guidelines into hard-coded node strings, workflows read from the local file system or an environment variable store:
- `config/operator_style.md`
- `config/brand_voice.md`
This enables growth team members to tweak tone, add prohibited phrases, or update brand messaging without touching n8n workflow code.

### B. LLM Provider Strategy (Gemini & Groq Only)
- **Primary:** Google Gemini 3.8 Flash (`gemini-3.8-flash` GA Stable or configurable via `GEMINI_MODEL`). High context window, structured JSON schema support, low latency, and cost-efficient for large transcripts.
- **Legacy Deprecations:** `gemini-1.5-flash` and `gemini-2.0-flash` endpoints are retired / shut down; workflows strictly default to `gemini-3.8-flash`.
- **High-Speed / Fallback:** Groq LLaMA 3.3 70B (`llama-3.3-70b-versatile`). Sub-second response time for classification and short email drafts.
- **Prohibited:** Anthropic Claude (per strict project constraints).

### C. Test Mode & Mock Sinks
When `TEST_MODE=true` in `config/settings.example`:
- External write requests (Gmail `send`, Calendar `insert`, Sheet `append`) are bypassed.
- Payloads are passed to a mock validator node that verifies schema integrity, generates a synthetic execution ID, and returns a verified simulated response.

### D. Idempotency & Duplicate Prevention
- **Calendar Events:** Unique event hash calculated from `SHA256(meeting_title + start_time + organizer_email)`. Existing events with this hash are updated rather than duplicated.
- **Emails:** Thread-level tracking prevents re-classifying or re-drafting the same message ID.

