from current_library import dest,read
from playwright.sync_api import sync_playwright
root=dest.resolve()
rows=read(root/'data/catalog.csv')
with sync_playwright() as app:
 b=app.chromium.launch(channel='msedge')
 page=b.new_page(offline=True)
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('request',lambda r:None if r.url.startswith('file:') else errors.append(r.url))
 page.goto((root/'index.html').as_uri())
 assert page.locator('#count').inner_text()=='82 tables'
 page.select_option('#era','soviet')
 assert page.locator('article:visible').count()==33
 page.select_option('#era','russia')
 page.fill('#q','Распределение числа выбывших')
 assert page.locator('article:visible a[href="tables/rus_regions_01.html"]').count()==1
 page.click('#reset')
 page.wait_for_function("document.querySelector('#count').textContent==='82 tables'")
 for x in rows:
  k=x['dataset_id']
  page.goto((root/'tables'/(k+'.html')).as_uri())
  for width in [1280,640,320]:
   page.set_viewport_size({'width':width,'height':820})
   assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),(k,width)
  assert page.locator('th[scope=col]').count()==page.locator('th').count()>0
  assert page.locator('caption').inner_text()==x['title']
  assert page.evaluate("data.filter(r=>words[r[columns.indexOf(columns.includes('value')?'value':'population_thousands')]]==='').length")==int(x['missing'])
  if k=='ussr_trade_partners':
   page.select_option('#filter_year',label='1989')
   page.select_option('#filter_category',label='Саудовская Аравия')
   page.select_option('#filter_measure',label='imports')
   assert page.locator('tbody tr').count()==1
   assert 'printed zero' in page.locator('tbody tr').inner_text()
   page.locator('button[type=reset]').focus()
   page.keyboard.press('Enter')
   page.wait_for_function("document.querySelectorAll('tbody tr').length===40")
  assert page.locator('#count').inner_text().endswith(' of '+x['rows'])
  assert page.locator('tbody tr').count()==min(40,int(x['rows']))
  if int(x['rows'])>40:
   page.click('#next')
   assert page.locator('#count').inner_text().startswith('41–')
   page.click('#prev')
  page.fill('#q','zzNoSuchString81111')
  assert page.locator('tbody tr').count()==0
  if k=='rus_regions_01':
   page.fill('#q','Распределение числа выбывших 2000 Сибирский')
   assert page.locator('tbody tr').count()>0
  assert not errors,errors
  print(k,'passed',flush=True)
 b.close()
print('83 pages offline')
