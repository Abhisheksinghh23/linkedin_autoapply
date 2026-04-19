"""
apply.py — LinkedIn Easy Apply Automation
"""

import asyncio
import os
from playwright.async_api import Page
from config import CANDIDATE_NAME, CANDIDATE_EMAIL, CANDIDATE_PHONE, CANDIDATE_LOCATION


async def handle_easy_apply_modal(page: Page, cv_path: str, cover_letter_path: str) -> bool:
    max_steps = 15
    step = 0
    last_check = None

    while step < max_steps:
        await page.wait_for_timeout(2500)
        step += 1

        # Upload CV if file input exists
        try:
            file_inputs = await page.query_selector_all('input[type="file"]')
            for file_input in file_inputs:
                if cv_path and os.path.exists(cv_path):
                    await file_input.set_input_files(cv_path)
                    await page.wait_for_timeout(1500)
        except Exception as e:
            pass

        # Fill contact fields
        try:
            # Phone/Tel fields
            phone_inputs = await page.query_selector_all(
                'input[type="tel"], input[id*="phone"], input[name*="phone"], input[placeholder*="phone"]'
            )
            for inp in phone_inputs:
                try:
                    val = await inp.input_value()
                    if not val or val.strip() == "":
                        await inp.fill(CANDIDATE_PHONE)
                        await page.wait_for_timeout(300)
                except:
                    pass

            # Email fields
            email_inputs = await page.query_selector_all(
                'input[type="email"], input[id*="email"], input[name*="email"]'
            )
            for inp in email_inputs:
                try:
                    val = await inp.input_value()
                    if not val or val.strip() == "":
                        await inp.fill(CANDIDATE_EMAIL)
                        await page.wait_for_timeout(300)
                except:
                    pass
        except Exception as e:
            pass

        # Answer yes/no radio/dropdown questions
        try:
            radios = await page.query_selector_all('input[type="radio"]')
            for radio in radios:
                try:
                    label_text = (await radio.get_attribute("value") or "").lower()
                    aria_label = (await radio.get_attribute("aria-label") or "").lower()
                    
                    # Check for positive responses
                    if any(word in label_text or word in aria_label for word in ["yes", "true", "authorized", "eligible", "available"]):
                        is_checked = await radio.is_checked()
                        if not is_checked:
                            await radio.check()
                            await page.wait_for_timeout(300)
                except:
                    pass
        except Exception as e:
            pass

        # Fill numeric inputs (years, experience, etc)
        try:
            number_inputs = await page.query_selector_all(
                'input[type="number"], input[id*="year"], input[id*="experience"]'
            )
            for inp in number_inputs:
                try:
                    val = await inp.input_value()
                    if not val or val.strip() == "":
                        await inp.fill("0")
                        await page.wait_for_timeout(300)
                except:
                    pass
        except Exception as e:
            pass

        # Fill text inputs (name, location, etc)
        try:
            text_inputs = await page.query_selector_all('input[type="text"]:not([type="hidden"])')
            for inp in text_inputs:
                try:
                    placeholder = (await inp.get_attribute("placeholder") or "").lower()
                    field_id = (await inp.get_attribute("id") or "").lower()
                    
                    val = await inp.input_value()
                    if not val or val.strip() == "":
                        if "name" in placeholder or "name" in field_id:
                            await inp.fill(CANDIDATE_NAME)
                        elif "location" in placeholder or "city" in placeholder or "location" in field_id:
                            await inp.fill(CANDIDATE_LOCATION)
                        await page.wait_for_timeout(300)
                except:
                    pass
        except Exception as e:
            pass

        # Check for Submit button
        submit_found = False
        submit_selectors = [
            'button:has-text("Submit application")',
            'button[aria-label*="Submit"]',
            'button:has-text("Submit")',
            'button[data-tracking-control-name*="submit"]',
            'button.artdeco-button--primary:has-text("Submit")'
        ]
        
        for selector in submit_selectors:
            try:
                submit = await page.query_selector(selector)
                if submit and await submit.is_visible():
                    await submit.click()
                    await page.wait_for_timeout(2500)
                    print("    ✅ Application SUBMITTED!")
                    return True
            except:
                pass

        # Click Next/Continue/Review buttons
        clicked = False
        next_selectors = [
            ('button:has-text("Continue to next step")', "Continue to next step"),
            ('button:has-text("Next")', "Next"),
            ('button:has-text("Review")', "Review"),
            ('button:has-text("Review your application")', "Review your application"),
            ('button.artdeco-button--primary', "Primary button"),
        ]
        
        for selector, label in next_selectors:
            try:
                btns = await page.query_selector_all(selector)
                for btn in btns:
                    if await btn.is_visible():
                        btn_text = await btn.inner_text()
                        if any(word in btn_text.lower() for word in ["continue", "next", "review"]):
                            await btn.click()
                            await page.wait_for_timeout(1500)
                            clicked = True
                            break
                if clicked:
                    break
            except:
                pass

        if not clicked:
            # Check if we're done (success page)
            try:
                success_msg = await page.query_selector('text=applied|You\'ve applied|Application sent')
                if success_msg:
                    print("    ✅ Application SUBMITTED!")
                    return True
            except:
                pass
            
            if step >= max_steps - 1:
                print("    [STUCK] No Next/Continue button found")
                break

    return False


async def apply_to_job(page: Page, job: dict, cv_path: str, cover_letter_path: str) -> bool:
    try:
        print(f"    [PAGE] Opening job page...")
        await page.goto(job["url"])
        await page.wait_for_timeout(4000)

        # Try every possible Easy Apply selector
        easy_apply_btn = None
        selectors = [
            'button:has-text("Easy Apply")',
            'button:has-text("Apply")',
            'button[aria-label*="Easy Apply"]',
            'button[aria-label*="Apply"]',
            '.jobs-apply-button',
            '.jobs-apply-button--top-card',
        ]

        for selector in selectors:
            try:
                btn = await page.wait_for_selector(selector, timeout=3000)
                if btn:
                    is_visible = await btn.is_visible()
                    if is_visible:
                        easy_apply_btn = btn
                        print(f"    [BUTTON] Found Apply button with: {selector}")
                        break
            except:
                continue

        if not easy_apply_btn:
            print(f"    [SKIP] No Easy Apply button found — skipping")
            return False

        await easy_apply_btn.click()
        await page.wait_for_timeout(3000)

        return await handle_easy_apply_modal(page, cv_path, cover_letter_path)

    except Exception as e:
        print(f"    [ERROR] Apply failed: {e}")
        return False


async def run_applications(page: Page, jobs_with_docs: list[dict]) -> list[dict]:
    results = []

    for i, job in enumerate(jobs_with_docs):
        print(f"\n[APPLY] [{i+1}/{len(jobs_with_docs)}] Applying: {job['title']} @ {job['company']}")

        success = await apply_to_job(
            page,
            job,
            job.get("cv_path", ""),
            job.get("cover_letter_path", "")
        )

        job["applied"] = success
        job["status"] = "Applied" if success else "Failed"
        results.append(job)

        # Delay between applications
        await asyncio.sleep(6)

    return results