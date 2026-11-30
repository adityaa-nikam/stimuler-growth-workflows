# Stimuler Growth Automation: End-to-End System Architecture
*File: `demo-artifacts/architecture_overview.md`*  

---

```mermaid
flowchart TD
    subgraph INGRESS["Multi-Source Ingress Layer"]
        M_In["Fireflies.ai Webhook / Manual JSON<br>(Meeting Transcripts)"]
        E_In["Gmail Poller / Manual Fixture<br>(Inbound Inquiries)"]
        T_In["Google Trends 4-Country RSS<br>(IN, ID, BR, AR Trending Searches)"]
    end

    subgraph ORCHESTRATION["n8n Workflow Automation Core (Asia/Kolkata)"]
        subgraph WF1["Workflow 1: Meeting-to-Execution"]
            W1_Norm["Normalize Meeting Payload"]
            W1_Dedup["Check Idempotency Ledger<br>(n8n Data Table: ProcessedMeetings)"]
            W1_AI["Gemini 3.8 Flash Analysis<br>(Decisions, Tasks, Events)"]
            W1_Sinks["Dispatch Sinks<br>(TEST_MODE: Mock / Live: Real)"]
            W1_Norm --> W1_Dedup --> W1_AI --> W1_Sinks
        end

        subgraph WF2["Workflow 2: Email Intelligence"]
            W2_Norm["Normalize Inbound Email & Thread ID"]
            W2_AI["Gemini / Groq Triage<br>(Classification & Brand-Voice Draft)"]
            W2_Gate["Human-in-the-Loop Gate<br>(Create Threaded Gmail Draft)"]
            W2_Life["Periodic Poller (Every 4 Hours)<br>(Inspects Sent Status & Suppresses Overdue Reminders)"]
            W2_Norm --> W2_AI --> W2_Gate -. Sent Signal .-> W2_Life
        end

        subgraph WF3["Workflow 3: Trend-to-Campaign"]
            W3_Norm["Normalize 4-Country Signals & Synthetic Provenance"]
            W3_AI["Gemini Relevance & ICE Scoring<br>(10 Distinct Campaign Concepts)"]
            W3_Pack["Content Generation Asset Engine<br>(Reel Hooks, 35s Video Script, Carousel Outline)"]
            W3_Norm --> W3_AI --> W3_Pack
        end
    end

    subgraph SINKS["Workspace & Storage Destinations"]
        G_Cal["Google Calendar API<br>(Confirmed Events Only)"]
        G_Sheet["Google Sheets API<br>(Tasks & Campaign Backlog)"]
        G_Draft["Gmail Drafts Folder<br>(Zero Auto-Send)"]
        DT_Store["n8n Internal Data Tables<br>(Persistent Idempotency Ledger)"]
    end

    M_In --> W1_Norm
    E_In --> W2_Norm
    T_In --> W3_Norm

    W1_Sinks --> G_Cal
    W1_Sinks --> G_Sheet
    W1_Sinks --> G_Draft
    W1_Sinks --> DT_Store

    W2_Gate --> G_Draft
    W3_Pack --> G_Sheet
```

---

### Core Data Flows & Architectural Guarantees:
1. **Idempotency Guarantee:** Workflow 1 verifies meeting identifiers against `n8n Data Table: ProcessedMeetings` before creating downstream mutations, guaranteeing zero duplicate calendar bookings upon retry.
2. **Human-in-the-Loop Guarantee:** Workflow 2 strictly writes to the user's **Gmail Drafts** folder with in-thread headers (`threadId`). No automated email sending endpoint exists.
3. **Data Provenance Guarantee:** Workflow 3 strictly separates live Trending Now RSS daily search queries from synthetic qualitative demo fixtures, ensuring no fabricated metrics appear in production reports.

