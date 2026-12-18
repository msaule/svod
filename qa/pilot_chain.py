"""Check the surviving evidence for the S01 pilot without issuing a decision."""
import csv, json, hashlib
from pathlib import Path
if not __debug__:raise RuntimeError('Assertions required')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def table(p,fields,n):
    data=rows(p)
    out={tuple(r[k] for k in fields):r for r in data}
    assert len(data)==len(out)==n,p
    return out
def chain(root,folder,record):
    root=root.resolve()
    pin=sha(folder/'checksums.sha256')
    evidence=root/'submission-8744f3f9/confirmation.json'
    assert record['evidence']=='submission-8744f3f9/confirmation.json'
    assert evidence.resolve().is_relative_to(root) and sha(evidence)==record['evidence_sha256']
    c=read(evidence)
    assert c['release_pin']==pin==record['release_pin']
    assert c['reviewer']==record['reviewer'] and c['confirmation_date']==record['decision_date']
    capture=read(folder/'validation.json')['input_digests']['capture']
    md='submission-8744f3f9/USSR_Population_Russian_English.md'
    expected={md,'submission-8744f3f9/comparison.md','blind-review/context.json','blind-review/entry.csv',
              'page36.csv','discrepancies.csv',f'captures/S01-{capture}/capture.pdf'}
    assert set(c['sha256'])==expected
    for name,pinfile in c['sha256'].items():
        p=(root/name).resolve()
        assert p.is_relative_to(root) and sha(p)==pinfile,name
    assert c['sha256'][f'captures/S01-{capture}/capture.pdf']==capture
    context=read(root/'blind-review/context.json')
    assert context['reviewer']==c['reviewer'] and context['source_sha256']==capture
    assert context['blind_read'] is True and context['review_date']==c['confirmation_date']
    lines=(root/md).read_text(encoding='utf-8-sig').splitlines()
    start=lines.index('### Страница 36. '+context['caption'])
    assert context['units']=='(тыс. человек)' and context['units'] in lines[start:start+5]
    for note in ['date_note','population_note']:assert context[note] in lines[:start]
    years=['1979','1989','1990']
    assert [context['column_'+str(i)] for i in range(1,4)]==years
    header=lines.index('| Республика | 1979 | 1989 | 1990 |',start)
    assert not lines[header+18].startswith('|')
    original=root.parent/'soviet_population.csv'
    inv=table(Path('records/inventory.csv'),['name'],len(rows(Path('records/inventory.csv'))))
    assert sha(original)==inv[(original.name,)]['sha256'].lower()
    keys=['entity_id','reference_date']
    source=table(original,keys,48)
    packaged=table(folder/'data/observations.csv',keys,48)
    assert source==packaged
    lookup=table(folder/'metadata/lookup.csv',keys,48)
    lineage=table(folder/'metadata/lineage.csv',['obs_id'],48)
    entry=rows(root/'blind-review/entry.csv')
    previous=rows(root/'page36.csv')
    assert len(entry)==len(previous)==16 and not rows(root/'discrepancies.csv')
    result=[]
    for i,(a,b) in enumerate(zip(entry,previous),1):
        fields=[s.strip() for s in lines[header+i+1].strip('|').split('|')]
        label=fields[0]
        assert a['row_number']==str(i) and label==a['label_original']==b['name_ru']
        assert len(fields)==4
        for j,date in enumerate(['1979-01-17','1989-01-12','1990-01-01'],1):
            year=date[:4]
            key,=[k for k,r in packaged.items() if r['name_ru']==label and k[1]==date]
            r=packaged[key]
            assert fields[j]==a['value_'+str(j)]==b[year]==r['population_thousands']
            assert r['source_page']=='36' and r['basis']==('census' if j<3 else 'start_of_year')
            link=lookup[key]
            l=lineage.pop((link['obs_id'],))
            assert link['cell_id']==l['input_id']==f'p36/{label}/{year}'
            assert l['edition_id']=='S01-1990' and l['input_id'] in l['source_locator']
            result.append(dict(markdown_line=header+i+2,printed_row=i,obs_id=link['obs_id'],
                               source_locator=l['source_locator'],**r))
    assert not lineage
    for year in years:
        counts=[int(x['population_thousands']) for x in result if x['reference_date'][:4]==year]
        assert counts[0]==sum(counts[1:])
    return result
if __name__=='__main__':
    root=Path('../svod-private')
    folder=root/'verified_a/ussr_population'
    pin=sha(folder/'checksums.sha256')
    result=chain(root,folder,read(root/'decisions.json')[pin]['blind_transcription'])
    with (root/'evidence/pilot-trace.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(result[0]))
        w.writeheader()
        w.writerows(result)
    print(pin,'Seven evidence digests verified. 16 labels, 48 values, three exact totals.')
    print('Both context notes match the submitted text. Original acquisition and editorial review remain open.')

