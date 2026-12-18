"""Local research audit. No network or public output."""
from pathlib import Path
import csv, json, hashlib, decimal, datetime
D = decimal.Decimal
private = Path('../svod-private')
pins = {'S01':'6aa36a2a7f7d550596fdf463773b8132131176814fc6479ad2615593eb28952e',
        'S29':'cc1825f5b4727831dd56836a94f0f921bb4358f408622b165310e034a7d6b791'}
def read_csv(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def capture(key,ext):
    folder=private/'captures'/(key+'-'+pins[key])
    b=(folder/('capture.'+ext)).read_bytes()
    meta=json.loads((folder/'record.json').read_text())
    assert len(b)==meta['bytes'] and hashlib.sha256(b).hexdigest()==meta['sha256']==pins[key]
    return b
def recovery(series,base,horizon):
    low=min(range(base,2000),key=series.get)
    back=next((t for t in range(low+1,2021-horizon)
               if all(series[y]>=series[base] for y in range(t,t+horizon))),None)
    return low,series[low]-series[base],back
def audit():
    if not __debug__:raise RuntimeError('Assertions required')
    original=read_csv(Path('records/inventory.csv'))
    for f in original:
        assert hashlib.sha256((Path('..')/f['name']).read_bytes()).hexdigest()==f['sha256'].lower()
    assert capture('S01','pdf').startswith(b'%PDF-')
    lookup=read_csv(private/'lookup.csv')
    pilot=read_csv(Path('../soviet_population.csv'))
    rows=read_csv(private/'page36.csv')
    assert len(lookup)==len(pilot)==48 and len(rows)==16
    assert len(set(x['cell_id'] for x in lookup))==48
    for item,link in zip(pilot,lookup):
        key=item['entity_id']
        year=item['reference_date'][:4]
        row=rows[int(key[2:])]
        assert item['name_ru']==row['name_ru']
        assert link['cell_id']=='p36/'+row['name_ru']+'/'+year
        assert link['obs_id']=='S01-1990-'+key+'-'+item['reference_date']
        assert row[year]==item['population_thousands']
    print('S01 pinned bytes and all 48 cell coordinates verified against earlier extraction. Independent review outstanding.')
    meta,items=json.loads(capture('S29','json'),parse_float=D)
    assert meta['lastupdated']=='2026-11-11' and meta['total']==len(items)==240
    assert all(i['indicator']['id']=='SP.DYN.LE00.IN' for i in items)
    bykey={(i['countryiso3code'],i['date']): i for i in items}
    lesson=read_csv(Path('../life_expectancy.csv'))
    assert len(lesson)==len(bykey)==len(set((d['iso3'],d['year']) for d in lesson))==240
    for d in lesson:
        i=bykey[d['iso3'],d['year']]
        assert d['country']==i['country']['value'] and D(d['life_expectancy'])==i['value']
    print('S29 revision and all 240 observations match frozen lesson exactly at source precision.')
    out=[]
    for country in sorted(set(k[0] for k in bykey)):
        s={int(y):d['value'] for (c,y),d in bykey.items() if c==country}
        assert set(s)==set(range(1990,2020))
        for base in (1990,1991):
            for horizon in (1,3):
                low,change,back=recovery(s,base,horizon)
                out.append([country,base,horizon,low,change,back,'censored' if back is None else 'reached'])
    with (private/'sensitivity.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['iso3','baseline','years_required','low_year','change_at_low','first_return','status'])
        w.writerows(out)
    print('32 sensitivity rows written privately. Complete balanced eight-country cohort, 1990 through 2019.')
if __name__=='__main__':audit()
