from regions_bundle import dest,read,sha
from playwright.sync_api import sync_playwright
from pathlib import Path
import csv
d=dest.resolve()
releases=read(d/'data/catalog.csv')
checks={}
for f in Path('records').glob('regions-reader-*.txt'):
 for line in f.read_text(encoding='utf-8-sig').splitlines():
  k,p,n,m,s=line.split()
  assert s=='passed'
  checks[k]=(p,n,m)
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge')
 p=b.new_page(offline=True)
 errors=[]
 p.on('pageerror',lambda err:errors.append(str(err)))
 p.on('request',lambda req:None if req.url.startswith('file:') else errors.append(req.url))
 p.goto((d/'index.html').as_uri())
 assert p.locator('#count').inner_text()=='40 tables'
 p.fill('#q','Y477070038')
 assert p.locator('article:visible').count()>0
 p.click('#reset')
 p.wait_for_function("document.querySelector('#count').textContent=='40 tables'")
 for x in releases:
  k=x['dataset_id']
  assert checks.pop(k)==(x['sha256'],x['rows'],x['missing'])
  p.goto((d/'tables'/(k+'.html')).as_uri())
  for w in (320,1280):
   p.set_viewport_size({'width':w,'height':780})
   assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"),k
  assert p.locator('#count').inner_text().endswith(' of '+x['rows'])
  assert p.evaluate("data.filter(r=>!words[r[columns.indexOf('value')]]).length")==int(x['missing'])
  assert p.evaluate("data.every(r=>words[r[columns.indexOf('source_ru')]]&&words[r[columns.indexOf('measure_ru')]])")
  p.click('#next')
  assert p.locator('#count').inner_text().startswith('41–')
  p.fill('#q','zz_unmatched')
  assert p.locator('tbody tr').count()==0
  p.locator('button[type=reset]').focus()
  p.keyboard.press('Enter')
  p.wait_for_function("document.querySelectorAll('tbody tr').length>0")
  if k=='ru26_05':
   p.select_option('#filter_year',label='2025')
   assert p.locator('tbody tr').count()>0
  assert not errors,errors
  print(k,'passed',flush=True)
 assert not checks
 b.close()
print('41 pages offline and 40 R pins verified')
