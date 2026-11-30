<div align="center">

# Stimuler Growth Automation & Stimuler 10K

**Production-ready n8n AI workflows & organic growth playbook built for [Stimuler](https://www.stimuler.tech/)**

[![Workflows](https://img.shields.io/badge/n8n_Workflows-3_Connected-EA4B71?style=for-the-badge&logo=n8n&logoColor=white)](#-the-3-n8n-workflows)
[![Primary LLM](https://img.shields.io/badge/Gemini-3.8_Flash-4285F4?style=for-the-badge&logo=googlegemini&logoColor=white)](#tech-stack--architecture)
[![Fallback LLM](https://img.shields.io/badge/Groq-Qwen_3.8_27B-F55036?style=for-the-badge)](#tech-stack--architecture)
[![Tests](https://img.shields.io/badge/Automated_Checks-33%2F33_Passing-10B981?style=for-the-badge)](#-verification--test-results)
[![Safety](https://img.shields.io/badge/Safety-TEST__MODE_%26_Draft_Only-6366F1?style=for-the-badge)](#safety-guardrails--design-principles)
[![License: MIT](https://img.shields.io/badge/License-MIT-F59E0B?style=for-the-badge)](LICENSE)

*Eliminating growth-team operational bottlenecks with guardrailed n8n automation — paired with an end-to-end 90-day playbook to acquire the next 10,000 high-intent learners.*

[Workflows](#-the-3-n8n-workflows) • [Architecture](#-system-architecture) • [Quickstart](#-quickstart--deployment) • [Test Suite](#-verification--test-results) • [Live 10K Dossier](https://adityaa-nikam.github.io/stimuler-growth-workflows/)

</div>

---

## Overview

Fast-growing consumer AI startups face two compounding bottlenecks simultaneously: **distribution execution** (turning market signals into high-converting organic content) and **growth operations** (triaging inbound B2B/creator emails and turning sprint syncs into tracked tasks).

This repository pairs two complete deliverables:

1. **Three Connected n8n Automation Workflows (`workflows/`):** Modular, schema-validated pipelines integrating **n8n**, **Google Gemini 3.8 Flash**, **Groq Cloud**, **Fireflies.ai**, **Google Workspace (Gmail, Calendar, Sheets)**, and **4-country Google Trends RSS feeds** — all guarded by `TEST_MODE=true` mock sinks, persistent Data Table idempotency, and strict human-in-the-loop approval gates.
2. **Stimuler 10K Growth Playbook & Creative Pack (`STIMULER_10K_PLAYBOOK.md`, `index.html`):** A zero-ad-burn organic acquisition blueprint targeting high-urgency learner wedges across **Latin America** (remote tech professionals) and **Southeast Asia / Indonesia** (WHV & IELTS cohorts), complete with 5 short-form video scripts and a 90-day execution roadmap.

---

## System Architecture

```mermaid
flowchart TB
    subgraph Triggers["Input & Ingestion Layer"]
        T1["Fireflies Webhook / Manual Notes"]
        T2["Gmail Inbound Trigger / Follow-Up Cron"]
        T3["Google Trends RSS (IN, ID, BR, AR) / Webhook"]
    end

    subgraph n8nCore["n8n Orchestration Engine (Asia/Kolkata)"]
        direction TB
        Config["Decoupled Identity Profiles<br>(config/operator_style.md + config/brand_voice.md)"]
        W1["1. Meeting-to-Execution (20 nodes)<br>Normalize → Deduplicate → Extract → GCal + Sheets + Draft"]
        W2["2. Email Intelligence (17 nodes)<br>Triage → Style-Matched Draft → 6-State Lifecycle"]
        W3["3. Trend-to-Campaign (19 nodes)<br>4-Geo RSS → Relevance → ICE Rank → Asset Pack"]
    end

    subgraph LLM["LLM Layer"]
        Gemini["Google Gemini 3.8 Flash (Primary)"]
        Groq["Groq Cloud Qwen 3.8 27B (Fallback)"]
    end

    subgraph Sinks["Execution & Persistence Sinks (Bypassed when TEST_MODE=true)"]
        DataTable["n8n Data Table (ProcessedMeetings)"]
        GSheets["Google Sheets (Audit & Task Logs)"]
        GCal["Google Calendar (Events)"]
        Gmail["Gmail API (Drafts Only — Never Auto-Send)"]
    end

    Triggers --> Config
    Config --> W1 & W2 & W3
    W1 & W2 & W3 <--> LLM
    W1 --> DataTable & GSheets & GCal & Gmail
    W2 --> Gmail & GSheets
    W3 --> GSheets
```

---

## The 3 n8n Workflows

### 1. Meeting-to-Execution Automation
> **Workflow File:** [`workflows/meeting_to_execution.json`](workflows/meeting_to_execution.json) (`20 nodes`, `17 connections`)  
> **Guide:** [`docs/meeting_workflow_guide.md`](docs/meeting_workflow_guide.md) | **Prompt:** [`prompts/meeting_analysis.md`](prompts/meeting_analysis.md)

![Meeting-to-Execution Automation Workflow](assets/workflows/meeting_to_execution.png)

**What it solves:** Eliminates post-meeting handoff latency where decisions, task owners, and follow-up invites slip through the cracks after growth syncs and partner calls.

- **Multi-Format Ingestion:** Accepts structured Fireflies.ai JSON transcripts via webhook (`POST`) or unstructured Markdown meeting notes via manual test trigger.
- **Persistent Idempotency:** Queries an n8n Data Table (`ProcessedMeetings`) using `idemp_{meeting_id}_{meeting_date}` before calling the LLM; duplicate submissions return `DUPLICATE_SKIPPED` with zero side-effects.
- **Action Item vs. Calendar Separation:** Strictly distinguishes async action items (logged to Google Sheets) from explicit follow-up meetings (scheduled in Google Calendar).
- **Zero Invented Attendees:** Drops unverified or missing email addresses instead of fabricating participant contacts, retaining the recap email in the execution report for human review.

---

### 2. Email Intelligence & Automation
> **Workflow File:** [`workflows/email_intelligence.json`](workflows/email_intelligence.json) (`17 nodes`, `14 connections`)  
> **Guide:** [`docs/email_workflow_guide.md`](docs/email_workflow_guide.md) | **Prompt:** [`prompts/email_classification.md`](prompts/email_classification.md) & [`prompts/email_drafting.md`](prompts/email_drafting.md)

![Email Intelligence & Automation Workflow](assets/workflows/email_intelligence.png)

**What it solves:** Automates inbound inbox triage and contextual drafting across high-value B2B inquiries, creator pitches, and user feedback without risking unapproved outbound sends.

- **6-Category Triage:** Classifies messages into `PARTNERSHIP_B2B`, `CREATOR_INFLUENCER`, `USER_FEEDBACK_PRODUCT`, `STUDENT_EXAM_PREP`, `SUPPORT_BILLING`, or `SPAM_SOLICITATION`.
- **Hard Safety Safeguards:**
  - **Zero Auto-Send:** Exclusively creates threaded Gmail drafts (`threadId` + `Re:` subject) for 1-click human approval.
  - **Billing Escalation Guardrail:** Never fabricates refund commitments; routes `SUPPORT_BILLING` to human billing review.
  - **Spam Isolation:** Flags cold solicitations with zero reply draft generated.
- **6-State Follow-Up Lifecycle:** Scheduled inspector tracks `draft_created` → `awaiting_approval` (timer `NULL`) → `sent` (timer activates) → `reply_received` (auto-suppresses reminder) or `follow_up_due` → `completed`.

---

### 3. Trend Intelligence & Campaign Generation
> **Workflow File:** [`workflows/trend_to_campaign.json`](workflows/trend_to_campaign.json) (`19 nodes`, `17 connection keys`)  
> **Guide:** [`docs/trend_workflow_guide.md`](docs/trend_workflow_guide.md) | **Prompts:** [`prompts/trend_analysis.md`](prompts/trend_analysis.md), [`prompts/campaign_generation.md`](prompts/campaign_generation.md), [`prompts/content_generation.md`](prompts/content_generation.md)

![Trend Intelligence & Campaign Generation Workflow](assets/workflows/trend_to_campaign.png)

**What it solves:** Compresses the multi-day gap between regional search spikes and ready-to-record short-form organic video campaigns.

- **4-Country Parallel RSS Polling:** Daily 09:00 AM `Asia/Kolkata` schedule polls official Google Trends RSS feeds across Stimuler's priority markets: **India (`IN`)**, **Indonesia (`ID`)**, **Brazil (`BR`)**, and **Argentina (`AR`)**, plus a manual webhook for custom signals.
- **ICE-Scored Ideation:** Filters noise against Stimuler's ICPs, generates **10 distinct campaign concepts**, and ranks them using transparent $\text{Impact} \times \text{Confidence} \times \text{Ease}$ scoring.
- **Ready-to-Produce Asset Pack:** Outputs a structured 16-field campaign brief, **3 TikTok/Reel hooks**, a full **35-second video script**, a **6-slide carousel outline**, a creator outreach DM, and 3 A/B test hooks.
- **Strict Data Provenance:** Offline test fixtures are explicitly labeled `provenance: "synthetic_fixture"` with zero fabricated view counts or growth claims.

---

## Safety Guardrails & Design Principles

| Principle | Implementation |
| :--- | :--- |
| **Safe Demo & Test Mode** | Global `TEST_MODE=true` intercepts all Gmail, Calendar, Sheets, and ElevenLabs calls, routing payloads to deterministic test engines and mock sinks. |
| **Decoupled Identity Profiles** | Personal tone ([`config/operator_style.md`](config/operator_style.md)) and product positioning ([`config/brand_voice.md`](config/brand_voice.md)) live outside workflow JSON so non-engineers can tune messaging safely. |
| **Strict Brand Prohibitions** | Prompts enforce Stimuler's positioning around spoken fluency and phoneme diagnostics — forbidding *"accent erasure"*, *"guaranteed exam band scores"*, or corporate clichés. |
| **No Hardcoded Secrets** | Workflows read runtime configuration via `$env.*` (`GEMINI_API_KEY`, `GEMINI_MODEL`, `TEST_MODE`, `TIMEZONE`) with `x-goog-api-key` header injection. |

---

## Tech Stack & Architecture

| Layer | Technology | Role in System |
| :--- | :--- | :--- |
| **Orchestration** | **n8n** (Standard JSON) | Node-based execution, branching, JS Code nodes, and native Data Tables |
| **Primary LLM** | **Google Gemini 3.8 Flash** (`gemini-3.8-flash`) | Transcript extraction, triage, ICE scoring, and structured JSON output |
| **Fallback LLM** | **Groq Cloud** (`qwen/qwen3.8-27b`) | Low-latency fallback inference engine |
| **Meeting Ingestion** | **Fireflies.ai GraphQL API** | Multi-speaker meeting transcript webhook ingestion |
| **Workspace Sinks** | **Google Workspace** (Gmail, Calendar, Sheets) | Draft-only email creation, deduplicated scheduling, audit logging |
| **Market Signals** | **Google Trends RSS** (`trends.google.com/trending/rss`) | Live daily search queries across `IN`, `ID`, `BR`, and `AR` |
| **State & Deduplication** | **n8n Data Tables** (`ProcessedMeetings`) | Persistent cross-execution idempotency ledger |

---

## Verification & Test Results

A 4-part Python verification suite (`scripts/`) validates JSON topology, prompt placeholders, deterministic fixture behavior, lifecycle transitions, negative/malformed edge cases, and `TEST_MODE` isolation.

```text
========================================================================
Test Suite                                     Checks       Status
========================================================================
Foundation Verification (verify_foundation.py)  5 / 5       PASS (100%)
Meeting Workflow Suite  (test_meeting_workflow) 8 / 8       PASS (100%)
Email Intelligence      (test_email_workflow)  10 / 10      PASS (100%)
Trend Intelligence      (test_trend_workflow)  10 / 10      PASS (100%)
------------------------------------------------------------------------
Total Automated Regression Checks              33 / 33      PASS (100%)
========================================================================
```

Run the full verification suite locally (no API keys required in `TEST_MODE=true`):

```bash
python scripts/verify_foundation.py
python scripts/test_meeting_workflow.py
python scripts/test_email_workflow.py
python scripts/test_trend_workflow.py
```

To test live vendor connectivity (Gemini, Groq, Fireflies, Google Trends RSS) once `.env` is configured:

```bash
python scripts/test_live_credentials.py
```

---

## Quickstart & Deployment

### 1. Clone & Configure Environment
```bash
git clone https://github.com/adityaa-nikam/stimuler-growth-workflows.git
cd stimuler-growth-workflows
cp config/settings.example .env
```
Keep `TEST_MODE=true` for safe local demonstrations, or configure your `GEMINI_API_KEY`, `GROQ_API_KEY`, and Google Workspace OAuth2 credentials inside `.env` and n8n environment variables (`$env`).

### 2. Launch n8n via Docker & Import Workflows
> **Note:** On Windows with Node v24+, `npx n8n` can stall on native SQLite/peer-dependency builds. Docker or n8n Cloud is the recommended runtime.

```bash
docker run -it --rm --name n8n -p 5678:5678 -v n8n_data:/home/node/.n8n n8nio/n8n
```
1. Open `http://localhost:5678`.
2. Go to **Workflows → Import from File** and import the 3 JSON files from [`workflows/`](workflows/).
3. Create an n8n Data Table named **`ProcessedMeetings`** (required before activating Workflow 1 in production).
4. See [`docs/integration_setup.md`](docs/integration_setup.md) and [`docs/demo_runbook.md`](docs/demo_runbook.md) for full OAuth2 and walkthrough steps.

---

## Stimuler 10K Growth Dossier

Alongside the automation backbone, this repo includes the **Stimuler 10K** organic distribution project:

- **[`index.html`](index.html):** Interactive web dossier summarizing the 10K growth strategy, target wedges, creative hooks, and 90-day roadmap ([View Live via GitHub Pages](https://adityaa-nikam.github.io/stimuler-growth-workflows/)).
- **[`STIMULER_10K_PLAYBOOK.md`](STIMULER_10K_PLAYBOOK.md):** Core growth mechanics deconstruction and high-conviction growth bets (LatAm Remote USD Workers & Indonesian WHV/IELTS).
- **[`CREATIVE_SCRIPTS.md`](CREATIVE_SCRIPTS.md):** 5 production-ready short-form video scripts (TikTok / Reels / Shorts) with timestamped visuals, spoken scripts, and captions.
- **[`DISTRIBUTION_TARGETS.md`](DISTRIBUTION_TARGETS.md):** Curated directory of subreddits, Telegram groups, Discord servers, and creator seeding angles.
- **[`PITCH_DOSSIER_TEMPLATE.md`](PITCH_DOSSIER_TEMPLATE.md):** Structured strategic teardown and wedge comparison matrix.

---

## Repository Structure

```text
stimuler-growth-workflows/
├── assets/
│   └── workflows/                  # High-resolution 4x workflow diagrams
│       ├── meeting_to_execution.png
│       ├── email_intelligence.png
│       └── trend_to_campaign.png
├── workflows/                      # Import-ready n8n workflow JSONs
│   ├── meeting_to_execution.json
│   ├── email_intelligence.json
│   └── trend_to_campaign.json
├── config/                         # Decoupled voice, style, and env templates
│   ├── brand_voice.md
│   ├── email_playbooks.md
│   ├── operator_style.md
│   └── settings.example
├── prompts/                        # Strict JSON-schema LLM prompt templates
│   ├── meeting_analysis.md
│   ├── email_classification.md
│   ├── email_drafting.md
│   ├── trend_analysis.md
│   ├── campaign_generation.md
│   └── content_generation.md
├── scripts/                        # Python verification & artifact generators
│   ├── verify_foundation.py
│   ├── test_meeting_workflow.py
│   ├── test_email_workflow.py
│   ├── test_trend_workflow.py
│   ├── test_live_credentials.py
│   └── generate_demo_artifacts.py
├── test-data/                      # Sanitized email, meeting, and trend fixtures
├── demo-artifacts/                 # Sanitized JSON outputs & demo checklist
├── docs/                           # Architecture specs, guides, and QA reports
├── index.html                      # Interactive Stimuler 10K showcase page
├── STIMULER_10K_PLAYBOOK.md        # 90-day organic acquisition blueprint
├── CREATIVE_SCRIPTS.md             # 5 short-form video scripts
├── DISTRIBUTION_TARGETS.md         # Community seeding directory
└── PITCH_DOSSIER_TEMPLATE.md       # Growth teardown & wedge matrix
```

---

## Known Limitations & Scope

- **Simulated vs. Live Google Workspace Writes:** All 33 automated checks validate schema integrity, deterministic processing, lifecycle rules, and `TEST_MODE=true` mock sinks. Live Gmail draft threading UI placement and Google Calendar inserts require completing Google Cloud OAuth2 consent in a live n8n instance.
- **Data Table Prerequisite:** Production execution of `meeting_to_execution.json` requires creating the `ProcessedMeetings` n8n Data Table prior to workflow activation.
- **Google Trends RSS Semantics:** The RSS endpoints provide daily breakout queries per geography (`IN`, `ID`, `BR`, `AR`) as topical triggers rather than multi-year keyword search volume histories.

---

## Author & Contact

**Aditya Nikam** — [LinkedIn](https://www.linkedin.com/in/adityaanikam/) • [Email](mailto:adiityaa.nikam@gmail.com) • [Live Demo](https://adityaa-nikam.github.io/stimuler-growth-workflows/)
