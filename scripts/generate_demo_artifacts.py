import os
import sys
import json

sys.path.insert(0, os.path.abspath("."))
from scripts.test_meeting_workflow import normalize_meeting_input, analyze_meeting_deterministic
from scripts.test_email_workflow import normalize_email_input, classify_and_draft_email_deterministic

os.makedirs("demo-artifacts", exist_ok=True)

# 1. Sanitized Meeting Output
with open("test-data/sample_meetings/meeting_01_growth_sync.json", "r", encoding="utf-8") as f:
    mtg_raw = json.load(f)
norm_m = normalize_meeting_input(mtg_raw)
out_m = analyze_meeting_deterministic(norm_m)

# Wrap in the execution report format
meeting_demo_artifact = {
    "status": "TEST_MODE_COMPLETED",
    "workflow": "Meeting-to-Execution Automation",
    "execution_timestamp": "2026-11-16T00:36:00Z",
    "mode": "TEST_MODE",
    "meeting_metadata": {
        "meeting_id": out_m["meeting_id"],
        "title": out_m["meeting_title"],
        "date": out_m["meeting_date"],
        "idempotency_key": f"idemp_{out_m['meeting_id']}_{out_m['meeting_date']}"
    },
    "extracted_intelligence": {
        "summary": out_m["summary"],
        "decisions": out_m["decisions"],
        "action_items": out_m["action_items"],
        "calendar_events": out_m["calendar_events"],
        "follow_up_email": out_m["follow_up_email"],
        "uncertainties": out_m["uncertainties"]
    },
    "simulated_sinks": {
        "google_sheets": {
            "status": "SIMULATED_ROWS_CREATED",
            "sheet_name": "GrowthSprintTasks",
            "rows_appended_count": len(out_m["action_items"])
        },
        "google_calendar": {
            "status": "SIMULATED_GCAL_EVENT_CREATED",
            "events_scheduled_count": len(out_m["calendar_events"]),
            "event_summary": out_m["calendar_events"][0]["title"]
        },
        "gmail_draft": {
            "status": "SIMULATED_DRAFT_CREATED",
            "draft_subject": out_m["follow_up_email"]["subject"],
            "recipients_count": len(out_m["follow_up_email"]["to"]),
            "human_approval_required": True,
            "auto_sent": False
        },
        "idempotency_ledger": {
            "target": "n8n_data_table:ProcessedMeetings",
            "status": "SIMULATED_LEDGER_RECORDED"
        }
    }
}

with open("demo-artifacts/sanitized_meeting_output.json", "w", encoding="utf-8") as f:
    json.dump(meeting_demo_artifact, f, indent=2)

# 2. Sanitized Email Output
with open("test-data/sample_emails/email_01_b2b_bootcamp_collab.json", "r", encoding="utf-8") as f:
    em_raw = json.load(f)
norm_e = normalize_email_input(em_raw)
out_e = classify_and_draft_email_deterministic(norm_e)

email_demo_artifact = {
    "status": "TEST_MODE_COMPLETED",
    "workflow": "Email Intelligence & Automation",
    "execution_timestamp": "2026-11-16T00:36:00Z",
    "mode": "TEST_MODE",
    "inbound_metadata": {
        "message_id": norm_e["message_id"],
        "thread_id": norm_e["thread_id"],
        "sender": norm_e["sender_email"],
        "subject": norm_e["subject"]
    },
    "triage_and_classification": {
        "category": out_e["category"],
        "priority": out_e["priority"],
        "sentiment": out_e["sentiment"],
        "summary": out_e["summary"],
        "recommended_action": out_e["recommended_action"],
        "key_information": out_e["key_information"]
    },
    "style_matched_draft": {
        "draft_subject": out_e["draft_subject"],
        "draft_body": out_e["draft_body"],
        "human_approval_required": True,
        "auto_sent": False
    },
    "follow_up_lifecycle": {
        "current_state": "awaiting_approval",
        "timer_status": "INACTIVE (Follow-up deadline is NULL until human clicks send in Gmail)",
        "follow_up_after_hours": out_e["follow_up_after_hours"],
        "follow_up_deadline": None,
        "reply_suppression_enabled": True
    },
    "threading_spec": {
        "thread_id": norm_e["thread_id"],
        "in_reply_to_header": norm_e["message_id"],
        "references_header": norm_e["message_id"],
        "live_placement_status": "UNVERIFIED (Requires live Google Workspace OAuth)"
    }
}

with open("demo-artifacts/sanitized_email_output.json", "w", encoding="utf-8") as f:
    json.dump(email_demo_artifact, f, indent=2)

