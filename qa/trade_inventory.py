from library_evidence import base,read,write,sha,receipt,json,local,check_release
a=base/'trade_a'
assert sha(a/'catalog.csv')=='22e4a16c32735b5e787e2dc947fe7a60c8d4ecafad99d45f5cfbea2f372f1ff8'
ref=base/'reference'
pdf=ref/'trade.pdf'
path=ref/'trade.pdf.receipt'
rec=receipt(path,json.loads(path.read_bytes()),sha(pdf),pdf.stat().st_size)
rows=[]
for item in read(a/'catalog.csv'):
 k=item['dataset_id']
 f=a/k
 check_release(f,item['sha256'])
 [s]=read(f/'metadata/sources.csv')
 assert s['locator']==rec['url']
 m=json.loads((f/'manifest.json').read_bytes())
 for prev in read(base/'review-inventory.csv'):
  if prev['dataset_id']!=k:continue
  p={'source material':pdf,'data':f/'data/observations.csv'}.get(prev['asset'],f/'checksums.sha256')
  prev.update(asset_id=prev['asset_id']+'/'+item['version'],file=local(p),sha256=sha(p),release_pin=item['sha256'],
   upstream_url=rec['url'],upstream_digest=sha(pdf),capture_receipt=rec['receipt'],retrieved_utc=rec['retrieved_utc'],
   evidence_type='captured source',credit_draft=s['citation'],adaptation=m['methodology'],provider_notes=s['rights_summary'])
  rows.append(prev)
assert len(rows)==8 and all(r['cran']==r['public_archive']=='unresolved' for r in rows)
write(base/'trade-review-inventory.csv',rows)
print(len(rows),'pending revision asset records')
