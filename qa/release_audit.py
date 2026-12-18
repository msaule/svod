"""Read-only negative gate for local candidates. This command cannot publish.
Exit 2 means evidence remains missing. Any other exception is an audit failure.
"""
from pathlib import Path
import json, sys, hashlib, csv
from datetime import date
from pilot_chain import chain

if not __debug__: raise RuntimeError("Assertions required")
private=Path('../svod-private')
def read(p):
    return json.loads(p.read_text(encoding='utf8'))
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def has_record(a, pin):
    if not isinstance(a,dict) or a.get('release_pin')!=pin or a.get('decision')!='approved':
        return False
    if not all(isinstance(a.get(k),str) and a[k].strip() for k in ['reviewer','decision_date','evidence','reason']):
        return False
    try:
        if date.fromisoformat(a['decision_date'])>date.today():return False
    except ValueError:return False
    f=(private/a['evidence']).resolve()
    return f.is_relative_to(private.resolve()) and f.is_file() and digest(f)==a.get('evidence_sha256')

def verify_assets(name,relevant):
    inventory={
        'ussr_population':('S01',['chapter PDF','rendered page images','transcribed counts',
                                  'translated English labels','derived changes']),
        'wdi_life_expectancy':('S29',['API response','country-year subset','recovery results'])
    }
    prefix,assets=inventory[name]
    assert len(relevant)==len(assets) and {a['asset_id']:a['asset'] for a in relevant}=={
        f'{prefix}-{i}':asset for i,asset in enumerate(assets,1)},name

def inspect(folder, rights, signatures):
    m=read(folder/'manifest.json')
    pin=digest(folder/'checksums.sha256')
    v=read(folder/'validation.json')
    assert m['dataset_id']==folder.name and v['dataset_id']==folder.name
    assert m['version']==v['version']
    expected=dict(line.split('  ',1)[::-1] for line in (folder/'checksums.sha256').read_text().splitlines())
    assert expected=={f.relative_to(folder).as_posix():digest(f) for f in folder.rglob('*')
                      if f.is_file() and f!=folder/'checksums.sha256'}
    relevant=[r for r in rights if r['release_pin']==pin]
    assert relevant and all(r['edition'] in m['edition_ids'] for r in relevant)
    verify_assets(folder.name,relevant)
    for asset in relevant:
        receipt=private/asset['capture_record']
        capture=read(receipt)
        assert capture['sha256']==asset['capture_sha256']==v['input_digests']['capture']
        assert digest(next(receipt.parent.glob("capture.*")))==capture['sha256']
    missing=[]
    if m['license_id']=='local-only':missing.append('private license status')
    if v['review_state']!='approved':missing.append('validation review')
    if any(c['outcome']!='pass' for c in v['checks']):missing.append('nonpassing required check')
    for a in relevant:
        if (a['public_archive']!='yes' or a['redistribution']!='yes' or not a['reviewer'] or not a['decision_date']
            or any(a[k] in ('',None,'unknown','unresolved','hold','unconfirmed') for k in
                   ('modification','commercial','database_rights','rights_holder','expiry'))):
            missing.append('rights '+a['asset_id'])
    roles=['scope_and_credits','domain','privacy','rights','reproduction','owner','identifier_reservation']
    if folder.name=='ussr_population':
        roles+=['blind_transcription','reconciliation','translation']
    decisions=signatures.get(pin,{})
    if folder.name=='ussr_population' and has_record(decisions.get('blind_transcription'),pin):
        chain(private,folder,decisions['blind_transcription'])
    for role in roles:
        if not has_record(decisions.get(role),pin):missing.append(role)
    if 'blind_transcription' in roles and decisions.get('blind_transcription',{}).get('reviewer') and (
        decisions['blind_transcription']['reviewer']==decisions.get('original_entry',{}).get('reviewer')
        or not has_record(decisions.get('original_entry'),pin)):
        missing.append('independence unverified')
    if not m['persistent_id']: missing.append('persistent identifier')
    print(folder.name,m['version'],pin)
    print('HOLD' if missing else 'Evidence present. Human verification still required.',', '.join(missing))
    return bool(missing)

if __name__=='__main__':
    raw=read(private/'rights.json')['records']
    assert len(raw)==len({r['asset_id'] for r in raw})
    decisions=private/'decisions.json'
    signatures=read(decisions) if decisions.exists() else {}
    holds=[inspect(private/'verified_a'/name,raw,signatures) for name in ('ussr_population','wdi_life_expectancy')]
    description=Path('pkg/svod/DESCRIPTION').read_text(encoding='utf8')
    license_lines=Path('pkg/svod/LICENSE').read_text().splitlines()
    identity=('License: MIT + file LICENSE' in description.splitlines()
              and 'person("Markuss", "Saule", role = c("aut", "cre")' in description
              and 'email = "markusstomas@gmail.com"' in description
              and license_lines==['YEAR: 2026','COPYRIGHT HOLDER: Markuss Saule'])
    if not identity:print('CRAN HOLD: verify package metadata against owner decision')
    example=read(Path('pkg/svod/inst/extdata/example/manifest.json'))
    restricted=example.get('license_id') in (None,'','local-only')
    if restricted:print('CRAN HOLD: bundled example lacks public distribution clearance. MIT applies to software only.')
    packaging=not identity or restricted
    print('No authorization is conferred by the evidence inventory. No files staged or transmitted.')
    sys.exit(2 if any(holds) or packaging else 0)