# 3. Sanitized Trend-to-Campaign Output
trend_demo_artifact = {
    "status": "TEST_MODE_COMPLETED",
    "workflow": "Trend Intelligence & Campaign Generation",
    "execution_timestamp": "2026-11-16T00:36:00Z",
    "mode": "TEST_MODE",
    "signals_ingested": [
        {
            "provenance": "synthetic_fixture",
            "fixture_id": "SYNTH-TREND-LATAM-001",
            "topic": "[SYNTHETIC TEST FIXTURE] US Tech Nearshore Hiring in Latin America",
            "geography": "Latin America (Brazil, Argentina, Colombia)",
            "source": "Synthetic Research Fixture",
            "metrics": None,
            "metrics_note": "No unverified metrics fabricated"
        },
        {
            "provenance": "synthetic_fixture",
            "fixture_id": "SYNTH-TREND-ID-002",
            "topic": "[SYNTHETIC TEST FIXTURE] Google Trends Daily Search: IELTS WHV Australia in Indonesia",
            "geography": "Indonesia (Jakarta, Surabaya, Bandung)",
            "source": "Google Trends Daily Search (ID)",
            "source_url": "https://trends.google.com/trending/rss?geo=ID",
            "metrics": None,
            "metrics_note": "Daily trending search queries; no keyword historical growth percentage claimed"
        },
        {
            "provenance": "synthetic_fixture",
            "fixture_id": "SYNTH-TREND-GLOBAL-003",
            "topic": "[SYNTHETIC TEST FIXTURE] Social Discussion: Robotic Accent & Speech Cadence Anxiety",
            "geography": "Global / India / ESL",
            "source": "Community Observation",
            "metrics": None,
            "metrics_note": "Qualitative observation fixture; zero unverified view counts fabricated"
        }
    ],
    "ideation_and_ice_ranking": {
        "total_campaign_ideas_generated": 10,
        "ranking_methodology": "ICE Prioritization Estimates: (Impact + Confidence + Ease) / 3",
        "top_three_campaigns": [
            {
                "rank": 1,
                "name": "The 2-Second LatAm Tech Screen Drill",
                "icp": "LatAm bilingual software engineers preparing for US remote technical interviews",
                "channel": "Instagram Reels, TikTok & r/devsarg / r/brdev tech subreddits",
                "ice_score": 8.67,
                "breakdown": {"impact": 9, "confidence": 9, "ease": 8}
            },
            {
                "rank": 2,
                "name": "Lolos Interview WHV: The 7-Day Speaking Challenge",
                "icp": "Indonesian working holiday visa applicants needing functional speaking clearance",
                "channel": "TikTok Indonesia, Instagram Reels & Telegram study batches",
                "ice_score": 8.33,
                "breakdown": {"impact": 9, "confidence": 8, "ease": 8}
            },
            {
                "rank": 3,
                "name": "Phoneme Shock: Syllable Stress Teardown Series",
                "icp": "Intermediate non-native professionals experiencing robotic speech anxiety",
                "channel": "Short-form video with split-screen waveform diagnostics",
                "ice_score": 8.33,
                "breakdown": {"impact": 8, "confidence": 9, "ease": 8}
            }
        ]
    },
    "winning_campaign_assets": {
        "campaign_id": "CAMP-LATAM-001",
        "campaign_name": "The 2-Second LatAm Tech Screen Drill",
        "reel_hooks": [
            "The real reason senior LatAm devs stumble in US technical screens in the first 10 minutes... and it's not their code.",
            "Recruiters don't reject your English because of grammar. They reject you because of conversational pause latency.",
            "If native US interviewers keep asking 'sorry, can you repeat that?', check this one cadence metric."
        ],
        "video_script_35s": {
            "duration": "35 seconds",
            "target_pacing": "140 wpm",
            "scenes": [
                {
                    "timestamp": "0:00-0:05",
                    "visual": "Close-up of IDE code editor switching to a simulated video call UI showing 'Interview Ended'.",
                    "spoken_audio": "You can solve a hard LeetCode problem in 20 minutes, but still get rejected in the first 5 minutes of a US remote screen.",
                    "on_screen_text": "Why senior devs fail screens (not code)"
                },
                {
                    "timestamp": "0:05-0:15",
                    "visual": "Waveform diagnostic comparison: choppy pause pattern vs native conversational rhythm.",
                    "spoken_audio": "It's rarely your grammar. Recruiters listen for pause latency. When an architectural question hits, an 8-second hesitation sounds like lack of confidence, not thinking time.",
                    "on_screen_text": "The 2-Second Pause Rule"
                },
                {
                    "timestamp": "0:15-0:28",
                    "visual": "Screen recording of Stimuler live phoneme and latency drill giving real-time feedback on filler words.",
                    "spoken_audio": "Stimuler doesn't teach grammar rules. It runs real-time speech drills that diagnose cognitive pause latency and syllable stress so you sound clear under interview pressure.",
                    "on_screen_text": "Live Latency Feedback Drill"
                },
                {
                    "timestamp": "0:28-0:35",
                    "visual": "Final CTA card with waveform graphic.",
                    "spoken_audio": "Try the 2-minute technical speech screen drill free on Stimuler. Link in bio.",
                    "on_screen_text": "Test your speech latency free -> Stimuler.ai"
                }
            ]
        },
        "creator_outreach_dm": {
            "recipient_persona": "[Demo Persona: Regional Tech Creator] (DevsRemotos Community)",
            "message": "Hey! Loved your recent breakdown on tech screening hurdles for regional engineers. At Stimuler, we built a speech diagnostic tool targeting conversational pause latency in technical screens. Would love to send a complimentary sandbox for your developer cohort if you think it would help. No pitch, just feedback!"
        }
    }
}

with open("demo-artifacts/sanitized_trend_output.json", "w", encoding="utf-8") as f:
    json.dump(trend_demo_artifact, f, indent=2)

print("✅ Generated sanitized meeting, email, and trend artifacts.")
