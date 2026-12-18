"""WCAG A and AA automated checks, using a locally installed axe-core 4.10.3."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
site=Path('../svod-private').resolve()
axe=Path(os.environ['SVOD_AXE'])
if not __debug__: raise RuntimeError("Enable assertions")
with sync_playwright() as p:
    browser=p.chromium.launch(channel=os.getenv("SVOD_BROWSER","msedge"))
    page=browser.new_page(offline=True)
    failures=[]
    pending=set()
    for file in [site/'index.html', *sorted((site/'yearbooks/library').rglob('*.html'))]:
        label=str(file.relative_to(site))
        page.goto(file.as_uri())
        page.add_script_tag(path=str(axe))
        for width in (1280,320):
            page.set_viewport_size({'width':width,'height':820})
            results=page.evaluate("""async () => {
              const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});
              return {version:axe.version,violations:r.violations.map(v=>[v.id,v.nodes.slice(0,2).map(n=>n.target)]),
                      incomplete:r.incomplete.map(v=>v.id), passes:r.passes.length};
            }""")
            assert results['version']=='4.10.3'
            pending.update(results['incomplete'])
            if results['violations']:
                failures.append((label,width,results['violations']))
            print(label,width,results['passes'],'passing rules',results['violations'],flush=True)
    browser.close()
print('Manual check categories',sorted(pending))
if failures:raise SystemExit('Review '+str(len(failures))+' page-width results')


