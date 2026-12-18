"""Playwright offline functional, responsive, and visual QA for the Constructivist Svod Folio."""
from pathlib import Path
import tempfile
from playwright.sync_api import sync_playwright

if not __debug__:
    raise RuntimeError("Run without -O so assertions execute")

root = Path("docs").resolve()
index_url = (root / "index.html").as_uri()
tmp = Path(tempfile.gettempdir())

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    ctx = browser.new_context(offline=True, viewport={"width": 1366, "height": 860})
    page = ctx.new_page()
    errors = []
    net_reqs = []
    page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
    page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
    page.on("request", lambda r: net_reqs.append(r.url) if r.url.startswith("http") else None)

    page.goto(index_url)
    page.wait_for_load_state("networkidle")
    assert page.locator("h1").count() == 1

    # 1. Verify Cover + all 5 interactive plates render crisp SVGs simultaneously
    for stage in ["cover-svg-stage", "p1-stage", "p2-stage", "p3-stage", "p4-stage", "p5-stage"]:
        assert page.locator(f"#{stage} svg").count() == 1, f"Missing SVG in {stage}"

    # Capture Cover above the fold
    shot_cover = tmp / "svod-v2-cover.png"
    page.screenshot(path=str(shot_cover), full_page=False)

    # Capture Plate I
    page.locator("#plate-1").scroll_into_view_if_needed()
    shot_p1 = tmp / "svod-v2-plate1.png"
    page.screenshot(path=str(shot_p1), full_page=False)

    # Verify Copy R Code action on Plate I
    page.click("#p1-copy-r")
    page.wait_for_selector("#p1-copy-r.copied", timeout=1500)

    # 2. Verify Plate IV Matryoshka Trap live deduplication toggle + capture
    page.locator("#plate-4").scroll_into_view_if_needed()
    before = page.locator("#p4-stat").inner_text()
    assert "DEDUPED" in before
    page.click("#chk-reg-dedupe")
    after = page.locator("#p4-stat").inner_text()
    assert "PHANTOM" in after and after != before
    shot_p4 = tmp / "svod-v2-plate4-phantom.png"
    page.screenshot(path=str(shot_p4), full_page=False)
    page.click("#chk-reg-dedupe")  # restore

    # 3. Verify Plate V Elections table
    assert page.locator("#p5-table tbody tr").count() >= 11

    # 4. Verify Errata Forensics (13 items incl. ERR-ELEC-03 & su_territories_1991)
    assert page.locator("#err-table-wrap tbody tr").count() == 13
    err_txt = page.locator("#err-table-wrap tbody").inner_text()
    assert "ERR-ELEC-03" in err_txt and "su_territories_1991" in err_txt

    # 5. Verify Catalog & 3,135 regional indicator search
    assert page.locator("#cat-table-wrap tbody tr").count() == 145
    page.fill("#cat-query", "Y477110005")
    assert "ru26_01" in page.locator("#cat-table-wrap tbody").inner_text()
    page.click("#mode-indicators")
    assert "Y477110005" in page.locator("#cat-table-wrap tbody").inner_text()
    page.fill("#cat-query", "")
    page.click("#mode-datasets")

    # 6. Verify Bundled R datasets table
    assert page.locator("#bundled-table-wrap tbody tr").count() == 6

    # 7. Verify EN <-> RU bilingual toggle + capture Russian cover
    page.evaluate("window.scrollTo(0, 0)")
    page.click("#lang-toggle")
    assert page.locator("html").get_attribute("lang") == "ru"
    assert "СВОД" in page.locator("h1").inner_text()
    shot_ru = tmp / "svod-v2-cover-ru.png"
    page.screenshot(path=str(shot_ru), full_page=False)
    page.click("#lang-toggle")
    assert page.locator("html").get_attribute("lang") == "en"

    # 8. Verify responsive layout at 320, 640, 1366 with zero horizontal overflow
    for width in [320, 640, 1366]:
        page.set_viewport_size({"width": width, "height": 840})
        overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        assert not overflow, f"Horizontal overflow at width={width}"

    assert not errors, f"JS/console errors: {errors}"
    assert not net_reqs, f"Unexpected external HTTP requests: {net_reqs}"
    ctx.close()
    browser.close()

print(f"PASS Constructivist Web Explorer QA (0 errors, 0 external requests, 6 SVGs, 145 datasets + 3,135 indicators, 13 errata, EN/RU, 320/640/1366 responsive).")
print("Screenshots:", shot_cover, shot_p1, shot_p4, shot_ru)
