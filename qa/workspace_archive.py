from workspace_site import private,folders,read,Path,BeautifulSoup
from library_build import inventory,sha
import zipfile,tempfile,subprocess
from playwright.sync_api import sync_playwright
if not __debug__:raise RuntimeError("Enable checks")
files={Path(f):sha(private/f) for f in ['index.html','TABLES.csv','WORKSPACE.R','HOWTO.md']}
for path in folders.values():
 for f,h in inventory(private/path).items():
  assert f.suffix in ('.html','.R','.md','.csv','.txt','.json','.sha256','.bib')
  files[Path(path)/f]=h
assert len(files)==1926+1048+166+97+6+3+4
assert sum(p.name=='manifest.json' for p in files)==143
for f in files:
 if f.suffix=='.html':
  html=(private/f).read_text(encoding='utf8').split('<script>')[0]
  for a in BeautifulSoup(html,'html.parser').select('a[href]'):
   link=(private/f.parent/a['href']).resolve().relative_to(private.resolve())
   assert link in files,(f,link)
print(len(files),'files including all linked targets',flush=True)
z=private/'svod-workspace-143-private.zip'
with zipfile.ZipFile(z,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as bundle:
 for f in sorted(files):bundle.write(private/f,Path('Svod')/f)
with tempfile.TemporaryDirectory(dir=private) as tmp,zipfile.ZipFile(z) as bundle:
 bundle.extractall(tmp)
 d=Path(tmp)/'Svod'
 assert inventory(d)==files
 print('restored identical',len(files),sha(z),flush=True)
 with sync_playwright() as app:
  browser=app.chromium.launch(channel='msedge')
  page=browser.new_page(offline=True)
  errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto((d/'index.html').resolve().as_uri())
  for w in [320,1280]:
   page.set_viewport_size({'width':w,'height':740})
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  assert page.locator('#count').inner_text()=='143 tables'
  for k,n in zip(folders,[90,40,8,5]):
   page.select_option('#lib',k)
   assert page.locator('article:visible').count()==n
  page.fill('#q','pensioners')
  assert page.locator('article:visible').count()==1
  page.click('article:visible strong a')
  assert page.locator('tbody tr').count()==40
  for f in sorted((d/'yearbooks/library/tables').glob('*.html')):
   page.goto(f.resolve().as_uri())
   assert page.locator('tbody tr').count()>0
   page.fill('#q','zzAbsent')
   assert not page.locator('tbody tr').count()
  assert not errors
  browser.close()
 subprocess.run(['Rscript','--vanilla','-e','source("WORKSPACE.R");w<-svod_workspace;stopifnot(nrow(w$search())==143L,nrow(w$get("su_pensions_1991"))==80L,nrow(w$get("bis_policy",2023,list(area="RU")))==12L)'],cwd=d,check=True)
print('Restored offline search and R examples passed')
