"""
scraper.py — LinkedIn Job Scraper
Scrapes job listings using Playwright (headless browser).
"""

import asyncio
import re
from playwright.async_api import async_playwright
from config import LINKEDIN_EMAIL, LINKEDIN_PASSWORD, JOB_TITLES, LOCATIONS


async def login(page):
    """Log into LinkedIn manually."""
    await page.goto("https://www.linkedin.com/login")
    print("[WAIT] Please log in manually in the browser window...")
    print("[WAIT] You have 60 seconds to log in...")
    
    try:
        await page.wait_for_url("https://www.linkedin.com/feed/**", timeout=60000)
        print("[OK] Logged in successfully!")
        # Give LinkedIn time to fully load session cookies and data
        await page.wait_for_timeout(3000)
    except:
        print("[WARN] Login timeout or navigation failed, but continuing...")
        await page.wait_for_timeout(5000)



async def scrape_jobs(page, title: str, location: str, max_jobs: int = 50) -> list[dict]:
    """Scrape LinkedIn Easy Apply jobs for a given title + location."""
    jobs = []
    search_url = (
        f"https://www.linkedin.com/jobs/search/?"
        f"keywords={title.replace(' ', '%20')}"
        f"&location={location.replace(' ', '%20')}"
        f"&f_AL=true"   # Easy Apply filter
        f"&f_E=1,2"     # Entry level + Associate
        f"&sortBy=DD"   # Most recent first
    )

    print(f"    [NAVIGATE] Going to: {search_url[:80]}...")
    
    retry_count = 0
    while retry_count < 3:
        try:
            print(f"    [ATTEMPT] Try {retry_count + 1}/3...")
            await page.goto(search_url, timeout=60000, wait_until="domcontentloaded")
            print(f"    [OK] Page loaded")
            break
        except Exception as e:
            retry_count += 1
            print(f"    [ERROR] Load failed: {str(e)[:50]}")
            if retry_count < 3:
                await page.wait_for_timeout(2000)
            else:
                print(f"    [SKIP] Max retries reached, skipping this search...")
                return []
    
    await page.wait_for_timeout(4000)

    job_cards_seen = set()
    print(f"    [DEBUG] Starting to extract job details...")

    # Get all visible job cards - NO SCROLLING to avoid LinkedIn bot detection
    cards = await page.query_selector_all(".jobs-search__results-list li, .job-card-container")
    
    if not cards:
        print(f"    [WARN] No job cards found - page may not have loaded properly")
        await page.wait_for_timeout(2000)
        cards = await page.query_selector_all(".jobs-search__results-list li, .job-card-container")
    
    if cards:
        print(f"    [DEBUG] Found {len(cards)} job cards, extracting details...")

    for idx, card in enumerate(cards):
        try:
            if len(jobs) >= max_jobs:
                print(f"    [DONE] Reached max_jobs limit ({max_jobs})")
                break
                
            job_id_el = await card.get_attribute("data-job-id") or await card.get_attribute("data-entity-urn")
            if not job_id_el or job_id_el in job_cards_seen:
                continue
            
            job_cards_seen.add(job_id_el)

            # Click card to load details
            try:
                await card.click()
                await page.wait_for_timeout(800)
            except:
                pass

            # Extract job info
            job = await extract_job_details(page, job_id_el)
            if job:
                jobs.append(job)
                print(f"  [{idx+1}] Found: {job['title']} @ {job['company']}")
                
        except Exception as e:
            pass

    print(f"    [DONE] Extracted {len(jobs)} jobs total")
    return jobs


async def extract_job_details(page, job_id: str) -> dict | None:
    """Extract job details from the currently open job panel."""
    try:
        title = await page.inner_text(".job-details-jobs-unified-top-card__job-title, .jobs-unified-top-card__job-title")
        company = await page.inner_text(".job-details-jobs-unified-top-card__company-name, .jobs-unified-top-card__company-name")
        location = await page.inner_text(".job-details-jobs-unified-top-card__bullet, .jobs-unified-top-card__bullet")

        # Get full job description
        try:
            description_el = await page.query_selector(".jobs-description__content, .jobs-box__html-content")
            description = await description_el.inner_text() if description_el else ""
        except:
            description = ""

        # Get job URL
        job_url = page.url

        # Check if Easy Apply button exists
        easy_apply = await page.query_selector('button[aria-label*="Easy Apply"], .jobs-apply-button')
        has_easy_apply = easy_apply is not None

        return {
            "job_id": job_id,
            "title": title.strip(),
            "company": company.strip(),
            "location": location.strip(),
            "description": description.strip(),
            "url": job_url,
            "has_easy_apply": has_easy_apply
        }
    except Exception as e:
        return None


async def get_all_jobs() -> list[dict]:
    """Main scraping function — scrapes all title + location combinations."""
    all_jobs = []

    print("\n[INFO] Starting browser for job scraping...")
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        print("[LOGIN] Opening LinkedIn login page...")
        await login(page)
        print("[SUCCESS] Login complete! Now scraping jobs...")

        for title in JOB_TITLES:
            for location in LOCATIONS:
                print(f"\n[SEARCH] Searching: '{title}' in '{location}'")
                jobs = await scrape_jobs(page, title, location, max_jobs=25)
                all_jobs.extend(jobs)
                if jobs:
                    print(f"    [COLLECTED] Found {len(jobs)} jobs")
                await asyncio.sleep(2)

        print(f"\n[CLOSING] Closing browser (found {len(all_jobs)} total jobs so far)...")
        await browser.close()

    # Deduplicate by job_id
    seen = set()
    unique_jobs = []
    for job in all_jobs:
        if job["job_id"] not in seen:
            seen.add(job["job_id"])
            unique_jobs.append(job)

    print(f"\n[OK] Total unique jobs found: {len(unique_jobs)}")
    return unique_jobs
