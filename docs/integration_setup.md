# Stimuler Growth Automation: Integration & Credential Setup Guide
*File: `docs/integration_setup.md`*
*Status: Complete Configuration Guide*

---

## 1. Overview
All workflows run on **n8n**. To ensure security and compliance:
- **Never commit credentials, API keys, or OAuth secrets to version control.**
- Configure credentials exclusively via the n8n UI Credentials Manager or environment variables (`.env`).
- For local testing without production keys, set `TEST_MODE=true` in `config/settings.example`.

---

## 2. n8n Deployment Options

### Option A: Local Run via npx (Quickest for Development)
```bash
npx n8n
# Access the web UI at http://localhost:5678
```

### Option B: Local Run via Docker
```bash
docker run -it --rm \
  --name n8n \
  -p 5678:5678 \
  -v ~/.n8n:/home/node/.n8n \
  -e GENERIC_TIMEZONE="Asia/Kolkata" \
  -e TZ="Asia/Kolkata" \
  n8nio/n8n
```

### Option C: n8n Cloud (Production)
Import workflow JSON files directly via **Workflows → Import from File**.

---

## 3. Google Workspace Setup (Gmail, Calendar, Sheets)

Workflows 1 & 2 interact with Gmail (drafts), Google Calendar (meetings), and Google Sheets (logging).

### Step 1: Create a Google Cloud Project
1. Navigate to the [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project: `stimuler-growth-automation`.
3. Enable the following APIs under **APIs & Services → Enable APIs and Services**:
   - **Gmail API**
   - **Google Calendar API**
   - **Google Sheets API**
   - **Google Drive API**

### Step 2: Configure OAuth Consent Screen
1. Go to **APIs & Services → OAuth consent screen**.
2. Select **User Type: Internal** (if using Google Workspace) or **External** (with your own email added as a Test User).
3. Fill in required App Name: `Stimuler Growth Automations`.
4. Add scopes:
   - `https://www.googleapis.com/auth/gmail.compose` (Allows creating drafts without auto-sending)
   - `https://www.googleapis.com/auth/gmail.readonly`
   - `https://www.googleapis.com/auth/calendar.events`
   - `https://www.googleapis.com/auth/spreadsheets`

### Step 3: Create OAuth Client Credentials
1. Go to **APIs & Services → Credentials → Create Credentials → OAuth client ID**.
2. Application type: **Web application**.
3. Name: `n8n OAuth Client`.
4. Authorized Redirect URIs:
   - If local n8n: `http://localhost:5678/rest/oauth2-credential/callback`
   - If n8n cloud: `https://<your-subdomain>.app.n8n.cloud/rest/oauth2-credential/callback`
5. Copy the generated **Client ID** and **Client Secret**.

### Step 4: Connect in n8n
1. In n8n, open **Credentials → Add Credential**.
2. Search for **Google OAuth2 API** (or native Gmail / Google Calendar / Google Sheets accounts).
3. Paste Client ID and Client Secret, then click **Connect my account** to authorize.

---

## 4. LLM API Providers (Gemini & Groq)

### Google Gemini API (Primary Engine)
1. Visit [Google AI Studio](https://aistudio.google.com/).
2. Click **Get API key** and generate a new key for your project.
3. In n8n:
   - Add credential: **Google Gemini API** (or use native LangChain Gemini Chat Model node `@n8n/n8n-nodes-langchain.lmChatGoogleGemini`).
   - Enter your `GEMINI_API_KEY`.
   - Recommended model: `gemini-3.8-flash` (GA Stable) or configurable via `GEMINI_MODEL` environment variable.
   - Note: Legacy models `gemini-1.5-flash` and `gemini-2.0-flash` are retired / shut down. All workflows standardize on `gemini-3.8-flash`.

### Groq API (High-Speed / Fallback Engine)
1. Visit [Groq Console](https://console.groq.com/).
2. Navigate to **API Keys** and generate an API key.
3. In n8n:
   - Add credential: **Groq API** (or use native LangChain Groq Chat Model node `@n8n/n8n-nodes-langchain.lmChatGroq`).
   - Enter your `GROQ_API_KEY`.
   - Recommended model: `llama-3.3-70b-versatile`.

---

## 5. Fireflies.ai Integration (Meeting Intelligence)

### Webhook Setup (Recommended)
1. In Fireflies.ai, navigate to **Integrations → Webhooks**.
2. Set the Webhook URL to your n8n Production Webhook URL:
   `https://<your-n8n-instance>/webhook/meeting-transcript`
3. Event Trigger: Select `Transcription completed`.
4. Generate and save the `FIREFLIES_WEBHOOK_SECRET` in your `.env` or n8n settings.

### API Key Setup (Alternative Polling)
1. Navigate to **Settings → Integrations → Developer API** in Fireflies.
2. Copy your API Key.
3. In n8n, use an **HTTP Request** node with Header:
   `Authorization: Bearer <FIREFLIES_API_KEY>`.

---

## 6. Trend Data Feeds & Public APIs

Workflow 3 uses free, permitted public feeds requiring zero paid credentials:
1. **Google Trends RSS (Official Trending Now Endpoints):**
   - Base URL: `https://trends.google.com/trending/rss?geo=IN` (India)
   - Base URL: `https://trends.google.com/trending/rss?geo=ID` (Indonesia)
   - Base URL: `https://trends.google.com/trending/rss?geo=BR` (Brazil)
   - Base URL: `https://trends.google.com/trending/rss?geo=AR` (Argentina)
2. **Reddit Public RSS:**
   - `https://www.reddit.com/r/devsarg/.rss` (LatAm Argentina devs)
   - `https://www.reddit.com/r/brdev/.rss` (Brazil devs)
   - `https://www.reddit.com/r/IELTS/.rss` (IELTS exam seekers)
3. Handled directly via the native n8n **RSS Feed Read** node (`n8n-nodes-base.rssFeedRead`).

---

## 7. ElevenLabs Voice API (Optional Voice Synthesis)

1. Sign up at [ElevenLabs.io](https://elevenlabs.io/).
2. Go to **Profile → API Keys** and generate a key.
3. In n8n, use an **HTTP Request** node to call:
   `POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}`
   Headers: `xi-api-key: <ELEVENLABS_API_KEY>`.
4. Only invoked when `elevenlabs_voice_spec.enabled == true`.

