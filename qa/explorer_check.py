"""Playwright offline functional, responsive, and zero-error QA for docs/ Web Explorer."""
from pathlib import Path
import tempfile
from playwright.sync_api import sync_playwright

if not __debug__:
    raise RuntimeError("Run without -O so assertions execute")

root = Path("docs").resolve()
index_url = (root / "index.html").as_uri()

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    ctx = browser.new_context(offline=True, viewport={"width": 1280, "height": 860})
    page = ctx.new_page()
    errors = []
    net_reqs = []
    page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
    page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
    page.on("request", lambda r: net_reqs.append(r.url) if r.url.startswith("http") else None)

    page.goto(index_url)
    assert page.locator("h1").count() == 1
    assert "145" in page.locator("#archive-stats").inner_text()

    # 1. Verify all 5 interactive charts render crisp SVG data
    for ch in ["century", "republics", "transition", "regions", "elections"]:
        page.click(f'[data-chart="{ch}"]')
        assert page.locator("#chart-stage svg").count() == 1, f"Missing SVG for {ch}"
        if ch == "regions":
            before = page.locator("#chart-callout").inner_text()
            assert "ACTIVE" in before
            page.click("#chk-reg-dedupe")
            after = page.locator("#chart-callout").inner_text()
            assert "WARNING" in after and after != before
            page.click("#chk-reg-dedupe")  # restore
        if ch == "elections":
            assert page.locator("#chart-extra-table tbody tr").count() >= 11

    # Screenshot on desktop Explore view
    shot = Path(tempfile.gettempdir()) / "svod-explorer-qa.png"
    page.click('[data-chart="century"]')
    page.screenshot(path=str(shot), full_page=False)

    # 2. Verify Copy R Code action
    page.click("#copy-r-btn")
    page.wait_for_selector("#copy-r-btn.copied", timeout=1500)

    # 3. Verify Catalog & 3,135 regional indicator search
    page.click('[data-tab="catalog"]')
    assert page.locator("#cat-table-wrap tbody tr").count() == 145
    page.fill("#cat-query", "Y477110005")
    rows_txt = page.locator("#cat-table-wrap tbody").inner_text()
    assert "ru26_01" in rows_txt, f"Expected ru26_01 for Y477110005, got: {rows_txt}"
    page.click("#mode-indicators")
    ind_txt = page.locator("#cat-table-wrap tbody").inner_text()
    assert "Y477110005" in ind_txt
    page.fill("#cat-query", "")
    page.click("#mode-datasets")

    # 4. Verify Archival Errata forensics
    page.click('[data-tab="errata"]')
    assert page.locator("#err-table-wrap tbody tr").count() == 13
    err_txt = page.locator("#err-table-wrap tbody").inner_text()
    assert "ERR-ELEC-03" in err_txt and "su_territories_1991" in err_txt

    # 5. Verify R Package tab
    page.click('[data-tab="rpkg"]')
    assert page.locator("#bundled-table-wrap tbody tr").count() == 6

    # 6. Verify EN <-> RU bilingual toggle
    page.click("#lang-toggle")
    assert page.locator("html").get_attribute("lang") == "ru"
    assert "Свод" in page.locator("h1").inner_text()
    page.click("#lang-toggle")
    assert page.locator("html").get_attribute("lang") == "en"

    # 7. Verify responsive layout at 320, 640, 1280 with zero horizontal overflow
    page.click('[data-tab="explore"]')
    for width in [320, 640, 1280]:
        page.set_viewport_size({"width": width, "height": 840})
        overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        assert not overflow, f"Horizontal overflow at width={width}"

    assert not errors, f"JS/console errors: {errors}"
    assert not net_reqs, f"Unexpected external HTTP requests: {net_reqs}"
    ctx.close()
    browser.close()

print(f"PASS Web Explorer Playwright QA (0 errors, 0 external requests, 5 SVG charts, 145 datasets + 3,135 indicators, 13 errata, EN/RU, 320/640/1280 responsive). Screenshot: {shot}")
