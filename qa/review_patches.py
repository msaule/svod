from library_evidence import base,dest,read,write,sha,json,check_release,local
from library_build import inventory,Path
from expand_pack import save,js,jsonschema,csvfile
import shutil
fixes={'eurostat_january':{'source_flag':'Eurostat observation status code, including breaks and estimates. The note field decodes it. A flag can accompany a numeric observation.'},
 'poland_population':{'source_flag':'BDL attrId from the source record as text. A numeric observation can have an attribute.'},
 'ussr_trade_partners':{'source_flag':'Printed zero marks an import shown as 0. Exact magnitude below published precision is unknown. The numeric field preserves zero.',
 'level':'World aggregate or individual trade partner. Exclude the aggregate when working with partners.'},
 'ussr_foreign_flows':{}}
def make(out):
 out.mkdir()
 items=[];rights=[]
 for k,changes in fixes.items():
  trade=k.startswith('ussr_')
  folder=base/'trade_a' if trade else dest/'data'
  [item]=[v for v in read(folder/'catalog.csv') if v['dataset_id']==k]
  src=folder/k
  check_release(src,item['sha256'])
  d=out/k
  shutil.copytree(src,d)
  before=item['version']
  if changes:
   version='0.2.1' if trade else '0.1.1'
   definitions=read(d/'metadata/codebook.csv')
   schema=json.loads((d/'metadata/schema.json').read_bytes())
   for field,definition in changes.items():
    [row]=[v for v in definitions if v['field_name']==field]
    [fieldinfo]=[v for v in schema['fields'] if v['name']==field]
    assert row['definition_en']==fieldinfo['definition_en']
    row['definition_en']=fieldinfo['definition_en']=definition
   csvfile(d/'metadata/codebook.csv',definitions)
   js(d/'metadata/schema.json',schema)
   msg='Correct field documentation for '+', '.join(changes)+'. No observation changes from '+before+'.'
   save(d/'CHANGELOG.md',version+' '+msg+'\n\n'+(d/'CHANGELOG.md').read_text(encoding='utf8'))
   save(d/'CITATION.bib',(d/'CITATION.bib').read_text(encoding='utf8').replace(before,version))
   v=json.loads((d/'validation.json').read_bytes())
   v['version']=version
   v['input_digests'].update(patch=sha(Path(__file__)),patch_base=item['sha256'])
   js(d/'validation.json',v)
   m=json.loads((d/'manifest.json').read_bytes())
   m.update(version=version,change_summary=msg,citation_text=m['citation_text'].replace(before,version))
   for res in m['resources']:
    f=d/res['path']
    res.update(sha256=sha(f),bytes=f.stat().st_size)
   jsonschema.validate(m,json.loads(Path('schemas/manifest.json').read_bytes()))
   js(d/'manifest.json',m)
   save(d/'checksums.sha256',''.join(sha(d/f)+'  '+f+'\n' for f in sorted(['manifest.json']+[r['path'] for r in m['resources']])))
   assert sha(d/'data/observations.csv')==sha(src/'data/observations.csv')
   assert sha(d/'metadata/lineage.csv')==sha(src/'metadata/lineage.csv')
   item.update(version=version,sha256=sha(d/'checksums.sha256'))
  check_release(d,item['sha256'])
  items.append({f:item[f] for f in 'dataset_id version title rows reported missing sha256'.split()})
  for row in read(base/('trade-review-inventory.csv' if trade else 'review-inventory.csv')):
   if row['dataset_id']!=k:continue
   if row['asset']!='source material':
    filename='data/observations.csv' if row['asset']=='data' else 'checksums.sha256'
    row.update(file=local(base/'revisions'/k/filename),sha256=sha(d/filename))
   row.update(asset_id='/'.join([k,row['edition_id'],row['asset'],item['version']]),release_pin=item['sha256'])
   rights.append(row)
 assert len(rights)==16
 write(out/'review.csv',rights)
 write(out/'catalog.csv',items)
if __name__=='__main__':
 a=base/'revisions';b=base/'replica'
 make(a);make(b)
 assert inventory(a)==inventory(b)
 print(len(inventory(a)),'identical files',sha(a/'catalog.csv'))

