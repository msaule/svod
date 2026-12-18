from regions_bundle import root,dest,read,write,raw,check,sha
from library_evidence import local,receipt
from pathlib import Path
import json
terms=check('regions_collection.html')
guide=check('guide.pdf')
cap=check('regions.parquet')
rows=[]
for item in read(dest/'rights_review.csv'):
 d=dest/'data'/item['dataset_id']
 assert sha(d/'checksums.sha256')==item['release_pin']
 m=json.loads((d/'manifest.json').read_bytes())
 [s]=read(d/'metadata/sources.csv')
 assert s['locator']==cap['url'] and s['landing_url']==terms['url'] and s['codebook_url']==guide['url']
 f={'source material':raw/'regions.parquet','data':d/'data/observations.csv'}.get(item['asset'],d/'checksums.sha256')
 rows.append(dict(**item,asset_id='/'.join([item['dataset_id'],item['edition_id'],item['asset']]),file=local(f),sha256=sha(f),provider=s['publisher'],author='Rosstat, processing by To Be Precise',rights_holder='unconfirmed',required_credit=s['citation'],capture_sha256=cap['sha256'],retrieved_utc=cap['time'],terms_url=terms['url'],terms_evidence=local(raw/'regions_collection.html'),terms_sha256=terms['sha256'],terms_time=terms['time'],license='CC BY 4.0 stated by provider',conditions='Retain credit, license, modification notice and applicable exceptions',guide_sha256=guide['sha256'],scope='Whole pinned file set for labels and metadata',changes=m['methodology'],modification='unresolved',commercial='unresolved',share_alike='unresolved',database_rights='unresolved',expiry='unconfirmed',privacy='Aggregate data, pending review',rationale='Evidence inventory only'))
assert len({r['asset_id'] for r in rows})==len(rows)==160
write(root/'review-inventory.csv',rows)
print('160 unresolved records with pinned source evidence')
