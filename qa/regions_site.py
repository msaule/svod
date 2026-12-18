from regions_next import root
from library_build import read
dest=root/"library"
import json,html,csv
from pathlib import Path
esc=html.escape
def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
def put(f,s):f.write_text(s,encoding='utf8')
out=dest/'tables'
out.mkdir(exist_ok=True)
style="""<style>*{box-sizing:border-box}body{font:16px/1.5 system-ui;color:#152f39;background:#faf9f4;margin:3vw auto;width:93%;max-width:1380px}h1,h2{font-family:Georgia,serif;font-weight:400;line-height:1.15}h1{font-size:clamp(2rem,4vw,4rem);margin:.35em 0}p{max-width:95ch}header{color:#93412c;font-weight:bold;letter-spacing:.1em;font-size:.85rem}a{color:#065d5d;text-underline-offset:3px}nav,form{display:flex;align-items:center;gap:.8em;flex-wrap:wrap;margin:1rem 0}select,input,button{font:inherit;background:white;border:1px solid #759095;border-radius:4px;padding:.55em;max-width:100%}input{width:min(30em,100%)}button{cursor:pointer}article{border-top:1px solid #b7cbc9;padding:1em 0;display:grid;grid-template-columns:1.7fr 1fr 1fr;gap:.5em}article[hidden]{display:none}article a{font-weight:600}small{display:block;color:#48636d}table{white-space:nowrap;border-collapse:separate;border-spacing:0;font-size:.9rem}th,td{padding:.5em .7em;border-bottom:1px solid #cedada;text-align:left;white-space:normal;min-width:7em;max-width:32em;overflow-wrap:anywhere}th{position:sticky;top:0;background:#154753;color:white}tr:nth-child(even){background:#e4efeb}#wrap{overflow:auto;max-height:62vh}td:empty:before{content:'—';color:#766859}output{font-variant-numeric:tabular-nums}@media(max-width:700px){article{grid-template-columns:1fr}}body,article>*{overflow-wrap:anywhere}a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible,#wrap:focus-visible{outline:3px solid #9a3814;outline-offset:3px}
.paging{display:flex;gap:1em;align-items:center;flex-wrap:wrap;margin:1em 0}
label{max-width:100%;font-size:.9rem;font-weight:bold}label select{display:block;width:16em;font-weight:400;font-size:1rem}
caption{text-align:left;font-weight:bold;margin:.4rem 0}#controls{align-items:end}#controls input{width:20em}
@media(max-width:700px){#controls label,#controls select,#controls input{width:100%}}
</style>"""
def page(title):return '<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>'+esc(title)+' · Svod</title>'+style+'<body><header>SVOD &nbsp; / &nbsp; <span lang=ru>СВОД</span> &nbsp; · &nbsp; PRIVATE RESEARCH</header><main>'
index=read(dest/'data/catalog.csv')
home=page('Russian regions')+"""<h1>Russian regions, 2001–2025</h1>
<p lang="ru">Регионы России · Социально-экономические показатели</p>
<p>40 tables from 19 statistical publications. Search 1,294 indicator codes across 96 territorial labels. Counts include national, district and regional observations. The 2025 data cover only 26 codes.</p>
<p>Keep source editions separate. Check the breakdown, notes and units. ND means the unit is missing. CD marks an inapplicable field. Never append this edition to the earlier regional panel without reconciliation.</p>
<nav><a href="REVIEW.md">Research notes</a><a href="START.R">Start in R</a><a href="data/catalog.csv">Catalog</a><a href="data/measures.csv">Series</a><a href="years.csv">Coverage by year</a><a href="LATEST.R">Latest observations in R</a></nav>
<form onsubmit="return false"><input type=search id=q aria-label="Search" placeholder="Search titles, indicators or Russian terms"><select id=era aria-label="Collection"><option value="">All collections</option><option value=russia>Russia</option></select><button id=reset type=reset>Reset</button><output id=count aria-live=polite></output></form>"""
template=Path('qa/regions_table.html').read_text(encoding='utf-8-sig')
for x in sorted(index,key=lambda r:(r['domain'],r['title'])):
 k=x['dataset_id']
 f=dest/'data'/k
 title=esc(x['title'])
 src='../data/'+k+'/'
 head=page(x['title'])+f'<nav><a href="../index.html">← Library</a> {k} · {esc(x["period"])} · v0.1.0 · {x["rows"]} rows</nav><h1>{title}</h1><p>{esc(json.loads((f/"manifest.json").read_bytes())["scope"])}</p><p>{esc(json.loads((f/"manifest.json").read_bytes())["methodology"])}</p><nav>'
 for name,label in [('data/observations.csv','Observations CSV'),('metadata/codebook.csv','Dictionary'),('metadata/series.csv','Series'),('metadata/editions.csv','Editions'),('metadata/notes.csv','Notes'),('metadata/sources.csv','Sources'),('metadata/bibliography.csv','Bibliography'),('metadata/lineage.csv','Row origins'),('checksums.sha256','Checksums')]:
  if (f/name).exists():head+=f'<a href="{src+name}">{label}</a>'
 regional=True
 editions={r['edition']:r for r in read(f/'metadata/editions.csv')}
 series={s['series']:s for s in read(f/'metadata/series.csv')} if regional else {}
 notes={s['note_id']:s['note'] for s in read(f/'metadata/notes.csv')} if regional and (f/'metadata/notes.csv').exists() else {}
 terms={'BIS','Bank for International Settlements'} if k.startswith('bis_') else set()
 with (f/'data/observations.csv').open(encoding='utf-8-sig',newline='') as stream:
  data=csv.DictReader(stream)
  cols=list(data.fieldnames)
  if regional:cols=['measure_ru','subsection_ru','territory','year','value','unit_ru','level','status','series','indicator','oktmo','okato','raw_value','source_flag','note_id','note','edition','source_ru','section_ru','obs_id']
  pool={}
  vals=[]
  for row in data:
   if regional:
    row.update(editions[row['edition']])
    row.update(series[row['series']])
    row['note']=notes[row['note_id']] if row['note_id'] else ''
   for col in ('measure','measure_ru','indicator','territory','country','name_ru','label_ru','label_en','category','area','series','iso3','section_ru','subsection_ru','source_ru'):
    if col in row:terms.add(row[col])
   vals.append([pool.setdefault(row[c],len(pool)) for c in cols])
 assert len(vals)==int(x['rows'])
 home+=f'<article data-era="{x["collection"]}" data-terms="{esc(" ".join(sorted(terms)))}"><div><a href="tables/{k}.html">{title}</a><small>{k}</small></div><div>{x["domain"].title()} · {x["collection"]}<small>{esc(x["period"])}</small></div><div>{int(x["reported"]):,} numeric<small>{int(x["missing"]):,} without a value</small></div></article>'
 body=template.replace('@@TITLE@@',title).replace('@@HEADERS@@',''.join('<th scope="col">'+esc(c)+'</th>' for c in cols))
 body=body.replace('@@COLUMNS@@',js(cols)).replace('@@WORDS@@',js(list(pool))).replace('@@DATA@@',js(vals))
 put(out/(k+'.html'),head+body)
put(dest/'index.html',home+r'''</main><script>
const q=document.querySelector('#q'),era=document.querySelector('#era');
function show(){let n=0;for(let a of document.querySelectorAll('article')){
let text=(a.innerText+' '+a.textContent+' '+a.dataset.terms).toLowerCase();
a.hidden=!!(era.value&&a.dataset.era!==era.value)||!q.value.toLowerCase().trim().split(/\s+/).every(t=>text.includes(t));if(!a.hidden)n++}
document.querySelector('#count').textContent=n+' tables'}
q.oninput=show;era.onchange=show;document.querySelector('form').onreset=()=>setTimeout(show);show()</script></body></html>''')
print(len(index),'pages plus catalog')
