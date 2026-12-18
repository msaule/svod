from library_evidence import base,private,sha,read,check_release,Path
from library_build import inventory
import zipfile,tempfile
d=base/'revisions'
pins=read(d/'catalog.csv')
assert sha(d/'catalog.csv')=='4cc674c44cc5a293fb846ba8c347d62412eca4e5509fd09f8744729421fa97b6'
rights=read(d/'review.csv')
for item in pins:
 check_release(d/item['dataset_id'],item['sha256'])
 assets=[r for r in rights if r['release_pin']==item['sha256']]
 assert len(assets)==4
 for r in assets:
  assert sha(Path('..')/r['file'])==r['sha256'] and r['public_archive']==r['cran']=='unresolved'
files=[base/f for f in ['README.md','CURRENT.R','census-denominators.csv','trade-recheck.csv','census-recheck.csv']]
files.extend(d/f for f in inventory(d))
archive=private/'svod-revisions-private.zip'
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
 for f in sorted(files):z.write(f,f.relative_to(private))
with tempfile.TemporaryDirectory(dir=private) as tmp,zipfile.ZipFile(archive) as z:
 z.extractall(tmp)
 assert inventory(Path(tmp))=={f.relative_to(private):sha(f) for f in files}
print('Restored',len(files),'files, SHA-256',sha(archive))
