#!/usr/bin/env python3
"""
Stimuler Growth Automation Foundation Verification Harness
Checks directory structure, file integrity, JSON syntax, prompt placeholders, and settings template.
"""

import os
import sys
import json
import re

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

REQUIRED_FILES = [
    # Config
    "config/operator_style.md",
    "config/brand_voice.md",
    "config/settings.example",
    # Prompts
    "prompts/meeting_analysis.md",
    "prompts/email_classification.md",
    "prompts/email_drafting.md",
    "prompts/trend_analysis.md",
    "prompts/campaign_generation.md",
    "prompts/content_generation.md",
    # Test Data - Meetings
    "test-data/sample_meetings/meeting_01_growth_sync.json",
    "test-data/sample_meetings/meeting_02_latam_partnership.md",
    "test-data/sample_meetings/meeting_03_ielts_campaign_retro.json",
    # Test Data - Emails
    "test-data/sample_emails/email_01_b2b_bootcamp_collab.json",
    "test-data/sample_emails/email_02_user_feedback_pronunciation.json",
    "test-data/sample_emails/email_03_creator_sponsorship_pitch.json",
    "test-data/sample_emails/email_04_support_subscription_refund.json",
    # Test Data - Trends
    "test-data/sample_trends/trend_01_us_remote_hiring_surge.json",
    "test-data/sample_trends/trend_02_australia_whv_quota_opening.json",
    "test-data/sample_trends/trend_03_ai_accent_anxiety_tiktok.json",
    # Docs
    "docs/architecture.md",
    "docs/integration_setup.md",
    "docs/workflow_guides.md",
]

REQUIRED_SETTINGS = [
    "TEST_MODE",
    "TIMEZONE",
    "LLM_PROVIDER",
    "GEMINI_API_KEY",
    "GROQ_API_KEY",
    "REQUIRE_HUMAN_APPROVAL_EMAIL",
    "OPERATIONAL_SHEET_ID"
]

def check_files_exist():
    print("[1/5] Checking file and directory presence...")
    missing = []
    for rel_path in REQUIRED_FILES:
        full_path = os.path.join(BASE_DIR, rel_path)
        if not os.path.exists(full_path):
            missing.append(rel_path)
        else:
            size = os.path.getsize(full_path)
            if size == 0:
                missing.append(f"{rel_path} (EMPTY FILE)")
    if missing:
        print(f"❌ Missing or empty files: {missing}")
        return False
    print(f"✅ All {len(REQUIRED_FILES)} required foundational files present and non-empty.")
    return True

def validate_json_fixtures():
    print("[2/5] Validating JSON test fixtures...")
    json_fixtures = [f for f in REQUIRED_FILES if f.endswith(".json")]
    errors = []
    for rel_path in json_fixtures:
        full_path = os.path.join(BASE_DIR, rel_path)
        try:
            with open(full_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if not isinstance(data, (dict, list)):
                    errors.append(f"{rel_path}: Root is not an object or array")
        except Exception as e:
            errors.append(f"{rel_path}: JSON parse error: {str(e)}")
    if errors:
        print(f"❌ JSON Fixture errors:\n" + "\n".join(errors))
        return False
    print(f"✅ All {len(json_fixtures)} JSON fixtures are strictly valid JSON.")
    return True

def validate_prompt_placeholders():
    print("[3/5] Validating Prompt templates and variable placeholders...")
    prompts = [f for f in REQUIRED_FILES if f.startswith("prompts/") and f.endswith(".md")]
    errors = []
    placeholder_pattern = re.compile(r"\{\{([A-Z0-9_]+)\}\}")
    for rel_path in prompts:
        full_path = os.path.join(BASE_DIR, rel_path)
        with open(full_path, "r", encoding="utf-8") as f:
            content = f.read()
            placeholders = placeholder_pattern.findall(content)
            if not placeholders:
                errors.append(f"{rel_path}: No dynamic {{...}} placeholders detected")
            if "```json" not in content:
                errors.append(f"{rel_path}: Missing markdown ```json schema definition block")
    if errors:
        print(f"❌ Prompt template validation errors:\n" + "\n".join(errors))
        return False
    print(f"✅ All {len(prompts)} prompt templates have dynamic placeholders and strict JSON output schemas.")
    return True

def validate_settings_template():
    print("[4/5] Validating settings.example...")
    settings_path = os.path.join(BASE_DIR, "config/settings.example")
    with open(settings_path, "r", encoding="utf-8") as f:
        content = f.read()
    missing_vars = [var for var in REQUIRED_SETTINGS if var not in content]
    if missing_vars:
        print(f"❌ settings.example missing variables: {missing_vars}")
        return False
    print(f"✅ settings.example includes all critical configuration keys.")
    return True

def validate_timezone_and_guardrails():
    print("[5/5] Validating Timezone & Guardrails...")
    settings_path = os.path.join(BASE_DIR, "config/settings.example")
    with open(settings_path, "r", encoding="utf-8") as f:
        content = f.read()
    if "TIMEZONE=Asia/Kolkata" not in content:
        print("❌ Timezone not defaulted to Asia/Kolkata")
        return False
    if "TEST_MODE=true" not in content:
        print("❌ TEST_MODE not defaulted to true")
        return False

    brand_voice_path = os.path.join(BASE_DIR, "config/brand_voice.md")
    with open(brand_voice_path, "r", encoding="utf-8") as f:
        bv_content = f.read()
    if "Absolute Prohibitions" not in bv_content:
        print("❌ brand_voice.md missing Prohibitions section")
        return False

    print("✅ Timezone Asia/Kolkata, TEST_MODE=true, and brand guardrails verified.")
    return True

def main():
    print("=" * 60)
    print("STIMULER GROWTH AUTOMATION: FOUNDATION VERIFICATION")
    print("=" * 60)
    results = [
        check_files_exist(),
        validate_json_fixtures(),
        validate_prompt_placeholders(),
        validate_settings_template(),
        validate_timezone_and_guardrails()
    ]
    if all(results):
        print("=" * 60)
        print("🎉 ALL CHECKS PASSED: Common foundation is complete & verified!")
        print("=" * 60)
        sys.exit(0)
    else:
        print("❌ Verification failed.")
        sys.exit(1)

if __name__ == "__main__":
    main()

