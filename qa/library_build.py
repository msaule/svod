from pathlib import Path
import hashlib,csv,json,shutil,sys
if not __debug__:raise RuntimeError("Enable checks")
private=Path('../svod-private')
panel=private/'panel'
dest=private/'library'
pairs=[(private/'expansion','first','second','catalog'),*((panel,k+'_a',k+'_b',n) for k,n in [('run','regions'),('history','historical'),('comp','comparison'),('soc','social'),('europe','europe')])]
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(f):
 with f.open(encoding='utf-8-sig',newline='') as stream:return list(csv.DictReader(stream))
def write(f,rows):
 with f.open('w',encoding='utf8',newline='') as stream:
  w=csv.DictWriter(stream,fieldnames=list(rows[0]))
  w.writeheader()
  w.writerows(rows)
def inventory(folder):
 return {p.relative_to(folder):sha(p) for p in folder.rglob('*') if p.is_file()}
def build():
 results=[]
 dirs={}
 for base,first,second,filename in pairs:
  d=base/first
  a,b=inventory(d),inventory(base/second)
  assert a and a==b,(filename,len(a),len(b),[str(k) for k in set(a)|set(b) if a.get(k)!=b.get(k)][:5])
  for x in read(d/(filename+'.csv')):
   key=x['dataset_id']
   f=d/key
   assert key not in dirs and f.parent==d
   dirs[key]=f
   m=json.loads((f/'manifest.json').read_bytes())
   assert key==m['dataset_id'] and sha(f/'checksums.sha256')==x['sha256']
   assert int(x['reported'])+int(x['missing'])==int(x['rows'])
   expected={Path(k):digest for digest,k in (line.split('  ',1) for line in (f/'checksums.sha256').read_text().splitlines())}
   assert inventory(f)=={**expected,Path('checksums.sha256'):x['sha256']},key
   results.append(dict(**{k:x[k] for k in 'dataset_id domain collection title period rows reported missing sha256'.split()},version=m['version'],scope=m['scope'],method=m['methodology'],source=' | '.join(m['edition_ids'])))
  print(filename,len(a),'files matched',flush=True)
 assert len(results)==82
 print({k:sum(int(x[k]) for x in results) for k in ['rows','reported','missing']})
 if 'copy' in sys.argv:
  dest.mkdir()
  for key,f in dirs.items():shutil.copytree(f,dest/'data'/key)
  for d in [private/'expansion/first',panel/'run_a',panel/'history_a',panel/'europe_a',panel]:
   for f in d.glob('*.csv'):
    if f.stem not in ['catalog','regions','historical','europe']:shutil.copyfile(f,dest/f.name)
  write(dest/'data/catalog.csv',results)
  pin=sha(dest/'data/catalog.csv')
  print(pin)
  start=(private/'expansion/START.R').read_text(encoding='utf-8-sig').split('# Check the harvest')[0].replace('"first"','"data"').replace(sha(private/'expansion/first/catalog.csv'),pin)
  (dest/'START.R').write_text(start,encoding='utf8')
if __name__=='__main__':build()
