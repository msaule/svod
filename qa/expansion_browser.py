import csv,hashlib,zipfile,tempfile
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
if not __debug__:raise RuntimeError("Enable assertions")
root=Path('../svod-private/expansion').resolve()
index=list(csv.DictReader((root/'first/catalog.csv').open(encoding='utf8')))
pages=[root/'index.html',*sorted((root/'browse').glob('*.html'))]
assert len(pages)==39
for f in pages:
 doc=BeautifulSoup(f.read_bytes(),'html.parser')
 for tag in doc.select('a[href]'):
  target=(f.parent/tag['href']).resolve()
  assert target.is_relative_to(root) and target.is_file(),target
with sync_playwright() as app:
 browser=app.chromium.launch(channel="msedge")
 ctx=browser.new_context(offline=True,viewport={'width':1280,'height':840})
 p=ctx.new_page()
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('request',lambda r:errors.append(r.url) if r.url.startswith('http') else None)
 p.goto(pages[0].as_uri())
 p.locator('#q').fill('SP.POP.TOTL')
 assert p.locator('article:visible').count()==1
 p.locator('#clear').click()
 p.locator('#era').select_option('soviet')
 assert p.locator('article:visible').count()==22
 p.set_viewport_size({'width':360,'height':780})
 for f in pages:
  p.goto(f.as_uri())
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),f.name
  if f==pages[0]:continue
  total=int(next(x['rows'] for x in index if x['dataset_id']==f.stem))
  assert p.locator('tbody tr').count()==min(total,50)
  if total>50:
   p.locator('#next').click()
   assert p.locator('#count').inner_text().startswith('51')
  p.locator('#q').fill('xxxxxx42')
  assert p.locator('tbody tr').count()==0
  p.locator('#clear').click()
  assert p.locator('tbody tr').count()==min(total,50)
  if f.stem=='wdi_demography':
   p.locator('select[aria-label="iso3"]').select_option('RUS')
   p.locator('select[aria-label="measure"]').select_option('Population, total')
   assert p.locator('tbody tr').count()==36
 assert not errors,errors
 browser.close()
print('Offline Edge checks passed for 39 pages. Local links, mobile width, search, filters and pagination.')
files=pages+[root/'START.R',root/'REVIEW.md']+[p for p in (root/'first').rglob('*') if p.is_file()]
zpath=root/'svod-private-research.zip'
with zipfile.ZipFile(zpath,'w') as z:
 for p in sorted(files):
  assert p.resolve().is_relative_to(root) and not p.is_symlink()
  info=zipfile.ZipInfo('svod-research/'+p.relative_to(root).as_posix())
  z.writestr(info,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with tempfile.TemporaryDirectory() as td, zipfile.ZipFile(zpath) as z:
 assert z.testzip() is None
 z.extractall(td)
 for p in files:assert (Path(td)/'svod-research'/p.relative_to(root)).read_bytes()==p.read_bytes()
pin=hashlib.sha256(zpath.read_bytes()).hexdigest()
zpath.with_suffix('.sha256').write_text(pin+'  '+zpath.name+'\n',encoding='ascii')
print('Private ZIP restored and verified',len(files),'files',zpath.stat().st_size,'bytes',pin)
