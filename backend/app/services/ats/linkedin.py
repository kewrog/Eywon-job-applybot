from __future__ import annotations

import asyncio
from typing import Optional

from app.core.config import settings


class LinkedInEasyApply:
    """Best-effort LinkedIn Easy Apply automation.

    Assumes credentials provided via settings.LINKEDIN_EMAIL/PASSWORD.
    Highly brittle; controlled via settings.APPLY_AUTOMATION_ENABLED and
    settings.FETCHER_MODE=="live".
    """

    def __init__(self):
        self.enabled = bool(settings.APPLY_AUTOMATION_ENABLED)

    async def apply(self, page, url: str, *, email: Optional[str] = None, phone: Optional[str] = None, resume_path: Optional[str] = None) -> bool:
        if not self.enabled:
            return False
        if not (settings.LINKEDIN_EMAIL and settings.LINKEDIN_PASSWORD):
            return False

        # Login if needed
        try:
            await page.goto("https://www.linkedin.com/login", wait_until="networkidle")
            if "login" in page.url:
                await page.fill('input#username', settings.LINKEDIN_EMAIL)
                await page.fill('input#password', settings.LINKEDIN_PASSWORD)
                await page.click('button[type="submit"]')
                await page.wait_for_load_state("networkidle")
                await asyncio.sleep(1)
        except Exception:
            return False

        try:
            await page.goto(url, wait_until="networkidle")
            # Open Easy Apply modal if present
            try:
                btn = page.locator('button:has-text("Easy Apply")')
                if await btn.count() > 0:
                    await btn.first.click()
                    await asyncio.sleep(1)
                else:
                    # Some pages use data-control-name
                    btn2 = page.locator('[data-control-name="jobdetails_topcard_inapply"]')
                    if await btn2.count() > 0:
                        await btn2.first.click()
                        await asyncio.sleep(1)
            except Exception:
                pass

            # Fill steps: email/phone and resume where possible
            try:
                if email:
                    email_input = page.locator('input[type="email"], input[name*="email" i]')
                    if await email_input.count() > 0:
                        await email_input.first.fill(email)
                if phone:
                    phone_input = page.locator('input[type="tel"], input[name*="phone" i]')
                    if await phone_input.count() > 0:
                        await phone_input.first.fill(phone)
                if resume_path:
                    file_input = page.locator('input[type="file"]')
                    if await file_input.count() > 0:
                        await file_input.first.set_input_files(resume_path)
            except Exception:
                pass

            # Advance through steps
            for _ in range(5):
                try:
                    next_btn = page.locator('button[aria-label="Continue"], button:has-text("Next"), button:has-text("Review")')
                    if await next_btn.count() > 0:
                        await next_btn.first.click()
                        await asyncio.sleep(1)
                    else:
                        break
                except Exception:
                    break

            # Submit if present
            try:
                submit = page.locator('button:has-text("Submit"), button[aria-label="Submit application"]')
                if await submit.count() > 0:
                    await submit.first.click()
                    await asyncio.sleep(1)
                    return True
            except Exception:
                pass
        except Exception:
            return False

        return False
