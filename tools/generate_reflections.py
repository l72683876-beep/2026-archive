#!/usr/bin/env python3
"""Regenerate the AI reflections for the archive.

Calls the Gemini API (Google AI Studio) with the real milestone data in
milestones.json and rewrites data/reflections.json. Run manually:

    export GEMINI_API_KEY=...   # your Google AI Studio key
    python3 tools/generate_reflections.py

Or let GitHub Actions do it on schedule (see .github/workflows/refresh.yml).
"""
import json, os, sys, urllib.request

MODEL = "gemini-2.5-flash"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

PROMPT = """You are writing the AI reflection section for a developer's 2026
personal archive site. Use ONLY the facts in the JSON below, do not invent
anything. Output STRICT JSON only: {"reflections":[{"title":"...","text":"2-3
sentences, honest first-person developer voice, plain English"},...],
"questions":["4 short first-person questions a developer asks their future
self about 2027"]}. Make 4 reflections: one about shipping fast, one about
killing your own project, one about defending what you built, one about asking.

FACTS:
"""

def main():
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        sys.exit("Set GEMINI_API_KEY first.")
    facts = open(os.path.join(ROOT, "milestones.json")).read()
    body = {
        "contents": [{"parts": [{"text": PROMPT + facts}]}],
        "generationConfig": {"temperature": 0.7},
    }
    req = urllib.request.Request(
        URL,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        resp = json.load(r)
    text = resp["candidates"][0]["content"]["parts"][0]["text"]
    text = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    out = json.loads(text)
    out["generator"] = f"{MODEL} via Gemini API"
    out["generated_on"] = __import__("datetime").date.today().isoformat()
    with open(os.path.join(ROOT, "data", "reflections.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("Wrote data/reflections.json")

if __name__ == "__main__":
    main()
