"""
filter.py — AI-Based Job Matcher
Uses Google Gemini to score each job against Abhishek's profile.
"""

import json
import re
import google.generativeai as genai
from config import GEMINI_API_KEY, CANDIDATE_PROFILE, EXCLUDE_KEYWORDS, MIN_MATCH_SCORE, AI_MODEL

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel(AI_MODEL)



def contains_exclusion(description: str) -> bool:
    desc_lower = description.lower()
    for kw in EXCLUDE_KEYWORDS:
        if kw.lower() in desc_lower:
            return True
    return False


def score_job(job: dict) -> dict:
    prompt = f"""
You are a recruitment assistant helping a fresher Full Stack Developer find suitable jobs.

CANDIDATE PROFILE:
{CANDIDATE_PROFILE}

JOB POSTING:
Title: {job['title']}
Company: {job['company']}
Location: {job['location']}
Description:
{job['description'][:3000]}

TASK:
1. Score how well this job matches the candidate (0-100).
2. Extract the top 10 ATS keywords from the job description.
3. Provide a one-line reason for the score.

Respond ONLY in this exact JSON format with no extra text:
{{
  "match_score": <number>,
  "match_reason": "<one sentence>",
  "keywords": ["keyword1", "keyword2", ...]
}}
"""
    try:
        response = model.generate_content(prompt)
        raw = response.text.strip()
        raw = re.sub(r"```json|```", "", raw).strip()
        result = json.loads(raw)
        job["match_score"] = result.get("match_score", 0)
        job["match_reason"] = result.get("match_reason", "")
        job["keywords"] = result.get("keywords", [])
    except Exception as e:
        print(f"  Warning: Scoring failed for {job['title']}: {e}")
        job["match_score"] = 0
        job["match_reason"] = "Scoring error"
        job["keywords"] = []

    return job


def filter_jobs(jobs: list[dict]) -> list[dict]:
    print(f"\n[AI] Scoring {len(jobs)} jobs with AI...")
    scored = []

    for i, job in enumerate(jobs):
        print(f"  [{i+1}/{len(jobs)}] Scoring: {job['title']} @ {job['company']}")

        if contains_exclusion(job.get("description", "")):
            print(f"    [SKIP] Excluded (seniority keywords found)")
            continue

        job = score_job(job)
        scored.append(job)
        print(f"    [SCORE] {job['match_score']}/100 - {job['match_reason']}")

    qualified = [j for j in scored if j["match_score"] >= MIN_MATCH_SCORE]
    print(f"\n[OK] {len(qualified)} jobs qualified (score >= {MIN_MATCH_SCORE})")
    return qualified
