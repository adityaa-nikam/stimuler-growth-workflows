# Stimuler Growth Automation: Email Automation Playbooks & Routing Rules
*File: `config/email_playbooks.md`*
*Status: Configurable Email Policy Rules*

---

## 1. Overview & Policy Principles
These playbooks govern how incoming emails are classified, triaged, and drafted. 
The system adheres to three non-negotiable operational principles:
1. **Human-in-the-Loop:** All generated emails are placed into **Gmail Drafts** (linked to the thread when possible). **No email is ever auto-sent.**
2. **Zero Hallucination of Terms:** The AI must never invent pricing, discount codes, refund promises, partnership commitments, or product features.
3. **Identity Alignment:** The tone must match [operator_style.md](file:///c:/Users/adiit/Desktop/STIMULER/config/operator_style.md) (scannable, action-oriented, low-friction) while honoring [brand_voice.md](file:///c:/Users/adiit/Desktop/STIMULER/config/brand_voice.md) (empathetic, non-judgmental, scientific speech metrics).

---

## 2. Standard Playbook Rules

### RULE 1: Creator & Influencer Inbound (`CREATOR_INFLUENCER`)
* **Trigger Condition:** Emails from TikTok, YouTube, Instagram, or podcast creators proposing sponsorships, affiliate partnerships, or review integrations.
* **Extraction Fields:**
  - Creator Name & Handle / Channel URL
  - Primary Platform & Audience Size / Geography
  - Proposed Collaboration Deliverables (e.g. 1 dedicated video, 3 vertical shorts)
  - Quoted Rates or Affiliate Request
* **Triage & Routing:**
  - If audience matches core wedges (LatAm tech remote workers, Indonesian WHV, IELTS seekers): **Priority = HIGH**.
  - If audience is broad or unverified: **Priority = MEDIUM**.
* **Drafting Guidelines:**
  - Friendly, creator-first tone.
  - Acknowledge their content niche directly.
  - Request media kit / viewer demographic breakdown (if missing).
  - Propose testing a performance-based pilot (fixed fee + trial conversion bonus) or ask for their rate card.
  - Suggest specific Stimuler hooks (e.g. phoneme waveform test, stress-timed cadence demo).
* **Follow-Up Policy:**
  - Set follow-up reminder after **72 hours** (3 business days).

---

### RULE 2: B2B & Educational Partnerships (`PARTNERSHIP_B2B`)
* **Trigger Condition:** Emails from coding bootcamps, universities, recruitment agencies, or BPO firms inquiring about bulk licenses, pilot programs, or custom interview tracks.
* **Extraction Fields:**
  - Organization Name & Sender Role
  - Student / Candidate Cohort Size & Timing
  - Specific Speaking Hurdle (e.g. US remote phone screens, IELTS cut-offs)
  - Requested Commercial Model (group licensing, API integration, pilot)
* **Triage & Routing:**
  - Cohort size > 50 or immediate hiring deadline: **Priority = HIGH**.
  - Standard inquiry: **Priority = MEDIUM**.
* **Drafting Guidelines:**
  - Concise, professional operator tone.
  - Validate their placement challenge using Stimuler speech data (cognitive pause latency, syllable stress).
  - Propose a low-friction 20-minute exploratory sync with 2 specific time options in `Asia/Kolkata` / UTC.
  - Offer a free pilot sandbox for 10–20 students.
* **Follow-Up Policy:**
  - Set follow-up reminder after **48 hours** (2 business days).

---

### RULE 3: Product Feedback & Feature Requests (`USER_FEEDBACK_PRODUCT`)
* **Trigger Condition:** Emails from active users sharing praise, constructive feedback on speech analysis, phoneme detection nuances, or requesting new practice tracks.
* **Extraction Fields:**
  - User Name & Account Email
  - Target Language / Native Language Context (e.g. Brazilian Portuguese, Spanish, Bahasa Indonesia)
  - Specific Metric Mentioned (e.g. intonation curves, 'th' phoneme, WPM)
  - Feature Suggestion or Bug Report
* **Triage & Routing:**
  - Priority = **MEDIUM** (or **HIGH** if reporting critical diagnostic degradation).
* **Drafting Guidelines:**
  - Warm, deeply empathetic, highly encouraging.
  - Validate their progress (celebrating interviews won or scores improved).
  - Explain how the AI phoneme engine evaluates the sound in question.
  - Note that their feedback has been logged directly with the speech engineering team.
* **Operational Action:**
  - Append feedback entry to `ProductInsights` Google Sheet table.
  - No sales pitch or upgrade push.

---

### RULE 4: Support & Billing Inquiries (`SUPPORT_BILLING`)
* **Trigger Condition:** Payment issues, duplicate billing, refund requests, cancellation requests, or login failures.
* **Extraction Fields:**
  - User Account Email & Transaction Dates / Amounts
  - Exact Issue Description (e.g. charged twice, renewal cancellation)
* **Triage & Routing:**
  - Priority = **HIGH** or **URGENT**.
* **Drafting Guidelines:**
  - **CRITICAL SAFEGUARD:** The AI must **NEVER** promise a refund, state an unauthorized dollar amount, or fabricate billing policies.
  - Generate an immediate acknowledgment confirming receipt and providing an internal ticket reference.
  - State that the billing specialist is reviewing the account ledger and will resolve the issue within 24 hours.
* **Operational Action:**
  - Apply label `Growth/Support_Escalated`.
  - Alert support lead via notification sink.

---

### RULE 5: Internal Team Syncs (`INTERNAL_TEAM`)
* **Trigger Condition:** Emails originating from `@stimuler.ai` or designated team members regarding sprint planning, metrics, or operational tasks.
* **Extraction Fields:**
  - Action items, decisions requested, blockers.
* **Drafting Guidelines:**
  - Direct operator persona (bulleted updates, clear next steps, zero corporate fluff).

---

### RULE 6: Newsletters & Industry Updates (`NEWSLETTER`)
* **Trigger Condition:** Subscriptions, industry reports, tech news digests.
* **Action:**
  - Generate a 2-sentence key takeaway summary if relevant to LatAm tech or English learning trends.
  - **Do NOT create reply drafts.** Archive or mark as read.

---

### RULE 7: Spam & Cold Solicitation (`SPAM_SOLICITATION`)
* **Trigger Condition:** Unsolicited SEO services, offshore dev agency pitches, link exchanges, or automated phishing.
* **Action:**
  - Categorize as `SPAM_SOLICITATION` (Priority: `NONE`).
  - **Do NOT delete, do NOT send replies, do NOT click unsubscribe links.**
  - Optionally apply label `Growth/Spam_Review` for weekly batch inspection.

