"""Generate technical evidence separately from reviewer decisions. Run from svod-project."""
from library_inputs import *
from library_build import inventory
from openpyxl import load_workbook
import re
base=private/'evidence'
pin='fc0ea150815be1906b2ca255304cabe5778c713e297524c2135f85805c42f0bd'
def local(f):return f.resolve().relative_to(Path('..').resolve()).as_posix()
def receipt(path,r,h,size):
 assert r['sha256']==h and r['bytes']==size,path
 t=datetime.fromisoformat(r.get('time') or r['retrieved_utc'])
 assert t.utcoffset().total_seconds()==0
 return dict(receipt=local(path),receipt_sha256=sha(path),retrieved_utc=t.isoformat(),url=r['url'])
def terms(name):
 f=base/'terms'/name
 g=f.with_name(name+'.receipt')
 r=json.loads(g.read_bytes())
 return dict(terms_file=local(f),terms_digest=sha(f),**receipt(g,r,sha(f),f.stat().st_size))
def check_release(folder,h):
 assert sha(folder/'checksums.sha256')==h,folder
 lines=(folder/'checksums.sha256').read_text().splitlines()
 expected={Path(k):v for v,k in (ln.split('  ',1) for ln in lines)}
 assert len(expected)==len(lines)
 assert inventory(folder)=={**expected,Path('checksums.sha256'):h}
def generate():
 assert sha(dest/'data/catalog.csv')==pin
 ix,rc=inputs()
 catalog=read(dest/'data/catalog.csv')
 reviews=read(dest/'rights_review.csv')
 material=[]; ledger=[]; terms_rows=[]
 wpp=private/'panel/inputs/wpp.xlsx'
 b=load_workbook(wpp,read_only=True)
 assert 'CC BY 3.0 IGO' in b['Estimates']['E13'].value
 b.close()
 licenses={'WPP':terms('CC-BY-3.0-IGO.html'),'TOCHNO':terms('CC-BY-4.0.html')}
 for name,rec in licenses.items():terms_rows.append(dict(group=name,**rec))
 for x in catalog:
  k=x['dataset_id'];folder=dest/'data'/k
  check_release(folder,x['sha256'])
  m=json.loads((folder/'manifest.json').read_bytes())
  sources=read(folder/'metadata/sources.csv')
  assert sorted(s['edition_id'] for s in sources)==sorted(m['edition_ids'])
  d=json.loads((folder/'validation.json').read_bytes())['input_digests']
  link={}
  for name,h in d.items():
   assert ix[h],(k,name)
   f=sorted(ix[h])[0]
   baseinfo=dict(dataset_id=k,input=name,file=local(f),sha256=h)
   receipts=rc.get(h,[])
   if receipts:
    for path,r in receipts:
     item=dict(**baseinfo,**receipt(path,r,h,f.stat().st_size))
     material.append(item)
     link.setdefault(r['url'],[]).append(item)
   else:material.append(dict(**baseinfo,receipt='',receipt_sha256='',retrieved_utc='',url=''))
  for s in sources:
   ed=s['edition_id']
   linked=link.get(s['locator'],[])
   if len(linked)>1:linked=[r for r in linked if r['input']=='capture'] or linked
   if not linked:
    assert set(d)=={'extract'},k
    src=dict(file=local(ix[d['extract']][0]),sha256=d['extract'],retrieved_utc='',receipt='')
   else:
    assert len({r['sha256'] for r in linked})==1,(k,ed)
    src=linked[0]
   group='WPP' if k.startswith('wpp_') else 'TOCHNO' if k.startswith('rus_regions_') else ''
   if group=='WPP':assert src['sha256']==sha(wpp)
   evidence=licenses.get(group,{})
   for asset in ['data','translated labels','metadata','source material']:
    key=(k,ed,asset)
    [review]=[r for r in reviews if (r['dataset_id'],r['edition_id'],r['asset'])==key]
    assert review['sha256']==x['sha256'] and review['redistribution']==review['public_archive']=='pending'
    if asset=='source material':file=src['file'];digest=src['sha256']
    else:
     f=folder/('data/observations.csv' if asset=='data' else 'checksums.sha256')
     file=local(f);digest=sha(f)
    row=dict(asset_id='/'.join(key),dataset_id=k,edition_id=ed,asset=asset,release_pin=x['sha256'],
      file=file,sha256=digest,scope='Conservative whole release file set' if asset in ['translated labels','metadata'] else asset,
      provider=s['publisher'],author='unconfirmed',rights_holder='United Nations' if group=='WPP' else 'unconfirmed',
      upstream_url=s['locator'],upstream_digest=src['sha256'],retrieved_utc=src['retrieved_utc'],capture_receipt=src['receipt'],
      evidence_type='captured source' if linked else 'text extract only',terms_url=evidence.get('url',''),
      terms_version={'WPP':'CC BY 3.0 IGO','TOCHNO':'CC BY 4.0'}.get(group,'unresolved'),
      terms_sha256=evidence.get('terms_digest',''),notice={'WPP':'Estimates!E13','TOCHNO':'codebook.pdf p.3'}.get(group,''),
      provider_notes=s['rights_summary'],credit_draft=s['citation'],adaptation=m['methodology'],
      expiry='unconfirmed',privacy='Aggregate observations, disclosure review pending',reviewer='',decision_date='',
      rationale='Technical inventory only. Require asset and use review before distribution.')
    for col in 'redistribution modification commercial database_rights share_alike public_archive public_catalog cran'.split():row[col]='unresolved'
    ledger.append(row)
 assert len(set(r['asset_id'] for r in ledger))==len(ledger)==len(reviews)==664
 print('datasets',len(catalog),'assets',len(ledger),'inputs including receipt variants',len(material))
 print(Counter((r['terms_version'],r['evidence_type']) for r in ledger))
 return {'input-files':material,'terms':terms_rows,'review-inventory':ledger}
if __name__=='__main__':
 for key,rows in generate().items():write(base/(key+'.csv'),rows)
