from library_build import *
import io,zipfile,collections,re
from decimal import Decimal
if not __debug__:raise RuntimeError('Enable assertions')
folder=private/'modern'
a=folder/'run_b'
assert inventory(a)==inventory(folder/'run_c')
assert sha(a/'catalog.csv')=='1c320e740f39656e977d5c4b77e8d02779f597c2e7fc20bdb968dafdf607ecae'
idx=read(a/'catalog.csv')
stats=read(a/'availability.csv')
assert len(stats)==277 and len({x['area'] for x in stats})==28
tot=collections.Counter()
for item in idx:
 k=item['dataset_id']
 sub=a/k
 [src]=read(sub/'metadata/sources.csv')
 f=folder/'inputs'/('WS_'+src['edition_id'][4:]+'.zip')
 assert sha(f)==json.loads((sub/'validation.json').read_bytes())['input_digests']['capture']
 obs=read(sub/'data/observations.csv')
 links={r['obs_id']:r['source_locator'] for r in read(sub/'metadata/lineage.csv')}
 meta={r['series']:r for r in read(sub/'metadata/series.csv')}
 grouped=collections.defaultdict(dict)
 for r in obs:
  assert r['period'] not in grouped[r['series']]
  grouped[r['series']][r['period']]=r
 assert set(meta)==set(grouped)
 checked=0
 with zipfile.ZipFile(f) as z:
  [member]=z.namelist()
  data=csv.DictReader(io.TextIOWrapper(z.open(member),encoding='utf-8-sig'))
  for n,row in enumerate(data,2):
   sid=row['Series']
   if sid not in grouped:continue
   entries=grouped.pop(sid)
   valid={t for t,v in row.items() if re.fullmatch(r'[12]\d{3}(-\d\d(-\d\d)?|-Q[1-4])',t) and t>='1990' and v not in ('','NaN')}
   assert valid=={t for t,r in entries.items() if r['value']}
   for t,r in entries.items():
    assert row.get('REF_AREA',row.get('BORROWERS_CTY'))==r['area'] and t[:4]==r['year'] and sid.startswith(r['frequency']+':')
    assert links.pop(r['obs_id'])==member+' / CSV record '+str(n)+' / '+sid+' / '+t
    if row[t] in ('','NaN'):
     assert r['status']=='missing' and r['source_flag']==(row[t] or 'blank') and not r['value']
     tot['missing']+=1
    else:
     assert Decimal(row[t])==Decimal(r['value']) and r['status']=='reported'
     tot['reported']+=1
     if r['area']=='RU' and t>='2022':tot['recent_ru']+=1
    checked+=1
 assert not grouped and not links and checked==int(item['rows'])
 print(k,checked,'checked')
assert tot==dict(reported=84184,missing=7820,recent_ru=3389)
print(tot)
