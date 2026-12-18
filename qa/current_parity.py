"""Decode every offline table. Compare source fields, joins and order to CSVs."""
from current_library import dest,read
import csv,json
if not __debug__:raise RuntimeError('Enable assertions')
count=0
for x in read(dest/'data/catalog.csv'):
 k=x['dataset_id']
 f=dest/'data'/k
 page=(dest/'tables'/(k+'.html')).read_text(encoding='utf8')
 begin=page.index('const columns=')+len('const columns=')
 decode=json.JSONDecoder().raw_decode
 cols,n=decode(page,begin)
 assert page.startswith(',words=',n)
 words,n=decode(page,n+7)
 assert page.startswith(',data=',n)
 rows,n=decode(page,n+6)
 assert page[n]==';' and len(rows)==int(x['rows']) and len(set(words))==len(words)
 regional=k.startswith('rus_regions_')
 if regional:
  mapping={r['series']:r for r in read(f/'metadata/series.csv')}
  notes={r['note_id']:r['note'] for r in read(f/'metadata/notes.csv')} if (f/'metadata/notes.csv').exists() else {}
 with (f/'data/observations.csv').open(encoding='utf-8-sig',newline='') as fp:
  reader=csv.DictReader(fp)
  for record,codes in zip(reader,rows,strict=True):
   decoded=dict(zip(cols,(words[i] for i in codes),strict=True))
   if regional:
    meta=mapping[record['series']]
    assert record['indicator']==meta['indicator'] and record['unit']==record['series']
    assert decoded.pop('measure_ru')==meta['measure_ru'] and decoded['unit_ru']==meta['unit_ru']
    decoded.pop('unit_ru')
    assert decoded.pop('note')==(notes[record['note_id']] if record['note_id'] else '')
    decoded['unit']=decoded['series']
   assert decoded==record,(k,reader.line_num)
   count+=1
 print(k,len(rows),flush=True)
assert count==1255433
print(count,'matching observations')
