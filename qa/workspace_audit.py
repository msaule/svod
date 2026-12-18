"""Offline negative audit of the private 143-table snapshot. Exit 2 is HOLD."""
import csv, hashlib, json, math, sys
from pathlib import Path
from collections import Counter
if not __debug__: raise RuntimeError("Assertions required")
root=Path('../svod-private').resolve()
files={'core':'extended/rights_review.csv','regional':'regions_next/library/rights_review.csv',
       'municipal':'municipal/rights.csv','yearbooks':'yearbooks/library/rights_review.csv'}
assets={'data','metadata','translated labels','source material'}
def rows(f):
    with f.open(encoding='utf-8-sig',newline='') as stream:
        for row in csv.DictReader(stream):
            assert None not in row and None not in row.values(),f
            yield row
def sha(f):
    with f.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def review(lib,records):
    result={}
    for r in records:
        key=(r.get('dataset_id') or r['asset_id'].split('/')[0],r.get('edition_id') or r['edition'],r['asset'])
        assert key not in result,(lib,key)
        pin=r.get('release_pin') or r.get('pin') or r['sha256']
        # This snapshot has no decisions. Fail closed if review state changes.
        assert r['public_archive'] in ('pending','unresolved') and not r['reviewer'] and not r['decision_date'],key
        assert r.get('redistribution','unresolved') in ('pending','unresolved'),key
        result[key]=pin
    return result
def audit(t,rights):
    k=t['dataset_id']
    d=(root/t['csv']).resolve().parents[1]
    assert d.is_relative_to(root) and d.name==k and (root/t['sources']).resolve()==d/'metadata/sources.csv',k
    check=d/'checksums.sha256'
    assert sha(check)==t['sha256'],k
    hashes={f.relative_to(d).as_posix():sha(f) for f in d.rglob('*') if f.is_file() and f!=check}
    lines=check.read_text(encoding='utf-8-sig').splitlines()
    assert len(lines)==len(hashes) and set(lines)=={v+'  '+n for n,v in hashes.items()},k
    m=json.loads((d/'manifest.json').read_text(encoding='utf-8-sig'))
    v=json.loads((d/'validation.json').read_text(encoding='utf-8-sig'))
    assert m['dataset_id']==v['dataset_id']==k and m['version']==v['version']==t['version'],k
    assert m['license_id']=='local-only' and not m['persistent_id'],k
    refs=list(rows(d/'metadata/sources.csv'))
    editions={r['edition_id'] for r in refs}
    assert len(refs)==len(editions)==len(m['edition_ids']) and editions==set(m['edition_ids']),k
    assert all(r['locator'].strip() and r['citation'].strip() for r in refs),k
    for ed in editions:
        for a in assets:assert rights.pop((k,ed,a))==t['sha256'],(k,ed,a)
    lookup={}
    if k=='ussr_population':
        for x in rows(d/'metadata/lookup.csv'):
            pair=x['entity_id'],x['reference_date']
            assert pair not in lookup
            lookup[pair]=x
    ids={}
    n=0
    for r in rows(d/'data/observations.csv'):
        if k=='ussr_population':
            b=lookup.pop((r['entity_id'],r['reference_date']))
            oid,cell,value=b['obs_id'],b['cell_id'],r['population_thousands']
        else:oid,cell,value=r['obs_id'],None,r['value']
        assert oid.strip() and oid not in ids,(k,oid)
        ids[oid]=cell
        if value:
            assert math.isfinite(float(value)),(k,oid)
            n+=1
    total=len(ids)
    assert not lookup and (n,total-n)==(int(t['reported']),int(t['missing'])),(k,n,total)
    for r in rows(d/'metadata/lineage.csv'):
        assert r['edition_id'] in editions and all(s.strip() for s in r.values()),(k,r)
        cell=ids.pop(r['obs_id'])
        assert cell is None or cell==r['input_id'],(k,r)
    assert not ids,(k,len(ids))
    return dict(library=t['library'],dataset_id=k,pin=t['sha256'],reported=n,missing=total-n,
                linked=total,editions=len(editions),pending_assets=len(assets)*len(editions),
                validation=v['review_state'],nonpassing_checks=sum(x['outcome']!='pass' for x in v['checks']),
                license=m['license_id'],persistent_id='absent',promotion='HOLD')
def main():
    tables=list(rows(root/'TABLES.csv'))
    assert len(tables)==len({t['dataset_id'] for t in tables})==143
    rights={lib:review(lib,rows(root/f)) for lib,f in files.items()}
    out=[audit(t,rights[t['library']]) for t in tables]
    assert not any(rights.values())
    with open('records/workspace-holds.csv','w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print('Verified',len(out),'tables',Counter(r['validation'] for r in out))
    for col in ('reported','missing','linked','editions','pending_assets','nonpassing_checks'):
        print(col,sum(r[col] for r in out))
    print('HOLD all releases. Checks verify references within the snapshot, not source accuracy or permission.')
    return 2
if __name__=='__main__':sys.exit(main())

