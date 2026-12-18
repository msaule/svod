from library_build import dest,read,write,private
from collections import Counter
from pathlib import Path
import csv
catalog=read(dest/'data/catalog.csv')
pins={x['dataset_id']:x['sha256'] for x in catalog}
rights=read(private/'expansion/first/rights_review.csv')
for x in rights:assert x['sha256']==pins[x['dataset_id']]
existing={x['dataset_id'] for x in rights}
for y in read(dest/'citations.csv'):
 k=y['dataset_id']
 if k in existing:continue
 for a in ['data','translated labels','metadata','source material']:
  rights.append(dict(dataset_id=k,sha256=pins[k],edition_id=y['edition_id'],asset=a,redistribution='pending',public_archive='pending',decision_date='',reviewer=''))
assert len(set((x['dataset_id'],x['edition_id'],x['asset']) for x in rights))==len(rights)==664
write(dest/'rights_review.csv',rights)
issues=[]
for x in catalog:
 k=x['dataset_id']
 with (dest/'data'/k/'data/observations.csv').open(encoding='utf-8-sig',newline='') as f:
  counts=Counter()
  for r in csv.DictReader(f):
   if r.get('value','ok')=='':counts[r.get('source_flag') or 'empty value, no flag']+=1
  assert sum(counts.values())==int(x['missing']),k
  for flag,n in counts.items():issues.append(dict(dataset_id=k,source_flag=flag,rows=n))
write(dest/'missing.csv',issues)
print(len(rights),'asset review rows',sum(x['rows'] for x in issues),'missing')
print(Counter({f:sum(x['rows'] for x in issues if x['source_flag']==f) for f in set(x['source_flag'] for x in issues)}).most_common(10))
