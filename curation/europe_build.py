from panel_fetch import root
from panel_regions import finish
from expand_pack import source,release,csvfile,sha
import sys,json,re
from pathlib import Path
from bs4 import BeautifulSoup
if not __debug__:raise RuntimeError('Assertions required')
p=root/'extra'
def checked(k):
 rec=json.loads((p/(k+'.receipt')).read_bytes())
 assert sha(p/k)==rec['sha256']
 return rec
def read(k):
 checked(k)
 return json.loads((p/k).read_bytes())
def build(out):
 checked('m49.html')
 doc=BeautifulSoup((p/'m49.html').read_bytes(),'html.parser')
 def codes(lang):
  return [[a.get_text(strip=True) for a in tr.select('td')] for tr in doc.select('#downloadTable'+lang+' tr')[1:]]
 en,ru=codes('EN'),codes('RU')
 russian={x[9]:x for x in ru}
 assert len(en)==len(russian)==248
 rows=[]
 for x in en:
  y=russian[x[9]]
  assert x[9:12]==y[9:12] and re.fullmatch('[0-9]{3}',x[9])
  rows.append(dict(m49=x[9],iso2=x[10],iso3=x[11],name_en=x[8],name_ru=y[8]))
 csvfile(out/'m49_reference.csv',rows)
 j=read('euro.json')
 assert j['id']==['freq','unit','age','sex','geo','time'] and j['size'][:4]==[1]*4
 for k,v in zip(j['id'],['A','NR','TOTAL','T']):assert j['dimension'][k]['category']['index']=={v:0}
 geo=j['dimension']['geo']['category']
 times=j['dimension']['time']['category']['index']
 flags=j['extension']['status']['label']
 rec=checked('euro.json')
 src=source('S36_EUROSTAT','Population on 1 January by age and sex','Eurostat',None,rec,'Eurostat, demo_pjan. Updated '+j['updated']+'. '+rec['url'])
 obs=[]
 for code in 'RU UA MD GE AM AZ BY BG CZ EE LV LT HU PL RO SK HR SI BA ME MK AL RS'.split():
  for year,t in times.items():
   pos=str(geo['index'][code]*len(times)+t)
   v=j['value'].get(pos)
   f=j['status'].get(pos)
   assert v is None or isinstance(v,int) and v>0
   row=dict(obs_id=code+'_'+year,group_id=code,country=geo['label'][code],year=int(year),measure='Population on 1 January',unit='persons',value=v,source_flag=f,note=flags[f] if f else None)
   obs.append((row,'S36_EUROSTAT','demo_pjan A.NR.TOTAL.T.'+code+'.'+year+' offset '+pos,code,year))
 assert len(obs)==828
 item=release(out,'eurostat_january','demography','comparison',j['label']+', totals','23 selected countries','1990–2025','Annual January stock, both sexes and all ages. Group IDs are Eurostat codes. Preserve breaks, provisional and estimated flags. Absences apply to this query snapshot only.',[src],dict(script=sha(Path(__file__)),capture=rec['sha256']),obs,'country and year')
 yield finish(out/item['dataset_id'],item,[])
 meta=read('bdl.json')
 sub=read('bdlsub.json')
 data=read('bdlfull.json')
 assert meta['subjectId']==sub['id']=='P2137' and meta['n1']==meta['n2']=='total' and meta['id']==72305 and meta['measureUnitName']=='person'
 assert len(data['results'])==data['totalRecords']==16
 rec=checked('bdlfull.json')
 src=source('S37_BDL',sub['name'],'Statistics Poland',None,rec,'Statistics Poland, Local Data Bank, P2137 variable 72305, level 2. '+rec['url'])
 src.update(variable_url=checked('bdl.json')['url'],subject_url=checked('bdlsub.json')['url'])
 obs=[]
 for r in data['results']:
  assert sorted(int(v['year']) for v in r['values'])==meta['years']
  for v in r['values']:
   year=v['year']
   row=dict(obs_id='p'+r['id']+'_'+year,group_id=r['id'],category=r['name'],year=int(year),measure='Population, total',unit='persons',value=v['val'],source_flag=str(v['attrId']))
   obs.append((row,'S37_BDL','72305 / '+r['id']+' / '+year,r['id'],year))
 assert len(obs)==496
 item=release(out,'poland_population','demography','comparison','Population of Polish voivodeships','16 level 2 units','1995–2025',sub['description']+' Variable 72305. Total age and sex. Group ID is a BDL identifier. Retain attrId as source flag. Do not infer constant historical boundaries or align January stocks automatically.',[src],dict(script=sha(Path(__file__)),capture=rec['sha256'],variable=sha(p/'bdl.json'),subject=sha(p/'bdlsub.json')),obs,'BDL level 2 unit and year')
 yield finish(out/item['dataset_id'],item,[])
if __name__=='__main__':
 assert re.fullmatch('europe_[a-z]+',sys.argv[1])
 out=root/sys.argv[1]
 out.mkdir()
 csvfile(out/'europe.csv',list(build(out)))
