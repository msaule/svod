"""Offline independent audit for a private two-build comparison."""
import json,hashlib,csv,sys
from decimal import Decimal
from pathlib import Path
from collections import Counter
import jsonschema
if not __debug__:raise RuntimeError("Assertions required")
root=Path('../svod-private/expansion')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes(),parse_float=Decimal)
def rows(f):
 with f.open(encoding='utf-8-sig',newline='') as stream:return list(csv.DictReader(stream))
def inventory(folder):return {f.relative_to(folder).as_posix():sha(f) for f in folder.rglob('*') if f.is_file()}
a,b=(root/t for t in sys.argv[1:])
assert a.resolve()!=b.resolve()
items=inventory(a)
assert items and items==inventory(b)
print('Identical files',len(items))
index=rows(a/'catalog.csv')
counts=Counter()
channels=Counter()
for item in index:
 key=item['dataset_id']
 d=a/key
 manifest=read(d/'manifest.json')
 jsonschema.validate(manifest,read(Path('schemas/manifest.json')))
 assert manifest['release_status']=='candidate' and manifest['license_id']=='local-only'
 assert manifest['dataset_id']==key and manifest['version']==item['version']
 assert sha(d/'checksums.sha256')==item['sha256']
 expected={line[66:]:line[:64] for line in (d/'checksums.sha256').read_text().splitlines()}
 assert expected=={k:v for k,v in inventory(d).items() if k!='checksums.sha256'}
 obs=rows(d/'data/observations.csv')
 lin=rows(d/'metadata/lineage.csv')
 cov=rows(d/'metadata/coverage.csv')
 assert len(obs)==len(lin)==len(cov)==int(item['rows'])
 assert int(item['missing'])==sum(r['status']!='complete' for r in cov)
 assert len(obs)-int(item['missing'])==int(item['reported'])
 channels[item['collection']]+=int(item['reported'])
 counts[item['domain']]+=int(item['reported'])
 if key=='ussr_population':
  for date in set(r['reference_date'] for r in obs):
   q=[int(r['population_thousands']) for r in obs if r['reference_date']==date]
   assert sum(q[1:])==q[0] and len(q)==16
  continue
 assert [r['obs_id'] for r in obs]==[r['obs_id'] for r in lin]
 assert sum(r['value']=='' for r in obs)==int(item['missing'])
 if key.startswith('wdi_'):
  data=read(root/'captures'/(item['domain']+'.json'))[1]
  raw={(v['countryiso3code'],v['indicator']['id'],v['date']):v for v in data}
  assert len(raw)==len(obs)
  for r in obs:
   val=raw.pop((r['iso3'],r['indicator'],r['year']))
   assert val['value']==(Decimal(r['value']) if r['value'] else None)
   assert r['measure']==val['indicator']['value']
  assert not raw
 if key=='rus_trade_partners':
  expected={}
  for y in range(1996,2026):
   data=read(root/'captures'/f'partners{y}.json')
   assert len(data['data'])==data['count']<500
   for r in data['data']:
    expected[str(y),str(r['partnerCode']),{'M':'imports','X':'exports'}[r['flowCode']]]=r['primaryValue']
  assert {(r['year'],r['group_id'],r['measure']):Decimal(r['value']) for r in obs}==expected
 if key=='ussr_vital_rates':
  for y in range(1980,1990):
   q={r['measure']:Decimal(r['value']) for r in obs if r['period']==str(y)}
   assert q['Birth rate']-q['Death rate']==q['Natural increase']
 if key=='ussr_trade_partners':
  for y in ['1988','1989']:
   for c in set(r['category'] for r in obs):
    q={r['measure']:Decimal(r['value']) for r in obs if r['category']==c and r['year']==y}
    assert q['turnover']==q['imports']+q['exports']
assert len(counts)==13 and len(index)==38
assert all(r['redistribution']==r['public_archive']=='pending' for r in rows(a/'rights_review.csv'))
print('Reported by collection',channels,'and domain',counts)
print('PASS structural, numeric, missingness, economic and demographic checks. Review only.')

