# Stimuler Growth Workflows — A Self-Initiated Automation Prototype
*Project Case Study & Engineering Overview*  
*Author: Aditya Nikam*  
*Repository: [`adityaa-nikam/stimuler-growth-workflows`](https://github.com/adityaa-nikam/stimuler-growth-workflows)*  

---

## 1. Problem and Motivation

Fast-growing language learning startups like Stimuler face an operational paradox: while user growth and market expansion (e.g. into Latin America, Southeast Asia, and India) surge, growth operations teams become buried under administrative friction:
* **Meeting Handoff Latency:** Weekly sprint syncs and partner calls generate valuable action items and review commitments that get delayed or lost between transcripts and tracking boards.
* **Inbound Triage Overload:** High-value B2B inquiries (e.g. coding bootcamp partnerships) and creator pitches sit in unread inboxes alongside user feedback and cold solicitation spam, resulting in inconsistent response quality and missed follow-ups.
* **Trend-to-Campaign Lag:** Regional search spikes and viral community topics take days to translate into recorded short-form video hooks, scripts, and distribution plans.

### The Objective:
Rather than building an over-engineered custom software platform or an unmaintainable "Growth OS", this project demonstrates how a technically capable Growth Intern connects existing production-grade tools—**n8n, Google Workspace APIs, Google Gemini, Groq, and live RSS feeds**—into three reliable, modular, and guardrailed workflows.

---

## 2. Three Workflow Use Cases

```mermaid
flowchart LR
    subgraph WF1["1. Meeting-to-Execution"]
        M_In["Transcript Webhook"] --> M_LLM["Analysis & Extraction"]
        M_LLM --> M_Out["GCal Event + Tasks + Recap Draft"]
    end
    
    subgraph WF2["2. Email Intelligence"]
        E_In["Inbound Email"] --> E_LLM["Triage & Drafting"]
        E_LLM --> E_Out["Gmail Draft + 6-State Lifecycle"]
    end
    
    subgraph WF3["3. Trend-to-Campaign"]
        T_In["4-Country RSS + Webhooks"] --> T_LLM["Relevance & ICE Ranking"]
        T_LLM --> T_Out["Campaign Brief + 35s Script + Assets"]
    end
```

### 1. Meeting-to-Execution Automation (`meeting_to_execution.json`)
* **Input:** Multi-speaker Fireflies.ai JSON transcript or raw markdown meeting notes.
* **Operation:** Extracts structured decisions, assigns tasks with deadlines, differentiates action items from calendar appointments, and drafts a human-in-the-loop recap email.
* **Safety & Idempotency:** Filters unverified email addresses (zero invented attendees) and queries an n8n Data Table (`ProcessedMeetings`) to prevent duplicate bookings upon retries.

### 2. Email Intelligence & Automation (`email_intelligence.json`)
* **Input:** Inbound emails fetched via Gmail trigger or test fixtures.
* **Operation:** Classifies messages across 6 distinct categories (`PARTNERSHIP_B2B`, `CREATOR_INFLUENCER`, `USER_FEEDBACK_PRODUCT`, `STUDENT_EXAM_PREP`, `SUPPORT_BILLING`, `SPAM_SOLICITATION`), drafts contextual replies matching operator style and brand voice, and sets RFC 2822 threading headers (`threadId`).
* **Safety & Lifecycle:** **Zero auto-sending.** Outbound emails strictly reside in Gmail Drafts. Follow-up timers do not start until sending is confirmed in Gmail. If a recipient replies before the deadline, the follow-up reminder is automatically suppressed.

### 3. Trend Intelligence & Campaign Generation (`trend_to_campaign.json`)
* **Input:** Daily scheduled polling across 4 national Google Trends RSS feeds (India, Indonesia, Brazil, Argentina) plus manual webhook inputs.
* **Operation:** Filters noise against Stimuler's core ICPs, brainstorms 10 candidate campaign ideas, ranks them using transparent ICE scoring ($\text{Impact} \times \text{Confidence} \times \text{Ease}$), and generates ready-to-produce marketing assets for the top concept (3 Reel hooks, full 35s video script, 6-slide carousel outline, creator outreach DM).
* **Provenance:** Offline demo fixtures are explicitly tagged `provenance: "synthetic_fixture"` with zero fabricated engagement numbers.

---

## 3. Architecture and Tech Stack

| Component | Technology Selected | Engineering Rationale |
| :--- | :--- | :--- |
| **Workflow Orchestration** | **n8n** (Standard JSON schema) | Open-source, node-based workflow engine supporting both code-level manipulation (JavaScript Code nodes) and enterprise integrations without vendor lock-in. |
| **Primary LLM** | **Google Gemini 3.8 Flash** (`gemini-3.8-flash`) | Google Developer API stable production model offering 1M context window, native structured JSON schema compliance, and low cost for heavy document analysis. |
| **Fallback LLM** | **Groq Cloud** (`qwen/qwen3.8-27b`) | High-throughput, ultra-low latency inference engine used when Google API encounters capacity spikes. |
| **Meeting Intelligence** | **Fireflies.ai GraphQL API** | Verified live GraphQL integration for automatic transcription ingestion. |
| **Workspace Sinks** | **Google Workspace APIs** (Gmail, Calendar, Sheets) | Native OAuth2 nodes with granular permissions (`gmail.compose` draft creation without send permissions). |
| **Trend Signals** | **Google Trends RSS** (`trends.google.com/trending/rss`) | Free, permitted XML endpoints delivering daily trending search queries across target geographies. |
| **State Persistence** | **n8n Data Tables** (`n8n-nodes-base.dataTable`) | Built-in structured table persistence for idempotency checks across separate executions. |

---

## 4. Key Implementation Decisions

1. **Separation of Operator Style vs. Brand Voice:**
   - Identity rules are decoupled into `config/operator_style.md` (personal tone: concise, bulleted, decisive) and `config/brand_voice.md` (company positioning: focus on spoken fluency and phoneme diagnostics; strictly no "accent erasure", no "guaranteed exam band scores").
2. **The "Draft-Only" Human-in-the-Loop Gate:**
   - LLMs can hallucinate commitment details. To protect company relationships and billing integrity, the email workflow possesses **zero automatic send capabilities**. It exclusively creates drafts in Gmail, leaving the final 1-click send decision to the human operator.
3. **Decoupled Follow-Up Lifecycle State Machine:**
   - Creating a draft is not sending an email. A 6-state lifecycle was designed (`draft_created` → `awaiting_approval` → `sent` → `reply_received` / `follow_up_due` → `completed`). Follow-up clocks activate only upon verified sending, and early replies successfully suppress follow-up alerts.
4. **Data Table Idempotency vs. In-Memory Caches:**
   - Replaced ephemeral session hashing with native n8n Data Table nodes (`ProcessedMeetings`), ensuring duplicate prevention persists across container restarts and cloud cold-starts.
5. **Multi-Market RSS Ingestion:**
   - Expanded single-country polling into 4 parallel RSS readers (`IN`, `ID`, `BR`, `AR`), preserving geography, feed URL, item URL, and publication timestamps without claiming unverified historical metrics.

---

## 5. Test Methodology and Results

A comprehensive, multi-layer verification harness was built in Python (`scripts/`):
* **Layer 1: Structural & Schema Validation:** Asserts node types, typeVersions, DAG graph connections, absence of obsolete models (`gemini-2.0-flash`, `gemini-1.5-flash`), and presence of required environment variable fallbacks.
* **Layer 2: Deterministic Simulation:** Validates business logic, prompt parsing, category triage, sentiment scoring, and ICE math across 9 test fixtures without requiring third-party API credentials (`TEST_MODE=true`).
* **Layer 3: Live API Diagnostics:** Directly verifies external vendor endpoints via live network requests (`scripts/test_live_credentials.py`).

### Verification Summary:
```text
========================================================================
Test Suite                                     Checks       Status
========================================================================
Foundation Verification (verify_foundation.py) 5 / 5        PASS (100%)
Meeting Workflow Suite (test_meeting_workflow) 8 / 8        PASS (100%)
Email Intelligence Suite (test_email_workflow) 10 / 10      PASS (100%)
Trend Intelligence Suite (test_trend_workflow) 10 / 10      PASS (100%)
------------------------------------------------------------------------
Total Automated Regression Checks              33 / 33      PASS (100%)
========================================================================
Live External APIs Authenticated:
- Fireflies.ai GraphQL API:    PASS (HTTP 200 - authenticated workspace account)
- Google Gemini API:           PASS (HTTP 200 - gemini-3.1-flash-lite / gemma)
- Groq Cloud API:              PASS (HTTP 200 - qwen/qwen3.8-27b)
- Google Trends RSS (4 geos):  PASS (HTTP 200 - IN, ID, BR, AR)
========================================================================
```

---

## 6. Known Limitations

1. **Local Windows n8n CLI Runtime:** Installing and launching n8n dynamically via `npx` in this Windows development environment (Node v24, npm 11) is blocked by an npm peer resolution conflict (`@tiptap/pm`) and missing Microsoft Visual C++ compilation tools for native SQLite bindings. Controlled execution in a live n8n engine requires Docker or n8n Cloud.
2. **Google Workspace Write Operations:** While draft creation and calendar payload schemas are thoroughly tested in simulation, live writing to an active inbox requires completing the Google Cloud OAuth consent grant.
3. **Data Table Dependency in Production:** Deploying the Meeting workflow to a live production n8n instance requires creating the `ProcessedMeetings` Data Table prior to activation. (Safely bypassed in `TEST_MODE=true`).
4. **Google Trends RSS Granularity:** The Trending Now RSS feed reflects daily breakout queries, not longitudinal keyword search volume. It functions as a topical awareness trigger rather than an econometric forecasting engine.

---

## 7. Future Improvements

1. **Dockerized Local Test Runner:** Package the entire n8n setup, Data Table schemas, and mock sinks into a single `docker-compose.yml` file to eliminate local Node.js compilation friction.
2. **Bi-Directional Slack Approval Bot:** Implement an interactive Slack webhook notification with "Approve Draft" / "Edit Draft" buttons, allowing the growth lead to approve Gmail drafts directly from mobile chat.
3. **Automated A/B Content Hook Performance Tracking:** Link published short-form video URLs back to Google Sheets to automatically record 7-day view counts and correlate them with ICE confidence scores.

