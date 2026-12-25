#!/usr/bin/env python3
"""Run a real Chromium journey against a local or already-running ProofPath server."""
from __future__ import annotations

import argparse
import os
import socket
import subprocess
import sys
import time
from contextlib import closing
from pathlib import Path
from urllib.request import urlopen

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def free_port():
    with closing(socket.socket()) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def wait_for_health(base_url, timeout=30):
    deadline = time.monotonic() + timeout
    last_error = None
    while time.monotonic() < deadline:
        try:
            with urlopen(base_url + "/api/health", timeout=2) as response:
                if response.status == 200:
                    return
        except OSError as exc:
            last_error = exc
        time.sleep(.25)
    raise RuntimeError(f"ProofPath did not become healthy at {base_url}: {last_error}")


def answer_assessment(page, choose_wrong=False):
    form = page.locator("#assessment-form")
    form.wait_for(state="visible")
    names = form.locator('input[type="radio"]').evaluate_all("els => [...new Set(els.map(el => el.name))]")
    for name in names:
        group = form.locator(f'input[type="radio"][name="{name}"]')
        (group.last if choose_wrong else group.first).check()
    fields = form.locator('input[type="text"]')
    for index in range(fields.count()):
        fields.nth(index).fill("not sure" if choose_wrong else "3")
    form.locator('button[type="submit"]').click()
    page.get_by_text("Assessment recorded:", exact=False).wait_for(timeout=10000)


def run_journey(base_url):
    errors, page_errors, failed_responses = [], [], []
    screenshot = os.getenv("PROOFPATH_BROWSER_SCREENSHOT", "/tmp/proofpath-guided-journey.png")
    failure_screenshot = os.getenv("PROOFPATH_BROWSER_FAILURE_SCREENSHOT", "/tmp/proofpath-browser-failure.png")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--no-sandbox"])
        context = browser.new_context(viewport={"width": 1440, "height": 1100})
        page = context.new_page()
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda exc: page_errors.append(str(exc)))
        page.on("response", lambda response: failed_responses.append(
            f"{response.status} {response.url}"
        ) if response.status >= 400 and not response.url.endswith("/favicon.ico") else None)
        try:
            page.goto(base_url, wait_until="networkidle", timeout=20000)
            assert "ProofPath" in page.title()
            assert "Alex" in page.locator("#learner-name").inner_text()
            assert page.locator("#graph .graph-node-group").count() == 4
            assert "Fictional learner" in page.locator(".hero-note").inner_text()
            page.locator("#run-story").click()
            page.wait_for_function(
                "() => document.querySelector('#story-status')?.textContent.includes('Story complete')",
                timeout=30000,
            )

            assert page.locator("#metric-sessions").inner_text().strip() == "2"
            assert page.locator("#metric-observations").inner_text().strip() == "16"
            assert page.locator("#metric-accuracy").inner_text().strip() == "63%"
            assert page.locator("#metric-demonstrated").inner_text().strip() == "1/4"
            assert page.locator("#tutor-response .source-card").count() >= 1
            assert page.locator("#learning-path .review-state b").filter(has_text="ACCEPTED").count() == 1
            assert page.locator("#history tbody tr").count() == 2
            assert page.locator(".journey-step.done").count() == 4
            assert "not evidence of real learning gain" in page.locator("#assessment-area .story-result").inner_text().lower()
            assert page_errors == [], page_errors
            assert errors == [], errors
            assert failed_responses == [], failed_responses

            page.screenshot(path=screenshot, full_page=True)
            result = {
                "browser": "Playwright Chromium",
                "guided_story": "PASS",
                "baseline": "2/8",
                "follow_up": "8/8",
                "observations": 16,
                "observed_accuracy": "63%",
                "prototype_demonstrated": "1/4",
                "educator_path_review": "ACCEPTED",
                "curriculum_sources": page.locator("#tutor-response .source-card").count(),
                "history_rows": page.locator("#history tbody tr").count(),
                "completed_story_steps": page.locator(".journey-step.done").count(),
                "success_screenshot": screenshot,
                "console_errors": errors,
                "page_errors": page_errors,
                "failed_http_responses": failed_responses,
                "result": "PASS",
            }

            page.locator("#reset-demo").click()
            page.wait_for_function("document.querySelector('#metric-sessions')?.textContent.trim() === '0'")
            assert page.locator("#metric-observations").inner_text().strip() == "0"
            assert page_errors == [], page_errors
            assert errors == [], errors
            assert failed_responses == [], failed_responses
            result["scoped_reset"] = "PASS"
            return result
        except Exception:
            page.screenshot(path=failure_screenshot, full_page=True)
            raise
        finally:
            context.close()
            browser.close()



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default=None)
    args = parser.parse_args()
    process = None
    base_url = args.base_url
    try:
        if not base_url:
            port = free_port()
            base_url = f"http://127.0.0.1:{port}"
            process = subprocess.Popen(
                [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port)],
                cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        wait_for_health(base_url)
        print("ProofPath real-browser workflow:", run_journey(base_url))
        return 0
    except (AssertionError, RuntimeError, PlaywrightError, PlaywrightTimeoutError) as exc:
        print(f"ProofPath real-browser workflow FAILED: {exc}", file=sys.stderr)
        return 1
    finally:
        if process is not None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)


if __name__ == "__main__":
    raise SystemExit(main())
