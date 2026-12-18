from library_build import private,read,write,sha,inventory
from current_library import dest as old
from library_evidence import check_release
import shutil,json,collections
dest=private/'extended'
source=private/'modern/run_b'
def build():
 assert inventory(source)==inventory(private/'modern/run_c')
 oldpin=sha(old/'data/catalog.csv')
 assert oldpin=='58e05704a8d6fe056168610d919099cf45ba3859b94cfec93b9dc59548c1c12c'
 assert sha(source/'catalog.csv')=='1c320e740f39656e977d5c4b77e8d02779f597c2e7fc20bdb968dafdf607ecae'
 dest.mkdir()
 for f in old.iterdir():
  if f.is_file() and f.name!='index.html':shutil.copyfile(f,dest/f.name)
 idx=read(old/'data/catalog.csv')
 for x in idx:
  k=x['dataset_id']
  shutil.copytree(old/'data'/k,dest/'data'/k)
  check_release(dest/'data'/k,x['sha256'])
 credits=read(old/'citations.csv')
 rights=read(old/'rights_review.csv')
 missing=read(old/'missing.csv')
 for x in read(source/'catalog.csv'):
  k=x['dataset_id']
  d=dest/'data'/k
  shutil.copytree(source/k,d)
  check_release(d,x['sha256'])
  m=json.loads((d/'manifest.json').read_bytes())
  x.pop('bytes')
  x.update(version=m['version'],scope=m['scope'],method=m['methodology'],source=' | '.join(m['edition_ids']))
  idx.append(x)
  [s]=read(d/'metadata/sources.csv')
  credits.append({c:k if c=='dataset_id' else s[c] for c in credits[0]})
  for asset in ['data','translated labels','metadata','source material']:
   rights.append(dict(dataset_id=k,sha256=x['sha256'],edition_id=s['edition_id'],asset=asset,redistribution='pending',public_archive='pending',decision_date='',reviewer=''))
  counts=collections.Counter(r['source_flag'] for r in read(d/'data/observations.csv') if not r['value'])
  for flag,n in counts.items():missing.append(dict(dataset_id=k,source_flag=flag,rows=n))
 assert len(set(r['dataset_id'] for r in idx))==90
 assert [sum(int(r[k]) for r in idx) for k in ('rows','reported','missing')]==[1347437,1099044,248393]
 assert sum(int(r['rows']) for r in missing)==248393
 for file,rows in [('data/catalog',idx),('missing',missing),('citations',credits),('rights_review',rights)]:write(dest/(file+'.csv'),rows)
 shutil.copyfile(source/'availability.csv',dest/'bis-coverage.csv')
 newpin=sha(dest/'data/catalog.csv')
 for name in ['START.R','REVIEW.md']:
  p=dest/name
  s=p.read_text(encoding='utf8').replace(oldpin,newpin)
  for a,b in [('1,255,433','1,347,437'),('1,014,860','1,099,044'),('240,573','248,393'),('166 dataset','174 dataset'),('664 decisions','696 decisions'),('82 |','90 |'),('Russia | 24 |','Russia | 26 | Daily exchange and policy rates, '),('Comparison | 25 |','Comparison | 31 | Six BIS tables, '),('14 December 2026','15 December 2026')]:s=s.replace(a,b)
  if name=='REVIEW.md':s+='\n\n'+open('qa/bis_notes.md',encoding='utf-8-sig').read()
  p.write_text(s,encoding='utf8')
 print('catalog',newpin,len(idx),len(credits),len(rights))
if __name__=='__main__':build()
