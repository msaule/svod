from library_evidence import local,receipt,check_release
from modern_library import private,dest,read,write,sha,json
raw=private/'modern/inputs'
def evidence(f):
 p=f.with_name(f.name+'.receipt')
 return receipt(p,json.loads(p.read_bytes()),sha(f),f.stat().st_size)
legal=raw/'legal.html'
terms=evidence(legal)
rows=[]
for x in read(dest/'data/catalog.csv'):
 k=x['dataset_id']
 if not k.startswith('bis_'):continue
 d=dest/'data'/k
 check_release(d,x['sha256'])
 [s]=read(d/'metadata/sources.csv')
 capture=raw/('WS_'+s['edition_id'][4:]+'.zip')
 rec=evidence(capture)
 assert rec['url']==s['locator'] and terms['url']==s['terms_url']
 v=json.loads((d/'validation.json').read_bytes())['input_digests']
 assert v['capture']==sha(capture) and v['terms']==sha(legal)
 for a in read(dest/'rights_review.csv'):
  if a['dataset_id']!=k:continue
  assert a['sha256']==x['sha256']
  f={'source material':capture,'data':d/'data/observations.csv'}.get(a['asset'],d/'checksums.sha256')
  rows.append(dict(asset_id='/'.join([k,s['edition_id'],a['asset'],x['version']]),release_pin=x['sha256'],edition=s['edition_id'],asset=a['asset'],provider=s['publisher'],author='BIS and source providers per series',rights_holder='unconfirmed',file=local(f),sha256=sha(f),retrieved_utc=rec['retrieved_utc'],receipt=rec['receipt'],capture_sha256=v['capture'],terms_url=terms['url'],terms_sha256=v['terms'],terms_retrieved=terms['retrieved_utc'],scope='All pinned release files for metadata and translation review',credit=s['citation'],adaptation=x['method'],conditions=s['rights_summary'],privacy='Aggregate series, pending review',expiry='unconfirmed',commercial='unresolved',modification='unresolved',share_alike='unresolved',database_rights='unresolved',redistribution='unresolved',public_archive='unresolved',cran='unresolved',reviewer='',decision_date='',rationale='Technical evidence only'))
assert len(rows)==len(set(r['asset_id'] for r in rows))==32
write(private/'modern/asset-evidence.csv',rows)
print('32 pending asset records, verified source and terms receipts')
