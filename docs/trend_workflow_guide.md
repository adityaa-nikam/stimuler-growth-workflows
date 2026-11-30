# Trend Intelligence & Campaign Generation: Operations & Import Guide
*Workflow File: `workflows/trend_to_campaign.json`*
*Status: Ready for Import & Execution*

---

## 1. Workflow Node Sequence & Architecture

```mermaid
flowchart TD
    Trigger1["1A. Schedule Trigger<br>(Daily at 9:00 AM IST)"] --> RSS_IN["Google Trends RSS (India - IN)"]
    Trigger1 --> RSS_ID["Google Trends RSS (Indonesia - ID)"]
    Trigger1 --> RSS_BR["Google Trends RSS (Brazil - BR)"]
    Trigger1 --> RSS_AR["Google Trends RSS (Argentina - AR)"]
    
    RSS_IN --> Norm["2. Normalize & Validate Trend Inputs<br>(Tag Geography, Feed URL, Timestamp)"]
    RSS_ID --> Norm
    RSS_BR --> Norm
    RSS_AR --> Norm
    
    Trigger2["1B. Webhook Trigger<br>(POST /webhook/trend-to-campaign)"] --> Norm
    Trigger3["1C. Manual Test Trigger"] --> SetFix["Set Sample Trend Fixtures"] --> Norm
    
    Norm --> CheckValid{"Is Valid Trend Input?"}
    CheckValid -- No --> ErrResp["Format Error Response (HTTP 400)"]
    CheckValid -- Yes --> CheckMode{"TEST_MODE or Mock?"}
    
    CheckMode -- True --> MockEngine["3A. Deterministic Trend Engine<br>(Relevance, 10 Ideas, ICE Ranking, Content Pack)"]
    CheckMode -- False --> LiveLLM["3B. Call Gemini API (gemini-3.8-flash)<br>(HTTP Request to Google AI Studio)"]
    
    MockEngine --> ValOutput["4. Validate & Sanitize Campaign Output<br>(Schema, ICE Math, Idea Diversity, Brand Rules)"]
    LiveLLM --> ValOutput
    
    ValOutput --> CheckSinks{"Is TEST_MODE Active?"}
    
    CheckSinks -- True --> MockSinks["5A. Mock Storage & Memory Sink<br>(Simulates Sheets Logging & Audio Synthesis)"]
    CheckSinks -- False --> LiveSinks["5B. Production Sinks:<br>1. Google Sheets (CampaignBacklog!A:G)<br>2. Optional ElevenLabs Voice Synthesis API"]
    
    MockSinks --> ExecRep["6. Generate Trend Execution Report"]
    LiveSinks --> ExecRep
```

---

## 2. Step-by-Step n8n Import Guide

### Option A: Import via n8n Web UI
1. Open your n8n web instance (`http://localhost:5678` or n8n Cloud).
2. Go to **Workflows** in the left sidebar.
3. Click the **Three Dots (...)** in the upper-right corner and select **Import from File**.
4. Choose `workflows/trend_to_campaign.json`.
5. The complete workflow will load onto your canvas with all 15 nodes and connection DAGs intact.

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

## 3. Input Triggers & Ingestion Paths

### Path 1: Manual Test Trigger (Zero External Dependencies)
1. Select the **Manual Test Trigger** node and click **Test Step**.
2. Loads all three sample trend fixtures (labeled as `[SYNTHETIC TEST FIXTURE - DEMO DATA ONLY]`):
   - `trend_01_us_remote_hiring_surge.json` (Synthetic LatAm nearshore hiring test fixture)
   - `trend_02_australia_whv_quota_opening.json` (Synthetic Indonesia WHV breakout test fixture)
   - `trend_03_ai_accent_anxiety_tiktok.json` (Synthetic TikTok accent anxiety test fixture)
3. Outputs **10 distinct campaign concepts**, calculates ICE scores, produces the winning campaign brief, and generates the complete content asset pack.

### Path 2: Scheduled Trigger (Daily 9:00 AM IST)
- Configured via cron expression `0 9 * * *` in `Asia/Kolkata` timezone.
- Triggers daily ingestion via the `Google Trends RSS Feed Reader` node (`https://trends.google.com/trending/rss?geo=IN`).

### Path 3: Manual Webhook Trigger
Send an HTTP `POST` request to ingest custom trend research:
```bash
curl -X POST "http://localhost:5678/webhook-test/trend-to-campaign" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Surge in US Tech Companies Hiring Remote Brazilian Engineers",
    "source": "Manual Research",
    "source_url": "https://example.com/fixtures/nearshore-tech-report",
    "description": "Recruiters report cognitive pause latency as the primary filter in tech screens."
  }'
```

---

## 4. Transparent ICE Ranking Framework

Every generated idea is evaluated across three dimensions (scale 1–10):
$$\text{ICE Score} = \frac{\text{Impact} + \text{Confidence} + \text{Ease}}{3}$$

> [!NOTE]
> ICE scores represent prioritization estimates for internal growth team roadmapping, NOT verified statistical predictions of campaign performance.

### Top 3 Ranked Campaigns:
1. **The 2-Second LatAm Tech Screen Drill (ICE: 8.67)**
   - *Impact: 9 | Confidence: 9 | Ease: 8*
   - *Rationale:* Directly aligns with the LatAm growth target for bilingual engineers preparing for US remote technical interviews.
2. **Lolos Interview WHV: The 7-Day Speaking Challenge (ICE: 8.33)**
   - *Impact: 9 | Confidence: 8 | Ease: 8*
   - *Rationale:* Focuses on Indonesian working holiday visa applicants with structured peer accountability in study batches.
3. **Phoneme Shock: Syllable Stress Teardown Series (ICE: 8.33)**
   - *Impact: 8 | Confidence: 9 | Ease: 8*
   - *Rationale:* Short-form educational video series focusing on syllable stress and cadence waveforms.

---

## 5. Complete Content Asset Generation (Winning Campaign)

For the #1 ranked campaign (*The 2-Second LatAm Tech Screen Drill*), the workflow generates:
1. **Three Distinct Reel Hooks:**
   - *Hook A (Pain):* "The real reason senior LatAm devs stumble in US technical screens in the first 10 minutes... and it's not their code."
   - *Hook B (Data):* "Recruiters don't reject your English because of grammar. They reject you because of conversational pause latency."
   - *Hook C (Curiosity):* "If native US interviewers keep asking 'sorry, can you repeat that?', check this one cadence metric."
2. **Full 35-Second Video Script:** Scene-by-scene timing, visual direction, spoken dialogue, on-screen text, and CTA.
3. **6-Slide Instagram Carousel Outline:** Slide-by-slide educational teardown from problem to diagnostic solution.
4. **Creator Collaboration Outreach DM:** Ready-to-send personalized message to `[Demo Persona: Regional Tech Creator]` (DevsRemotos community).
5. **Community Distribution Post:** Peer-to-peer case study for `r/devsarg` and `r/brdev` adhering to anti-spam protocols (no promotional links in post body).
6. **ElevenLabs Voice Spec:** Synthesizes voiceover preview using Rachel voice model.
7. **Three A/B Test Variations:** Problem-first vs. Data-first vs. Consequence-first.

