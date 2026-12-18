"""Private-only extension. Never stage this output in the website or package."""
import shutil
from expand_soviet import *
from expand_modern import modern, partner_trade

def build(out):
 out.mkdir()
 index=[]
 for producer in [population,history,foreign,modern,partner_trade]:
  index.extend(producer(out))
 old=private/'verified_a/ussr_population'
 pin=sha(old/'checksums.sha256')
 assert pin=='339a607b442e3324e83f1955bdfb243cca0046bdc19a203ac44157b0c8680772'
 shutil.copytree(old,out/old.name)
 index.append(dict(dataset_id=old.name,domain='demography',collection='soviet',title='Union republic populations',period='1979, 1989, 1990',rows=48,reported=48,missing=0,sha256=pin))
 ids={r['dataset_id'] for r in index}
 assert len(ids)==len(index)
 indicators=[];rights=[];counts=[]
 for item in index:
  folder=out/item['dataset_id']
  m=read(folder/'manifest.json')
  assert m['license_id']=='local-only' and m['release_status']=='candidate'
  item['version']=m['version']
  item['scope']=m['scope']
  item['method']=m['methodology']
  for ed in m['edition_ids']:
   for asset in ('data','translated labels','metadata','source material'):
    rights.append(dict(dataset_id=folder.name,sha256=item['sha256'],edition_id=ed,asset=asset,redistribution='pending',public_archive='pending',decision_date='',reviewer=''))
  if folder.name.startswith('wdi_'):
   with (folder/'data/observations.csv').open(encoding='utf8') as f:
    by=defaultdict(list)
    for row in csv.DictReader(f):by[row['indicator'],row['iso3']].append(row)
    for (i,c),rows in sorted(by.items()):
     years=[int(r['year']) for r in rows if r['value']]
     counts.append(dict(dataset_id=folder.name,iso3=c,indicator=i,measure=rows[0]['measure'],unit=rows[0]['unit'],reported=len(years),missing=len(rows)-len(years),first=min(years,default=None),last=max(years,default=None)))
   for i in sorted(set(k[0] for k in by)):
    rr=[r for r in counts if r['indicator']==i]
    indicators.append(dict(dataset_id=folder.name,indicator=i,measure=rr[0]['measure'],unit=rr[0]['unit'],reported=sum(r['reported'] for r in rr),russia=next(r['reported'] for r in rr if r['iso3']=='RUS')))
 assert len(counts)==69*21 and len(indicators)==69
 index.sort(key=lambda x:(x['domain'],x['collection'],x['dataset_id']))
 sov={r['domain'] for r in index if r['collection']=='soviet'}
 assert len(sov)==13 and sov=={r['domain'] for r in index if r['collection']!='soviet'}
 for name,rows in [('catalog',index),('indicators',indicators),('availability',counts),('rights_review',rights)]:
  csvfile(out/(name+'.csv'),rows)
 print('TOTAL',len(index),sum(r['rows'] for r in index),sum(r['reported'] for r in index),sum(r['missing'] for r in index),'Russia WDI',sum(r['russia'] for r in indicators))
if __name__=='__main__':
 tag=sys.argv[1]
 assert re.fullmatch('[a-z][a-z0-9_]+',tag)
 build(root/tag)

