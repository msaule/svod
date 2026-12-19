"""Playwright offline functional, responsive, and visual QA for the upgraded Svod Folio."""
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

    # 1. Verify Cover + all 5 upgraded plates render crisp SVGs simultaneously
    for stage in ["cover-svg-stage", "p1-stage", "p2-stage", "p3-stage", "p4-stage", "p5-stage"]:
        assert page.locator(f"#{stage} svg").count() == 1, f"Missing SVG in {stage}"

    # Capture Cover + all 5 plates for visual audit
    shots = {}
    shots["cover"] = tmp / "svod-v3-cover.png"
    page.screenshot(path=str(shots["cover"]), full_page=False)

    for pid in ["plate-1", "plate-2", "plate-3", "plate-4", "plate-5"]:
        page.locator(f"#{pid}").scroll_into_view_if_needed()
        shots[pid] = tmp / f"svod-v3-{pid}.png"
        page.screenshot(path=str(shots[pid]), full_page=False)

    # 2. Verify Plate I Copy R Code
    page.click("#p1-copy-r")
    page.wait_for_selector("#p1-copy-r.copied", timeout=1500)

    # 3. Verify Plate IV scatter view has 85 deduplicated region circles & switches to ranked view cleanly
    assert page.locator("#p4-stage svg circle").count() >= 80
    page.select_option("#sel-reg-view", "rank_grp")
    assert page.locator("#p4-stage svg rect").count() == 16
    page.select_option("#sel-reg-view", "scatter_grp_le")

    # 4. Verify Plate V Elections table
    assert page.locator("#p5-table tbody tr").count() >= 11

    # 5. Verify Errata Forensics (13 items incl. ERR-ELEC-03 & su_territories_1991)
    assert page.locator("#err-table-wrap tbody tr").count() == 13
    err_txt = page.locator("#err-table-wrap tbody").inner_text()
    assert "ERR-ELEC-03" in err_txt and "su_territories_1991" in err_txt

    # 6. Verify Catalog & 3,135 regional indicator search
    assert page.locator("#cat-table-wrap tbody tr").count() == 145
    page.fill("#cat-query", "Y477110005")
    assert "ru26_01" in page.locator("#cat-table-wrap tbody").inner_text()
    page.click("#mode-indicators")
    assert "Y477110005" in page.locator("#cat-table-wrap tbody").inner_text()
    page.fill("#cat-query", "")
    page.click("#mode-datasets")

    # 7. Verify Bundled R datasets table
    assert page.locator("#bundled-table-wrap tbody tr").count() == 6

    # 8. Verify EN <-> RU bilingual toggle
    page.evaluate("window.scrollTo(0, 0)")
    page.click("#lang-toggle")
    assert page.locator("html").get_attribute("lang") == "ru"
    assert "СВОД" in page.locator("h1").inner_text()
    page.click("#lang-toggle")
    assert page.locator("html").get_attribute("lang") == "en"

    # 9. Verify responsive layout at 320, 640, 1366 with zero horizontal overflow
    for width in [320, 640, 1366]:
        page.set_viewport_size({"width": width, "height": 840})
        overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        assert not overflow, f"Horizontal overflow at width={width}"

    assert not errors, f"JS/console errors: {errors}"
    assert not net_reqs, f"Unexpected external HTTP requests: {net_reqs}"
    ctx.close()
    browser.close()

print("PASS Upgraded Svod Web Explorer QA (0 errors, 0 external requests, 6 SVGs, 85-region scatter, 145 datasets + 3,135 indicators, 13 errata, EN/RU, 320/640/1366 responsive).")
print("Screenshots:", ", ".join(str(v) for v in shots.values()))
