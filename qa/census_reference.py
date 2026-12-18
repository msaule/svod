from library_evidence import base,dest,read,sha,json,write,receipt
from bs4 import BeautifulSoup
import re
ref=base/'reference'
def clean(s):return ' '.join(s.split()).casefold()
def read10():
 p=ref/'census10-rendered.json'
 lines=json.loads(p.read_text(encoding='utf-8-sig'))['lines']
 result={}
 for n,line in enumerate(lines[1:],6):
  assert line.startswith('L%d: '%n)
  s=line.split(': ',1)[1].strip()
  if 7<=n<=202:s=re.sub(r' \xa0+\d+(?:,\d+)?$','',s)
  m=re.fullmatch(r'(.+?) (\d+) (\d+|\xa0) (\d+|\xa0)',s)
  assert m,(n,s)
  label=lines[0].split(': ',1)[1].rstrip(',') if n==6 else m[1]
  for key,val in zip(['total','urban','rural'],m.groups()[1:]):
   result[(n,key)]=(label,val.strip())
 assert len(result)==594
 return result,p
def read21():
 p=ref/'census21.html'
 r=p.with_suffix('.html.receipt')
 receipt(r,json.loads(r.read_bytes()),sha(p),p.stat().st_size)
 rows=BeautifulSoup(p.read_bytes(),'html.parser').select('table')[0].select('tr')
 assert len(rows)==46 and '2021' in rows[0].get_text()
 result={}
 for n,tr in enumerate(rows[3:],1):
  cells=[c.get_text(strip=True) for c in tr.select('td')]
  result[n,'total']=(cells[1],''.join(cells[2].split()))
 return result,p
results=[]
for year,reader in [(2010,read10),(2021,read21)]:
 data,p=reader()
 vals=read(dest/f'data/rus_ethnicity_{year}/data/observations.csv')
 assert len(vals)==len(data)
 for v in vals:
  label,num=data.pop((int(v['row_id']),v.get('reference','total')))
  if clean(label)!=clean(v['category']) or num!=v['value']:print(v['obs_id'],label,v['category'],num,v['value'])
  results.append(dict(obs_id=v['obs_id'],label_match=clean(label)==clean(v['category']),value_match=num==v['value'],blank=num==''))
 assert not data
 print(year,sha(p),len(vals))
write(base/'census-recheck.csv',results)
print(len(results),'checks',sum(r['label_match'] for r in results),'labels',sum(r['value_match'] for r in results),'values',sum(r['blank'] for r in results),'blanks')
assert all(r['value_match'] for r in results)

