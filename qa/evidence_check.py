"""Read-only consistency guard for the unresolved technical inventory. No publish path."""
from library_evidence import *
import tempfile,sys
def same(rows,reference):
 assert len(rows)==len(reference)
 for a,b in zip(rows,reference,strict=True):
  assert a==b,(a.get('asset_id'),a.get('dataset_id'))
def rejects(label,fn,*args):
 try:fn(*args)
 except AssertionError:print('Rejected',label);return
 raise AssertionError('Accepted '+label)
def test():
 generated=generate()
 for name,expected in generated.items():same(read(base/(name+'.csv')),expected)
 assets=generated['review-inventory']
 rejects('removed asset',same,assets[:-1],assets)
 rejects('duplicate asset',same,[assets[1],*assets[1:]],assets)
 for col,v in [('public_archive','yes'),('cran','yes'),('reviewer','test'),('release_pin','0'*64),('terms_sha256','0'*64)]:
  rejects('unsupported '+col,same,[dict(assets[0],**{col:v}),*assets[1:]],assets)
 z=next(r for r in generated['input-files'] if r['receipt'])
 r=Path('..')/z['receipt']
 obj=json.loads(r.read_bytes())
 rejects('mismatched receipt digest',receipt,r,obj,'0'*64,obj['bytes'])
 rejects('mismatched receipt length',receipt,r,obj,obj['sha256'],obj['bytes']+1)
 with tempfile.TemporaryDirectory() as tmp:
  folder=Path(tmp)
  sample=folder/'sample.csv'
  sample.write_bytes(b'col\n1\n')
  checksum=folder/'checksums.sha256'
  checksum.write_text(sha(sample)+'  sample.csv\n',encoding='utf8')
  h=sha(checksum)
  check_release(folder,h)
  sample.write_bytes(b'col\n2\n')
  rejects('changed observation',check_release,folder,h)
  checksum.write_text(sha(sample)+'  sample.csv\n',encoding='utf8')
  rejects('recomputed checksum against old pin',check_release,folder,h)
  (folder/'extra').write_bytes(b'')
  rejects('untracked file',check_release,folder,sha(checksum))
 print('Inventory matched. No asset authorizations inferred.')
if __name__=='__main__':test()
