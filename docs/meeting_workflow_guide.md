# Meeting-to-Execution Automation: Operations & Import Guide
*Workflow File: `workflows/meeting_to_execution.json`*
*Status: Ready for Import & Execution*

---

## 1. Workflow Node Sequence & Data Flow

```mermaid
flowchart TD
    Trigger1["1A. Webhook Trigger<br>(POST /webhook/meeting-to-execution)"] --> Norm["2. Normalize & Validate Meeting Data<br>(Parses Fireflies, JSON, or Markdown)"]
    Trigger2["1B. Manual Test Trigger<br>(With Sample Fixture)"] --> SetFix["Set Test Fixture"] --> Norm
    
    Norm --> CheckValid{"Is Valid Payload?"}
    CheckValid -- No --> ErrResp["Format Error Response (HTTP 400)"]
    CheckValid -- Yes --> CheckTable["Check Idempotency Ledger<br>(n8n Data Table: ProcessedMeetings)"]
    
    CheckTable --> IsDup{"Is Already Processed?"}
    IsDup -- Yes --> DupResp["Duplicate Skipped Response<br>(Bypasses External Mutations)"]
    IsDup -- No --> CheckMode{"TEST_MODE or Mock?"}
    
    CheckMode -- True --> MockLLM["3A. Deterministic Analysis Engine<br>(Offline Mock Analysis)"]
    CheckMode -- False --> LiveLLM["3B. Call Gemini API (gemini-3.8-flash)<br>(HTTP Request to Google AI Studio)"]
    
    MockLLM --> ValAI["4. Validate & Sanitize AI Output<br>(Schema, Timezone, Idempotency, No Fake Emails)"]
    LiveLLM --> ValAI
    
    ValAI --> CheckSinks{"Is TEST_MODE Active?"}
    
    CheckSinks -- True --> MockSinks["5A. Mock Task & Calendar & Gmail Sink<br>(Zero External Side-Effects)"]
    CheckSinks -- False --> LiveSinks["5B. Production Sinks:<br>1. Google Sheets (Append Tasks)<br>2. Google Calendar (Create Event)<br>3. Gmail (Create Draft)"]
    
    LiveSinks --> RecordTable["Record Meeting to Ledger<br>(n8n Data Table: ProcessedMeetings)"]
    RecordTable --> ExecRep["6. Generate Execution Report<br>(Metrics, Task Counts, Recipient Status)"]
    MockSinks --> ExecRep
```

---

## 2. Step-by-Step n8n Import Guide

### Option A: Import via n8n Web UI (Recommended)
1. Open your n8n web instance (e.g. `http://localhost:5678` or your n8n Cloud / self-hosted dashboard).
2. Click **Workflows** in the left sidebar.
3. Click the **Three Dots (...)** in the top-right corner and select **Import from File**.
4. Select `workflows/meeting_to_execution.json`.
5. The complete workflow will load onto your canvas with all nodes, connections, and JavaScript processing rules intact.

### Option B: Local Development Runner
If running locally via Docker:
```bash
docker run -it --rm \
  --name n8n \
  -p 5678:5678 \
  -v ~/.n8n:/home/node/.n8n \
  -e GENERIC_TIMEZONE="Asia/Kolkata" \
  -e TZ="Asia/Kolkata" \
  n8nio/n8n
```
Then import `workflows/meeting_to_execution.json` through the UI.

---

## 3. Triggering the Workflow

### Path 1: Manual Test Trigger (Zero External Dependencies)
1. Open the workflow in n8n.
2. Click on the **Manual Test Trigger** node.
3. Click **Test Step**.
4. The workflow will execute end-to-end using the built-in fixture (`meeting_01_growth_sync.json`), normalizing the transcript, extracting decisions, and generating simulated task records, calendar events, and a recap email draft in under 1 second.

### Path 2: Webhook Trigger (Fireflies or Custom Client)
Send an HTTP `POST` request to the webhook URL:
* **Production Webhook:** `http://localhost:5678/webhook/meeting-to-execution`
* **Test Webhook:** `http://localhost:5678/webhook-test/meeting-to-execution`

#### PowerShell Example:
```powershell
Invoke-RestMethod -Uri "http://localhost:5678/webhook-test/meeting-to-execution" `
  -Method Post `
  -InFile "test-data/sample_meetings/meeting_01_growth_sync.json" `
  -ContentType "application/json"
```

#### cURL Example:
```bash
curl -X POST "http://localhost:5678/webhook-test/meeting-to-execution" \
  -H "Content-Type: application/json" \
  --data-binary "@test-data/sample_meetings/meeting_01_growth_sync.json"
```

---

## 4. Key Guardrails & Behavior

### 1. Zero Invented Data (No Hallucinated Emails or Deadlines)
- If an attendee does not have an explicit, valid email address in the notes (e.g., Mateo Gomez in `meeting_02_latam_partnership.md`), the workflow **never invents a placeholder email**.
- Attendee lists only receive verified emails containing `@` and `.`.
- If no recipient email is available, the follow-up email draft is retained in the execution report with `draft_status: "RETAINED_NO_KNOWN_RECIPIENT"`, rather than dispatching to an unknown inbox.

### 3. Persistent Idempotency via n8n Data Tables
- Meeting processing deduplication uses native n8n Data Table nodes (`n8n-nodes-base.dataTable`):
  - Table name: `ProcessedMeetings`
  - Columns: `idempotency_key` (String), `meeting_id` (String), `processed_at` (Date).
- Before initiating AI extraction or external mutations, the workflow checks `ProcessedMeetings`. If a matching key exists, the run terminates early with `status: "DUPLICATE_SKIPPED"`, guaranteeing zero duplicate Google Calendar events, duplicate tasks, or redundant emails.
- In `TEST_MODE=true`, the check is simulated, ensuring safe execution without requiring a provisioned production Data Table.
- Note: `test-data/processed_meetings_ledger.json` is a test-mode local artifact used by offline test scripts, not a live production database.
- The system distinguishes between:
  - **Action Items:** Tasks with deadlines (e.g., "Configure 30 pilot licenses by Friday, Nov 20"). These are logged to Google Sheets / task backlog.
  - **Calendar Appointments:** Explicit meetings with agreed dates and times (e.g., "Review meeting Tuesday, Dec 1 at 4:00 PM IST"). Only these create Google Calendar events.

### 3. Timezone Consistency (`Asia/Kolkata`)
- All start and end datetimes are resolved in `Asia/Kolkata` (`+05:30`), preventing timezone drift across international partner syncs.

### 4. Human-in-the-Loop Approval for Outbound Email
- In production (`TEST_MODE=false`), the workflow connects to the Gmail API node using operation `draft.create`. It **never auto-sends**. The human operator reviews the draft in their Gmail Drafts folder and clicks Send.

---

## 5. Transitioning from TEST_MODE to Production

1. In `config/settings.example` or n8n Environment Variables, set:
   ```env
   TEST_MODE=false
   GEMINI_API_KEY=your_actual_google_ai_studio_api_key
   OPERATIONAL_SHEET_ID=your_actual_google_sheet_id
   ```
2. In n8n Credentials Manager:
   - Connect **Google OAuth2** (with Gmail, Calendar, and Sheets scopes enabled).
   - Link the credentials to the Google Sheets, Google Calendar, and Gmail nodes.
3. In Fireflies.ai:
   - Point the completed transcript webhook to `https://your-domain/webhook/meeting-to-execution`.

