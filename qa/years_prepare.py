from yearbook_extra import folder,check,root
from library_build import read,write,sha,inventory,private,Path
from library_evidence import check_release
from decimal import Decimal
import json,shutil,re
from bs4 import BeautifulSoup
dest=folder/'library'
if __name__=='__main__':
 a=folder/'run_a'
 assert inventory(a)==inventory(folder/'run_b')
 dest.mkdir()
 shutil.copytree(a,dest/'data')
 assert inventory(a)==inventory(dest/'data')
 pin=sha(a/'catalog.csv')
 assert pin=='d694592dab251fd775690417cb12b556b20451776bcafabc9811953a3cafd751'
 start=(private/'extended/START.R').read_text(encoding='utf8').replace(sha(private/'extended/data/catalog.csv'),pin)
 (dest/'START.R').write_text(start,encoding='utf8')
 values={};rights=[]
 for x in read(a/'catalog.csv'):
  k=x['dataset_id'];d=a/k
  check_release(d,x['sha256'])
  [src]=read(d/'metadata/sources.csv')
  node=src['locator'].split('/')[-1]
  f=root/'inputs'/('node'+node+'.html')
  assert sha(f)==json.loads((d/'validation.json').read_bytes())['input_digests']['capture']
  tables=BeautifulSoup(f.read_bytes(),'html.parser').select('table')
  links=read(d/'metadata/lineage.csv')
  data=read(d/'data/observations.csv')
  for r,l in zip(data,links,strict=True):
   assert r['obs_id']==l['obs_id']
   book,t,n,j=map(int,re.findall('[0-9]+',l['source_locator']))
   assert book==int(node)
   key=book,t,n,j
   assert key not in values
   row=tables[t-1].find_all('tr')[n-1].find_all(['td','th'])
   def raw(c):return ' '.join(c.get_text(' ',strip=True).replace(chr(173),'').split())
   assert raw(row[0])==r['territory'] and raw(row[j-1])==r['raw_value']
   if r['value']:
    assert Decimal(r['raw_value'].split('[')[0].replace(' ','').replace(',','.'))==Decimal(r['value'])
   else:assert r['source_flag']
   values[key]=r
  for asset in ['source material','metadata','translated labels','data']:
   path=f if asset=='source material' else d/('data/observations.csv' if asset=='data' else 'checksums.sha256')
   rights.append(dict(dataset_id=k,pin=x['sha256'],edition=src['edition_id'],asset=asset,sha256=sha(path),locator=src['locator'],citation=src['citation'],redistribution='unresolved',public_archive='unresolved',reviewer='',decision_date=''))
 assert len(values)==3051 and sum(bool(v['value']) for v in values.values())==2904
 print('Two builds matched',len(inventory(a)),'files.',len(values),'source cells checked')
 write(dest/'rights_review.csv',rights)
 print('Pending reviews',len(rights))
