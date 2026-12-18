from municipal import *
from library_build import read,write,inventory,private
from library_evidence import check_release,local
from playwright.sync_api import sync_playwright
from decimal import Decimal
import tempfile
lib=root/'library'
data=lib/'data'
assert inventory(root/'run_a')==inventory(root/'run_b')==inventory(data)
assert sha(data/'catalog.csv')=='fe617a6a96ffdbff6862f967f80fa43d327da3e442d6e0a00c5711ad67aca1d3'
with zipfile.ZipFile(raw/archive) as z:
 member=next(k for k in z.namelist() if k.endswith('.csv'))
 original=list(csv.DictReader(io.TextIOWrapper(z.open(member),encoding='utf-8-sig'),delimiter=';'))
total=0;missing=0;rights=[]
with sync_playwright() as app:
 b=app.chromium.launch(channel='msedge')
 p=b.new_page(offline=True)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto((lib/'index.html').resolve().as_uri())
 assert p.locator('#count').inner_text()=='8 tables'
 for item in read(data/'catalog.csv'):
  k=item['dataset_id'];d=data/k
  check_release(d,item['sha256'])
  for asset in ['data','source material','metadata','translated labels']:
   f={'data':d/'data/observations.csv','source material':raw/archive}.get(asset,d/'checksums.sha256')
   rights.append(dict(asset_id=k+'/'+asset,asset=asset,pin=item['sha256'],edition='TOCHNO_MUN20261126',file=local(f),sha256=sha(f),credit=read(d/'metadata/sources.csv')[0]['citation'],terms=urls[landing],terms_digest=receipt(landing)['sha256'],rights='Provider states CC BY 4.0. Review pending.',public_archive='unresolved',cran='unresolved',reviewer='',decision_date=''))
  field=k[4:]
  obs=read(d/'data/observations.csv')
  links=read(d/'metadata/lineage.csv')
  for x,l in zip(obs,links,strict=True):
   path,rec,measure=l['source_locator'].split(' / ')
   assert path==member and measure==field and l['obs_id']==x['obs_id']
   r=original[int(rec.split()[-1])-2]
   for a,c in zip(['oktmo','region','level','territory','year','not_zato'],['oktmo','region','mun_type','municipality','year','not_zato']):
    assert x[a]==r[c]
   if r[field]:
    assert Decimal(x['value'])==Decimal(r[field])
   else:
    assert not x['value'] and x['source_flag']=='blank'
    missing+=1
   total+=1
  p.goto((lib/'tables'/(k+'.html')).resolve().as_uri())
  assert p.locator('#count').inner_text().endswith(' of 33896')
  p.select_option('#filter_year',label='2024')
  assert p.locator('#count').inner_text().endswith(' of 2140')
  assert p.evaluate("rows.filter(r=>words[r[columns.indexOf('value')]]!=='').length")==(2140 if k=='mun_population' else 0)
  assert not errors
 b.close()
assert (total,missing)==(271168,24729)
print(total,missing,'checked against source, 9 pages passed')
write(root/'rights.csv',rights)
for f in lib.rglob('*.html'):
 for url in re.findall('href="([^"]+)"',f.read_text(encoding='utf8').split('<script>')[0]):
  target=(f.parent/url).resolve()
  assert target.is_relative_to(lib.resolve()) and target.is_file()
files=inventory(lib)
out=private/'svod-municipal-private.zip'
with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED) as z:
 for f in sorted(files):z.write(lib/f,Path('municipal')/f)
with tempfile.TemporaryDirectory(dir=private) as tmp,zipfile.ZipFile(out) as z:
 z.extractall(tmp)
 assert inventory(Path(tmp)/'municipal')==files
print(len(files),'restored',sha(out))
