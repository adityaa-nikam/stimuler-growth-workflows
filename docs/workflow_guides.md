# Stimuler Growth Automation: Workflow Execution & User Guides
*File: `docs/workflow_guides.md`*
*Status: Operations Manual*

---

## 1. Safe Test Mode (`TEST_MODE=true`)
By default, all workflows run in **Safe Test Mode**. 
- In this mode, no real emails are sent, no real calendar events are written to attendee calendars, and no live API quota is burned on external writes.
- Test fixtures in `/test-data` are loaded to demonstrate end-to-end execution, schema validation, and logging.
- To switch to production, set `TEST_MODE=false` in environment variables and connect authenticated Google OAuth accounts.

---

## 2. Workflow 1: Meeting-to-Execution Guide

### Purpose
Eliminates 45 minutes of manual post-meeting administrative work by turning spoken meetings into verified action items, scheduled Google Calendar follow-ups, and a polished recap email draft.

### Execution Flow
1. **Trigger Options:**
   - **Production:** Webhook receiving `POST` from Fireflies.ai when transcription completes.
   - **Test / Demo:** Manual execution node reading `test-data/sample_meetings/meeting_01_growth_sync.json`.
2. **Analysis:**
   - Evaluates dialogue using `prompts/meeting_analysis.md` on Gemini 1.5 Flash (GA Stable).
   - Extracts: Executive summary, Key decisions, Action items with assigned owners and due dates, Follow-up meetings, and Recap email draft.
3. **Execution Routing:**
   - If `TEST_MODE=true`: Emits clean JSON preview of Google Calendar payload, Sheet rows, and email draft.
   - If `TEST_MODE=false`:
     - Calls Google Calendar node to book follow-up sync.
     - Calls Google Sheets node to append action items to the Growth Sprint board.
     - Calls Gmail API to create a draft email in the user's Drafts folder for final review.

### Sample Test Command (Simulating Webhook via curl / PowerShell):
```powershell
Invoke-RestMethod -Uri "http://localhost:5678/webhook/meeting-transcript" `
  -Method Post `
  -InFile "test-data/sample_meetings/meeting_01_growth_sync.json" `
  -ContentType "application/json"
```

---

## 3. Workflow 2: Email Intelligence Guide

### Purpose
Automates inbox triage for inbound growth partnerships, creators, and user feedback while enforcing strict human approval before any outbound email is sent.

### Execution Flow
1. **Trigger Options:**
   - **Production:** Gmail Trigger node checking unread emails labeled `INBOX` every 5 minutes.
   - **Test / Demo:** Manual node reading `test-data/sample_emails/email_01_b2b_bootcamp_collab.json`.
2. **Classification & Triage:**
   - Runs `prompts/email_classification.md` via Groq LLaMA 3.3 70B / Gemini.
   - Classifies email into: `PARTNERSHIP_B2B`, `CREATOR_INFLUENCER`, `USER_FEEDBACK_PRODUCT`, `STUDENT_EXAM_PREP`, `SUPPORT_BILLING`, or `SPAM_SOLICITATION`.
3. **Conditional Routing:**
   - `SPAM_SOLICITATION`: Applies Gmail label `Growth/Archived_Spam` and marks as read.
   - `SUPPORT_BILLING`: Flags email with label `Growth/Route_To_Support` and notifies support desk without drafting sales replies.
   - High-Value Leads / Feedback: Proceeds to style-matched drafting.
4. **Drafting & Human Gate:**
   - Ingests `config/operator_style.md` and `config/brand_voice.md`.
   - Runs `prompts/email_drafting.md` to draft a contextual reply matching the operator's personal voice and Stimuler's non-judgmental brand stance.
   - Creates a **Gmail Draft** (never auto-sends). The human operator reviews the draft in Gmail and clicks "Send" with 1 click.

---

## 4. Workflow 3: Trend-to-Campaign Guide

### Purpose
Transforms raw social and search signals into complete, ready-to-record growth campaigns within minutes.

### Execution Flow
1. **Trigger Options:**
   - **Scheduled:** Daily cron trigger (Daily at 09:00 AM IST, `Asia/Kolkata`).
   - **Manual / Demo:** Reading `test-data/sample_trends/trend_02_australia_whv_quota_opening.json`.
2. **Trend Ingestion & Relevance Scoring:**
   - Ingests via native `n8n-nodes-base.rssFeedRead` node from Google Trends RSS (`https://trends.google.com/trending/rss?geo=IN`).
   - Runs `prompts/trend_analysis.md` to filter out irrelevant pop-culture noise and calculate relevance to Stimuler's core wedges (LatAm tech, Indonesian WHV, IELTS).
3. **Campaign Brainstorming & ICE Prioritization:**
   - Runs `prompts/campaign_generation.md` to brainstorm candidate campaigns and calculate Impact, Confidence, and Ease scores (used as prioritization estimates).
   - Selects the highest-scoring campaign brief.
4. **Content Generation & Packaging:**
   - Runs `prompts/content_generation.md` to generate:
     - 35-second short-form video script with scene-by-scene visual cues, on-screen text, and spoken audio.
     - Community seeding discussion post for Reddit or Telegram.
     - Optional ElevenLabs voice synthesis spec for audio demo.
   - Appends campaign pack to the Growth Content backlog in Google Sheets / Notion.

