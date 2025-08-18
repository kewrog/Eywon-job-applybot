from __future__ import annotations
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.storage import artifacts_dir
from app.models.application import Application, ApplicationStep, Artifact
from app.models.job import JobClean
from app.models.user import Profile
from app.services.telemetry import log_event


class ApplyAgent:
    def __init__(self, db: Session):
        self.db = db

    async def prefill_and_pause(
        self,
        user_id: int,
        job_id: Optional[int] = None,
        url: Optional[str] = None,
        *,
        headless: Optional[bool] = None,
    ) -> Dict[str, Any]:
        if not url:
            if not job_id:
                raise ValueError("Either job_id or url is required")
            job = self.db.query(JobClean).filter(JobClean.id == job_id).first()
            if not job or not job.application_url:
                raise ValueError("Application URL not found for job")
            url = job.application_url

        # Create Application if not exists
        app = self.db.query(Application).filter(
            Application.user_id == user_id,
            Application.job_clean_id == (job_id or 0)
        ).first() if job_id else None
        if not app:
            app = Application(user_id=user_id, job_clean_id=job_id or 0, status="sourced", application_url=url)
            self.db.add(app)
            self.db.commit()
            self.db.refresh(app)

        step = ApplicationStep(
            application_id=app.id,
            step_name="prefill",
            step_order=1,
            step_status="in_progress",
        )
        self.db.add(step)
        self.db.commit()
        self.db.refresh(step)

        screenshot_path = None
        try:
            # Lazy import to keep optional when playwright isn't installed
            from playwright.async_api import async_playwright
            async with async_playwright() as p:
                launch_headless = settings.PLAYWRIGHT_HEADLESS if headless is None else headless
                browser = await p.chromium.launch(
                    headless=launch_headless,
                    args=['--no-sandbox', '--disable-dev-shm-usage'],
                )
                page = await browser.new_page()
                try:
                    await page.goto(url, wait_until="networkidle", timeout=settings.PLAYWRIGHT_TIMEOUT)
                    await asyncio.sleep(1)
                    # TODO: real form-filling flows per site; placeholder scroll
                    await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    outdir = artifacts_dir(user_id, app.id)
                    screenshot_path = str(outdir / f"apply_prefill_{int(datetime.now(timezone.utc).timestamp())}.png")
                    await page.screenshot(path=screenshot_path, full_page=True)
                    await asyncio.sleep(0.5)
                finally:
                    await page.close()
                    await browser.close()
        except Exception:
            # Playwright not available or page load failed; continue without screenshot
            screenshot_path = None

        # Save artifact and update step
        if screenshot_path:
            artifact = Artifact(
                application_id=app.id,
                artifact_type="screenshot",
                file_path=screenshot_path,
                mime_type="image/png",
            )
            self.db.add(artifact)

        step.step_status = "completed"
        step.completed_at = datetime.now(timezone.utc)
        self.db.commit()

        app.status = "sourced"  # still not submitted
        self.db.commit()

        return {
            "application_id": app.id,
            "status": "paused_at_submit",
            "url": url,
            "screenshot": screenshot_path,
        }

    async def auto_submit(
        self,
        user_id: int,
        job_id: Optional[int] = None,
        url: Optional[str] = None,
        *,
        headless: Optional[bool] = None,
    ) -> Dict[str, Any]:
        if not settings.APPLY_AUTOMATION_ENABLED:
            return {"status": "disabled"}
        # Resolve URL if only job_id provided
        if not url:
            if not job_id:
                raise ValueError("Either job_id or url is required")
            job = self.db.query(JobClean).filter(JobClean.id == job_id).first()
            if not job or not job.application_url:
                raise ValueError("Application URL not found for job")
            url = job.application_url

        # Ensure application exists
        app = self.db.query(Application).filter(
            Application.user_id == user_id,
            Application.job_clean_id == (job_id or 0)
        ).first() if job_id else None
        if not app:
            app = Application(user_id=user_id, job_clean_id=job_id or 0, status="sourced", application_url=url)
            self.db.add(app)
            self.db.commit()
            self.db.refresh(app)

        # Helper for recording granular steps
        current_order = 2
        async def record_step(name: str, status: str, error: Optional[str] = None):
            nonlocal current_order
            s = ApplicationStep(
                application_id=app.id,
                step_name=f"auto_submit:{name}",
                step_order=current_order,
                step_status=status,
                error_message=error,
                completed_at=datetime.now(timezone.utc) if status in ("completed", "failed", "skipped") else None,
            )
            current_order += 1
            self.db.add(s)
            self.db.commit()

        async def with_retry(name: str, coro, retries: int = 2, base_delay_ms: int = 300):
            last_err = None
            for attempt in range(retries + 1):
                try:
                    await coro()
                    await record_step(name, "completed")
                    return True
                except Exception as e:  # noqa: BLE001
                    last_err = str(e)
                    if attempt < retries:
                        await asyncio.sleep((base_delay_ms * (2 ** attempt)) / 1000.0)
                        continue
                    await record_step(name, "failed", error=last_err)
                    return False

        # Pull profile info
        prof: Optional[Profile] = self.db.query(Profile).filter(Profile.user_id == user_id).first()
        first = getattr(prof, "first_name", "") if prof else ""
        last = getattr(prof, "last_name", "") if prof else ""
        # get user via application relationship
        user_email = None
        try:
            from app.models.user import User as _User
            u = self.db.query(_User).filter(_User.id == user_id).first()
            user_email = getattr(u, "email", None)
        except Exception:
            pass
        phone = getattr(prof, "phone", None) if prof else None
        resume_path = getattr(prof, "resume_file_path", None) if prof else None

        submitted = False
        error_msg: Optional[str] = None
        try:
            from playwright.async_api import async_playwright
            async with async_playwright() as p:
                launch_headless = settings.PLAYWRIGHT_HEADLESS if headless is None else headless
                browser = await p.chromium.launch(
                    headless=launch_headless,
                    args=['--no-sandbox', '--disable-dev-shm-usage'],
                )
                page = await browser.new_page()
                try:
                    await page.goto(url, wait_until="networkidle", timeout=settings.PLAYWRIGHT_TIMEOUT)
                    # Detect common providers by URL
                    u = url.lower()
                    if "boards.greenhouse.io" in u:
                        await with_retry("fill_first_name", lambda: page.fill('input[name="first_name"]', first)) if first else await record_step("fill_first_name", "skipped")
                        await with_retry("fill_last_name", lambda: page.fill('input[name="last_name"]', last)) if last else await record_step("fill_last_name", "skipped")
                        await with_retry("fill_email", lambda: page.fill('input[type="email"]', user_email)) if user_email else await record_step("fill_email", "skipped")
                        await with_retry("fill_phone", lambda: page.fill('input[type="tel"]', phone)) if phone else await record_step("fill_phone", "skipped")
                        if resume_path:
                            async def _upload():
                                file_input = page.locator('input[type="file"]')
                                if await file_input.count() > 0:
                                    await file_input.set_input_files(resume_path)
                                else:
                                    raise RuntimeError("file input not found")
                            await with_retry("upload_resume", _upload)
                        else:
                            await record_step("upload_resume", "skipped")
                        async def _submit():
                            submit_btn = page.locator('button[type="submit"], input[type="submit"]')
                            if await submit_btn.count() > 0:
                                await submit_btn.first.click()
                            else:
                                raise RuntimeError("submit not found")
                        ok = await with_retry("submit", _submit)
                        submitted = submitted or ok
                    elif "jobs.lever.co" in u or "apply.lever.co" in u:
                        await with_retry("fill_email", lambda: page.fill('input[type="email"]', user_email)) if user_email else await record_step("fill_email", "skipped")
                        await with_retry("fill_name", lambda: page.fill('input[name="name"]', f"{first} {last}")) if (first and last) else await record_step("fill_name", "skipped")
                        await with_retry("fill_phone", lambda: page.fill('input[type="tel"]', phone)) if phone else await record_step("fill_phone", "skipped")
                        if resume_path:
                            async def _upload2():
                                file_input = page.locator('input[type="file"]')
                                if await file_input.count() > 0:
                                    await file_input.set_input_files(resume_path)
                                else:
                                    raise RuntimeError("file input not found")
                            await with_retry("upload_resume", _upload2)
                        else:
                            await record_step("upload_resume", "skipped")
                        async def _submit2():
                            submit_btn = page.locator('button[type="submit"], input[type="submit"]')
                            if await submit_btn.count() > 0:
                                await submit_btn.first.click()
                            else:
                                raise RuntimeError("submit not found")
                        ok = await with_retry("submit", _submit2)
                        submitted = submitted or ok
                    elif "smartrecruiters.com" in u:
                        await with_retry("fill_email", lambda: page.fill('input[type="email"]', user_email)) if user_email else await record_step("fill_email", "skipped")
                        await with_retry("fill_first_name", lambda: page.fill('input[name*="first" i]', first)) if first else await record_step("fill_first_name", "skipped")
                        await with_retry("fill_last_name", lambda: page.fill('input[name*="last" i]', last)) if last else await record_step("fill_last_name", "skipped")
                        await with_retry("fill_phone", lambda: page.fill('input[type="tel"]', phone)) if phone else await record_step("fill_phone", "skipped")
                        if resume_path:
                            async def _upload3():
                                file_input = page.locator('input[type="file"]')
                                if await file_input.count() > 0:
                                    await file_input.set_input_files(resume_path)
                                else:
                                    raise RuntimeError("file input not found")
                            await with_retry("upload_resume", _upload3)
                        else:
                            await record_step("upload_resume", "skipped")
                        async def _consents():
                            consents = page.locator('input[type="checkbox"]')
                            cnt = await consents.count()
                            for i in range(min(3, cnt)):
                                try:
                                    await consents.nth(i).check()
                                except Exception:
                                    pass
                        await with_retry("check_consents", _consents)
                        async def _submit3():
                            submit_btn = page.locator('button:has-text("Apply"), button[type="submit"], input[type="submit"]')
                            if await submit_btn.count() > 0:
                                await submit_btn.first.click()
                            else:
                                raise RuntimeError("submit not found")
                        ok = await with_retry("submit", _submit3)
                        submitted = submitted or ok
                    elif "taleo.net" in u:
                        await with_retry("fill_email", lambda: page.fill('input[type="email"], input[name*="email" i]', user_email)) if user_email else await record_step("fill_email", "skipped")
                        await with_retry("fill_first_name", lambda: page.fill('input[name*="first" i]', first)) if first else await record_step("fill_first_name", "skipped")
                        await with_retry("fill_last_name", lambda: page.fill('input[name*="last" i]', last)) if last else await record_step("fill_last_name", "skipped")
                        await with_retry("fill_phone", lambda: page.fill('input[type="tel"], input[name*="phone" i]', phone)) if phone else await record_step("fill_phone", "skipped")
                        if resume_path:
                            async def _upload4():
                                file_input = page.locator('input[type="file"]')
                                if await file_input.count() > 0:
                                    await file_input.set_input_files(resume_path)
                                else:
                                    raise RuntimeError("file input not found")
                            await with_retry("upload_resume", _upload4)
                        else:
                            await record_step("upload_resume", "skipped")
                        async def _next():
                            btn = page.locator('button:has-text("Next"), a:has-text("Next")')
                            if await btn.count() > 0:
                                await btn.first.click()
                                await page.wait_for_timeout(500)
                        await with_retry("next", _next)
                        async def _submit4():
                            submit_btn = page.locator('button:has-text("Submit"), input[type="submit"]')
                            if await submit_btn.count() > 0:
                                await submit_btn.first.click()
                            else:
                                raise RuntimeError("submit not found")
                        ok = await with_retry("submit", _submit4)
                        submitted = submitted or ok
                    elif "myworkdayjobs.com" in u or "workday" in u:
                        if resume_path:
                            async def _upload5():
                                file_input = page.locator('input[type="file"]')
                                if await file_input.count() > 0:
                                    await file_input.set_input_files(resume_path)
                                else:
                                    raise RuntimeError("file input not found")
                            await with_retry("upload_resume", _upload5)
                        else:
                            await record_step("upload_resume", "skipped")
                        if user_email:
                            await with_retry("fill_email", lambda: page.fill('input[type="email"], input[name*="email" i]', user_email))
                        else:
                            await record_step("fill_email", "skipped")
                        async def _advance():
                            for label in ["Apply", "Apply Now", "Submit"]:
                                btn = page.get_by_role("button", name=label)
                                if await btn.count() > 0:
                                    await btn.first.click()
                                    await page.wait_for_timeout(500)
                        await with_retry("advance_buttons", _advance)
                        async def _submit5():
                            submit_btn = page.locator('button[type="submit"], input[type="submit"]')
                            if await submit_btn.count() > 0:
                                await submit_btn.first.click()
                            else:
                                raise RuntimeError("submit not found")
                        ok = await with_retry("submit", _submit5)
                        submitted = submitted or ok
                    elif "ashbyhq.com" in u:
                        await with_retry("fill_email", lambda: page.fill('input[type="email"]', user_email)) if user_email else await record_step("fill_email", "skipped")
                        await with_retry("fill_first_name", lambda: page.fill('input[name*="first" i]', first)) if first else await record_step("fill_first_name", "skipped")
                        await with_retry("fill_last_name", lambda: page.fill('input[name*="last" i]', last)) if last else await record_step("fill_last_name", "skipped")
                        await with_retry("fill_phone", lambda: page.fill('input[type="tel"]', phone)) if phone else await record_step("fill_phone", "skipped")
                        if resume_path:
                            async def _upload6():
                                file_input = page.locator('input[type="file"]')
                                if await file_input.count() > 0:
                                    await file_input.set_input_files(resume_path)
                                else:
                                    raise RuntimeError("file input not found")
                            await with_retry("upload_resume", _upload6)
                        else:
                            await record_step("upload_resume", "skipped")
                        async def _submit6():
                            submit_btn = page.locator('button:has-text("Submit"), button[type="submit"], input[type="submit"]')
                            if await submit_btn.count() > 0:
                                await submit_btn.first.click()
                            else:
                                raise RuntimeError("submit not found")
                        ok = await with_retry("submit", _submit6)
                        submitted = submitted or ok
                    else:
                        # Generic attempt: fill first few inputs and submit
                        if user_email:
                            await with_retry("fill_email_generic", lambda: page.locator('input[type="email"]').first.fill(user_email))
                        else:
                            await record_step("fill_email_generic", "skipped")
                        if first and last:
                            async def _fill_name_generic():
                                name_field = page.locator('input[name*="name" i]')
                                if await name_field.count() > 0:
                                    await name_field.first.fill(f"{first} {last}")
                                else:
                                    raise RuntimeError("name input not found")
                            await with_retry("fill_name_generic", _fill_name_generic)
                        else:
                            await record_step("fill_name_generic", "skipped")
                        async def _submit_generic():
                            submit_btn = page.locator('button[type="submit"], input[type="submit"]')
                            if await submit_btn.count() > 0:
                                await submit_btn.first.click()
                            else:
                                raise RuntimeError("submit not found")
                        ok = await with_retry("submit_generic", _submit_generic)
                        submitted = submitted or ok
                finally:
                    await page.close()
                    await browser.close()
        except Exception as e:
            error_msg = str(e)

        # Record summary step at end
        summary_error = None if submitted else (error_msg or "auto-apply not supported for this site")
        await record_step("summary", "completed" if submitted else "failed", summary_error)
        app.status = "applied" if submitted else "sourced"
        self.db.commit()

        # Telemetry event
        try:
            log_event(
                self.db,
                user_id,
                "application_submitted" if submitted else "application_submit_failed",
                "apply_agent",
                event_level=("info" if submitted else "warning"),
                event_data={"url": url, "application_id": app.id, "error": summary_error},
                application_id=app.id,
                job_id=job_id,
            )
        except Exception:
            pass

        return {
            "application_id": app.id,
            "status": "submitted" if submitted else "not_supported",
            "url": url,
            "error": summary_error,
        }

