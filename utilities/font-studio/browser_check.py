"""Run against a dedicated preview process with synthetic input."""

import os
import shutil
import tempfile
from pathlib import Path

from PIL import Image, ImageFont
from playwright.sync_api import sync_playwright

from check_release import sample
from repertoire import EXTRA, MOE, audit


def check(browser, width, scope):
    page = browser.new_page(
        viewport=dict(width=width, height=820),
        is_mobile=width < 500,
        has_touch=width < 500,
    )
    requests = []
    page.on("request", lambda request: requests.append(request.url))
    page.on("pageerror", lambda e: print("error", e, flush=True))
    page.goto(os.getenv("PREVIEW", "http://127.0.0.1:3000"))
    page.set_default_timeout(15000)
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert page.locator("#camera").get_attribute("capture") == "environment"
    with tempfile.TemporaryDirectory() as tmp:
        photo = Path(tmp) / "test.png"
        Image.new("L", (160, 160), 255).save(photo)
        page.set_input_files("#file", photo)
        page.wait_for_selector("text=筆跡不清楚")
        sample(photo)
        page.set_input_files("#camera" if width < 500 else "#file", photo)
        page.wait_for_selector("#go:enabled")
        assert not any("/job" in u for u in requests)
        assert all(u.startswith(page.url) for u in requests)
        page.fill("#labels", "木")
        page.click("#go")
        page.wait_for_selector("text=辨識或分字不確定")
        page.fill("#labels", "春夏秋冬山川日月")
        page.click("#go")
        page.wait_for_timeout(300)
        page.click("#stop")
        page.wait_for_selector("text=已取消")
        page.wait_for_timeout(1600)
        page.select_option("#scope", scope)
        if width < 500:
            page.fill("#labels", "")
        page.click("#go")
        try:
            page.wait_for_selector(
                "#save", timeout=600000 if scope != "proof" else 20000
            )
        except Exception:
            print(page.inner_text("#msg"), flush=True)
            raise
        assert page.input_value("#labels") == "春夏秋冬山川日月"
        assert page.evaluate(
            "document.fonts.check('40px '+document.querySelector('#ink').style.fontFamily)"
        )
        with page.expect_download() as event:
            page.click("#save")
        file = Path(tmp) / "download.ttf"
        event.value.save_as(file)
        result = audit(file, ("春夏秋冬山川日月" if scope == "proof" else MOE) + EXTRA)
        assert result["coverage"] == 1 and not result["invalid"]
        assert ImageFont.truetype(str(file), 64).getmask("春夏").getbbox()
        print(
            width, scope, file.stat().st_size, page.inner_text("#summary"), flush=True
        )
    page.close()


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=os.getenv("BROWSER") or shutil.which("chromium")
        )
        check(browser, 390, "proof")
        check(browser, 1366, os.getenv("SCOPE", "proof"))
        browser.close()
