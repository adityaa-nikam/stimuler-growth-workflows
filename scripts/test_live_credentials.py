import os
import json
import urllib.request
import urllib.error

def load_env():
    env = {}
    if os.path.exists(".env"):
        with open(".env", "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip()
    return env

env = load_env()
gemini_key = env.get("GEMINI_API_KEY")
groq_key = env.get("GROQ_API_KEY")
fireflies_key = env.get("FIREFLIES_API_KEY")

print("============================================================")
print("TESTING LIVE APIS WITH PROVIDED CREDENTIALS")
print("============================================================")

# 1. TEST GROQ API
print("\n[1/3] Testing Groq API...")
if groq_key:
    groq_models = ["qwen/qwen3.8-27b", "openai/gpt-oss-120b", "openai/gpt-oss-20b"]
    for m in groq_models:
        url = "https://api.groq.com/openai/v1/chat/completions"
        payload = {
            "model": m,
            "messages": [{"role": "user", "content": "Respond with only: GROQ_VERIFIED"}],
            "max_tokens": 10
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {groq_key}",
                "Content-Type": "application/json",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
            }
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                reply = data["choices"][0]["message"]["content"].strip()
                print(f"✅ Groq API PASSED: HTTP {resp.status}, Model: {m}, Response: '{reply}'")
                break
        except urllib.error.HTTPError as e:
            err_body = e.read().decode('utf-8', errors='ignore')
            print(f"⚠️ Groq API ({m}) HTTP {e.code} - {err_body[:100]}")
        except Exception as e:
            print(f"⚠️ Groq API ({m}) ERROR: {e}")
else:
    print("⚠️ No GROQ_API_KEY found.")

# 2. TEST FIREFLIES API
print("\n[2/3] Testing Fireflies API (GraphQL)...")
if fireflies_key:
    url = "https://api.fireflies.ai/graphql"
    query = {
        "query": "query { user { email name } }"
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(query).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {fireflies_key}",
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0"
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if "errors" in data:
                print(f"⚠️ Fireflies API responded with GraphQL errors: {data['errors']}")
            else:
                user_info = data.get("data", {}).get("user", {})
                print(f"✅ Fireflies API PASSED: HTTP {resp.status}, Authenticated as: {user_info.get('name', 'User')} ({user_info.get('email', 'No Email')})")
    except urllib.error.HTTPError as e:
        err_body = e.read().decode('utf-8', errors='ignore')
        print(f"❌ Fireflies API FAILED: HTTP {e.code} - {err_body}")
    except Exception as e:
        print(f"❌ Fireflies API ERROR: {e}")
else:
    print("⚠️ No FIREFLIES_API_KEY found.")

# 3. TEST GEMINI API
print("\n[3/3] Testing Gemini API...")
if gemini_key:
    # Test gemini-3.1-flash-lite (active workhorse), gemma-4, and check gemini-3.8-flash
    gemini_models = ["gemini-3.1-flash-lite", "gemma-4-26b-a4b-it", "gemini-3.8-flash"]
    for m in gemini_models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={gemini_key}"
        payload = {
            "contents": [{"parts": [{"text": "Say 'GEMINI_OK'"}]}]
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json"
            }
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                print(f"✅ Gemini API PASSED: HTTP {resp.status}, Model: {m}, Response: '{text}'")
                break
        except urllib.error.HTTPError as e:
            err_body = e.read().decode('utf-8', errors='ignore')
            print(f"⚠️ Gemini API ({m}) HTTP {e.code}: {err_body[:120]}")
        except Exception as e:
            print(f"⚠️ Gemini API ({m}) ERROR: {e}")
else:
    print("⚠️ No GEMINI_API_KEY found.")
