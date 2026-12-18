"""Assemble the private current view without changing any earlier snapshot."""
from library_build import private,read,write,sha,dest as old,panel
from library_evidence import check_release,base,pin
import json,shutil
dest=private/'current'
patches=base/'revisions'
def build():
 assert sha(old/'data/catalog.csv')==pin
 assert sha(patches/'catalog.csv')=='4cc674c44cc5a293fb846ba8c347d62412eca4e5509fd09f8744729421fa97b6'
 dest.mkdir()
 updates={x['dataset_id']:x for x in read(patches/'catalog.csv')}
 catalog=read(old/'data/catalog.csv')
 credits=[];rights=[]
 for x in catalog:
  k=x['dataset_id']
  src=old/'data'/k
  if k in updates:
   src=patches/k
   x.update(updates.pop(k))
  f=dest/'data'/k
  shutil.copytree(src,f)
  check_release(f,x['sha256'])
  m=json.loads((f/'manifest.json').read_bytes())
  assert m['dataset_id']==k and m['version']==x['version']
  x.update(scope=m['scope'],method=m['methodology'],source=' | '.join(m['edition_ids']))
  for s in read(f/'metadata/sources.csv'):
   credits.append(dict(dataset_id=k,**{n:s[n] for n in 'edition_id publisher title_original locator citation accessed_date rights_summary'.split()}))
   for a in ['data','translated labels','metadata','source material']:
    rights.append(dict(dataset_id=k,sha256=x['sha256'],edition_id=s['edition_id'],asset=a,redistribution='pending',public_archive='pending',decision_date='',reviewer=''))
 assert not updates and len(credits)==166 and len(rights)==664
 assert [sum(int(x[k]) for x in catalog) for k in ['rows','reported','missing']]==[1255433,1014860,240573]
 write(dest/'data/catalog.csv',catalog)
 write(dest/'citations.csv',credits)
 write(dest/'rights_review.csv',rights)
 for name in ['availability.csv','geographies.csv','indicators.csv','m49_reference.csv','measures.csv','missing.csv','replicated_pilot.csv','rsfsr_revisions.csv','transition_results.csv','EXAMPLES.R']:
  shutil.copyfile(old/name,dest/name)
 for name in ['trade-recheck.csv','census-recheck.csv','census-denominators.csv']:
  shutil.copyfile(base/name,dest/name)
 for name in ['CENSUS-REVIEW.md','s04_comparison.csv']:
  shutil.copyfile(panel/name,dest/name)
 routes=read(old/'source-register.csv')
 for r in routes:
  r['follow_up']=''
  if r['source'] in {'S04','S05','S44'}:
   r['follow_up']='Web reader reached the census reference after direct DNS failure. See CENSUS-REVIEW.md.'
 write(dest/'source-register.csv',routes)
 current=sha(dest/'data/catalog.csv')
 for name in ['START.R','REVIEW.md']:
  content=(old/name).read_text(encoding='utf-8-sig')
  assert pin in content
  content=content.replace(pin,current).replace('1,255,421','1,255,433').replace('1,014,848','1,014,860')
  if name=='REVIEW.md':
   content+='\n\n## Integrated revisions\n\nThe four revised tables replace their prior versions. Read citations.csv and metadata/sources.csv for source links.\n\n'
   content+=(base/'README.md').read_text(encoding='utf-8-sig').split('## Current revisions')[1].split('- ussr_foreign_flows',1)[1].split('Use revisions/catalog.csv')[0].join(['- ussr_foreign_flows',''])
   content+='\nSee trade-recheck.csv for the scan comparison. The added rows are marked added and have no earlier observation ID. For the census checks see CENSUS-REVIEW.md, census-recheck.csv and census-denominators.csv.\n'
  (dest/name).write_text(content,encoding='utf8')
 print('current catalog',current)
if __name__=='__main__':build()
