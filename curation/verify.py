"""Independent offline acceptance audit. Requires jsonschema 4.25.1."""
import decimal, csv, datetime, hashlib, json, sys, re
from pathlib import Path
from jsonschema import Draft202012Validator

def finite_number(v):
    assert decimal.Decimal(v).is_finite()

def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def check(p,private=False):
    read=lambda path: json.loads((p/path).read_text(encoding='utf8'))
    m=read('manifest.json')
    schema=json.loads(Path('schemas/manifest.json').read_text())
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(m)
    resources={r['resource_id']:r for r in m['resources']}
    assert len(resources)==len(m['resources'])
    paths={r['path'] for r in resources.values()}
    assert len(paths)==len(resources)
    files={f.relative_to(p).as_posix() for f in p.rglob('*') if f.is_file()}
    assert files==paths|{'checksums.sha256','manifest.json'}
    lines=(p/'checksums.sha256').read_text().splitlines()
    assert lines==[sha(p/k)+'  '+k for k in sorted(paths|{'manifest.json'})]
    assert m['environment_digest']==resources['environment']['sha256']
    for name in files:
        raw=(p/name).read_bytes()
        assert not raw.startswith(b'\xef\xbb\xbf') and b'\r' not in raw
        if not private: assert not re.search(r'svod-private|[A-Za-z]:[\\/]|РСФСР|147400|\.pdf|SU0[01]', raw.decode())
    tables={}
    for key,r in resources.items():
        f=p/r['path']
        assert sha(f)==r['sha256'] and f.stat().st_size==r['bytes']
        if f.suffix!='.csv': continue
        spec=read(r['schema_path'])
        with f.open(encoding='utf8',newline='') as stream:
            rows=csv.DictReader(stream,strict=True)
            assert rows.fieldnames==[v['name'] for v in spec['fields']]
            data=list(rows)
        tables[key]=data
        assert len(data)==r['row_count'] and spec['primary_key']==r['primary_key']
        keys=[tuple(d[k] for k in r['primary_key']) for d in data]
        assert keys==sorted(keys) and len(set(keys))==len(data) and all(all(k) for k in keys)
        for d in data:
            assert None not in d
            for fld in spec['fields']:
                v=d[fld['name']]
                if v=='': assert fld['nullable']
                else: {'boolean':lambda t:['true','false'].index(t),'number':finite_number,'integer':int,'date':datetime.date.fromisoformat,'string':str}[fld['logical_type']](v)
    a=tables['observations']
    if private:
        assert m['release_status']=='candidate' and m['license_id']=='local-only'
        assert m['dataset_id']==p.name
        return {k:sha(p/k) for k in files}
    assert [int(d['population_thousands']) for d in a]==[100,110,60,63,40,47]
    assert [d['name_ru'] for d in a[::2]]==['Итого','Север','Юг']
    assert [(d['entity_id'],d['reference_date']) for d in a]==[(i,t) for i in ['T00','T01','T02'] for t in ['2000-01-01','2010-01-01']]
    assert {(d['obs_id'],d['cell_id']) for d in tables['lookup']}=={(d['obs_id'],d['input_id']) for d in tables['lineage']}
    assert m['release_status']=='candidate' and m['license_id']=='local-only'
    return {k:sha(p/k) for k in files}

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Enable assertions')
    a,b=map(Path,sys.argv[1:])
    x=check(a)
    assert x==check(b)
    print('Two candidates identical, schema and all six tables validated, no pilot payload.',len(x),'files')
    print('Checksum pin',x['checksums.sha256'])


