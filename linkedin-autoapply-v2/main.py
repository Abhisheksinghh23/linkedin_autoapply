"""
main.py — LinkedIn Auto-Apply Orchestrator
Runs the full pipeline:
  1. Scrape jobs from LinkedIn
  2. Filter + score with AI
  3. Tailor CV per job
  4. Generate cover letter per job
  5. Auto-apply via Easy Apply
  6. Log everything
"""

import asyncio
from playwright.async_api import async_playwright

from scraper import login, get_all_jobs
from filter import filter_jobs
from cv_tailor import create_tailored_cv
from cover_letter import create_cover_letter
from apply import run_applications
from tracker import init_db, already_applied, log_application, print_summary
from config import MAX_APPLICATIONS, LINKEDIN_EMAIL, LINKEDIN_PASSWORD


async def main():
    print("=" * 55)
    print("  [BOT] LinkedIn Auto-Apply System — Starting")
    print("=" * 55)

    # Initialize tracker DB
    init_db()

    # ── Step 1: Scrape Jobs ──────────────────────────────────
    print("\n[SCRAPER] Step 1: Scraping LinkedIn jobs...")
    all_jobs = await get_all_jobs()

    if not all_jobs:
        print("[ERROR] No jobs found. Check your LinkedIn credentials and search settings.")
        return

    # ── Step 2: Filter Already-Applied Jobs ─────────────────
    new_jobs = [j for j in all_jobs if not already_applied(j["job_id"])]
    print(f"\n[INFO] {len(all_jobs) - len(new_jobs)} already applied — {len(new_jobs)} new jobs to evaluate")

    if not new_jobs:
        print("[OK] All found jobs already applied to. Run again later for new listings.")
        return

    # ── Step 3: AI Filter + Score ────────────────────────────
    print("\n[AI] Step 2: AI scoring and filtering...")
    qualified_jobs = filter_jobs(new_jobs)

    if not qualified_jobs:
        print("[ERROR] No jobs met the match threshold. Try lowering MIN_MATCH_SCORE in config.py")
        return

    # Limit applications per run
    jobs_to_apply = qualified_jobs[:MAX_APPLICATIONS]
    print(f"\n[TARGET] Applying to {len(jobs_to_apply)} jobs (limit: {MAX_APPLICATIONS})")

    # ── Step 4: Tailor CVs + Cover Letters ──────────────────
    print("\n[CV] Step 3: Tailoring CVs and cover letters...")
    for job in jobs_to_apply:
        job["cv_path"] = create_tailored_cv(job)
        job["cover_letter_path"] = create_cover_letter(job)

    # ── Step 5: Auto-Apply ───────────────────────────────────
    print("\n[APPLY] Step 4: Starting auto-apply...")
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        await login(page)

        jobs_to_apply = await run_applications(page, jobs_to_apply)

        await browser.close()

    # ── Step 6: Log Results ──────────────────────────────────
    print("\n[RESULTS] Step 5: Logging results...")
    for job in jobs_to_apply:
        log_application(job)

    print_summary()
    print("\n[OK] Done! Check logs/applications.csv for the full report.")
    print("=" * 55)


if __name__ == "__main__":
    asyncio.run(main())
