from library_build import private,dest,read,sha,Path,json,write
from collections import defaultdict,Counter
from datetime import datetime
def inputs():
 index=defaultdict(list)
 receipts=defaultdict(list)
 for folder in [private/'captures',private/'panel/inputs',private/'panel/extra',private/'expansion/captures',*private.glob('submission-*'),Path('curation'),Path('schemas'),private/'blind-review']:
  for p in folder.rglob('*'):
   if not p.is_file() or set(p.parts)&{'renv','__pycache__','.git','_targets'}:continue
   index[sha(p)].append(p)
   if p.suffix=='.receipt' or p.name=='record.json' and folder==private/'captures':
    r=json.loads(p.read_bytes())
    receipts[r['sha256']].append((p,r))
 for p in [Path('../soviet_population.csv'),*private.glob('*.csv'),*private.glob('*.md'),*private.glob('expansion/*.txt')]:
  index[sha(p)].append(p)
 return index,receipts

