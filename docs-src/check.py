"""Local browser smoke and accessibility checks for the static output."""
from pathlib import Path
from urllib.parse import urlsplit,unquote
from zipfile import ZipFile
import tempfile
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
if not __debug__: raise RuntimeError('Enable assertions')
site=Path("docs-src/site").resolve()
demo=Path("pkg/svod/inst/extdata/example")
with ZipFile(site/"example_population.zip") as z:
    assert z.testzip() is None and len(z.namelist())==21
    for n in z.namelist():
        assert n.startswith("example_population/") and '..' not in n
        assert z.read(n)==(demo/n.split('/',1)[1]).read_bytes()
assert (site/'example_population.csv').read_bytes()==(demo/'data/observations.csv').read_bytes()
pages=list(site.rglob("*.html"))
missing=[]
for p in pages:
    doc=BeautifulSoup(p.read_bytes(),"html.parser")
    for tag in doc.select("a[href],link[rel=stylesheet],script[src],img[src]"):
        u=urlsplit(tag.get('href',tag.get('src','')))
        if not u.scheme and u.path and not (p.parent/unquote(u.path)).exists():
            missing.append((str(p.relative_to(site)),u.path))
print('HTML pages',len(pages),'unresolved paths',missing[:10])
with sync_playwright() as app:
    b=app.chromium.launch(channel="msedge")
    for js in [False,True]:
        ctx=b.new_context(java_script_enabled=js,offline=True,viewport={"width":1280,"height":830})
        page=ctx.new_page()
        issues=[]
        page.on('pageerror',lambda e:issues.append(str(e)))
        page.on('request',lambda r: issues.append(r.url) if r.url.startswith('http') else None)
        for name in ['index','ru','example','example-ru']:
            page.goto((site/(name+'.html')).as_uri())
            assert page.locator('h1').count()==1
            page.keyboard.press('Tab')
            assert page.locator('a:focus').count()==1
            if name.startswith('example'):
                assert page.locator('tbody tr').count()==6 and page.locator('th[scope=col]').count()==4
            else:
                assert page.locator('article:visible').count()==4
            if js and name=='index':
                page.screenshot(path=str(Path(tempfile.gettempdir())/'svod-index.png'))
            for width in [640,320,1280]:
                page.set_viewport_size({'width':width,'height':820})
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"),(name,width)
        if js:
            page.goto((site/'index.html').as_uri())
            page.fill("input","ussr")
            page.select_option('select','metadata')
            page.click('[hreflang]')
            assert page.locator("html").get_attribute("lang")=="ru"
            assert page.locator('article:visible').count()==1 and page.locator("input").input_value()=="ussr"
            assert page.locator("select").input_value()=="metadata"
        assert not issues,issues
        print('Passed offline catalog checks. JavaScript enabled',js)
        ctx.close()
    b.close()
assert not missing
