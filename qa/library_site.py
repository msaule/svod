from library_build import dest,read
import json,html,csv
from pathlib import Path
esc=html.escape
def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
def put(f,s):f.write_text(s,encoding='utf8')
out=dest/'tables'
out.mkdir(exist_ok=True)
style="""<style>*{box-sizing:border-box}body{font:16px/1.5 system-ui;color:#152f39;background:#faf9f4;margin:3vw auto;width:93%;max-width:1380px}h1,h2{font-family:Georgia,serif;font-weight:400;line-height:1.15}h1{font-size:clamp(2rem,4vw,4rem);margin:.35em 0}p{max-width:95ch}header{color:#93412c;font-weight:bold;letter-spacing:.1em;font-size:.85rem}a{color:#065d5d;text-underline-offset:3px}nav,form{display:flex;align-items:center;gap:.8em;flex-wrap:wrap;margin:1rem 0}select,input,button{font:inherit;background:white;border:1px solid #759095;border-radius:4px;padding:.55em;max-width:100%}input{width:min(30em,100%)}button{cursor:pointer}article{border-top:1px solid #b7cbc9;padding:1em 0;display:grid;grid-template-columns:1.7fr 1fr 1fr;gap:.5em}article[hidden]{display:none}article a{font-weight:600}small{display:block;color:#48636d}table{white-space:nowrap;border-collapse:separate;border-spacing:0;font-size:.9rem}th,td{padding:.5em .7em;border-bottom:1px solid #cedada;text-align:left;white-space:normal;min-width:7em;max-width:32em;overflow-wrap:anywhere}th{position:sticky;top:0;background:#154753;color:white}tr:nth-child(even){background:#e4efeb}#wrap{overflow:auto;max-height:62vh}td:empty:before{content:'—';color:#766859}output{font-variant-numeric:tabular-nums}@media(max-width:700px){article{grid-template-columns:1fr}}</style>"""
def page(title):return '<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>'+esc(title)+' · Svod</title>'+style+'<body><header>SVOD &nbsp; / &nbsp; СВОД &nbsp; · &nbsp; PRIVATE RESEARCH</header>'
index=read(dest/'data/catalog.csv')
home=page('Library')+"""<h1>Soviet and modern statistics</h1>
<p>33 Soviet tables, 24 Russian tables and 25 comparative tables. Explore 1,014,848 numeric entries. The other 240,573 rows have missing or disputed values. Counts include overlapping populations and editions.</p>
<nav><a href="REVIEW.md">Research notes</a><a href="START.R">Start in R</a><a href="data/catalog.csv">Catalog</a><a href="citations.csv">Citations</a><a href="source-register.csv">48 source routes</a><a href="measures.csv">Regional series</a><a href="transition_results.csv">Recovery study</a></nav>
<form onsubmit="return false"><input type=search id=q aria-label="Search" placeholder="Search titles, indicators or Russian terms"><select id=era aria-label="Collection"><option value="">All collections</option><option value=soviet>Soviet</option><option value=russia>Russia</option><option value=comparison>Comparison</option></select><button id=reset type=reset>Reset</button><output id=count aria-live=polite></output></form>"""
for x in sorted(index,key=lambda r:(r['domain'],r['title'])):
 k=x['dataset_id']
 f=dest/'data'/k
 title=esc(x['title'])
 src='../data/'+k+'/'
 head=page(x['title'])+f'<nav><a href="../index.html">← Library</a> {k} · {esc(x["period"])} · {x["rows"]} rows</nav><h1>{title}</h1><p>{esc(x["scope"])}</p><p>{esc(x["method"])}</p><nav>'
 for name,label in [('data/observations.csv','Original extract CSV'),('metadata/codebook.csv','Dictionary'),('metadata/series.csv','Series'),('metadata/notes.csv','Notes'),('metadata/sources.csv','Sources'),('metadata/bibliography.csv','Bibliography'),('metadata/lineage.csv','Row origins'),('checksums.sha256','Checksums')]:
  if (f/name).exists():head+=f'<a href="{src+name}">{label}</a>'
 regional=k.startswith('rus_regions')
 series={s['series']:s for s in read(f/'metadata/series.csv')} if regional else {}
 notes={s['note_id']:s['note'] for s in read(f/'metadata/notes.csv')} if regional and (f/'metadata/notes.csv').exists() else {}
 terms=set()
 with (f/'data/observations.csv').open(encoding='utf-8-sig',newline='') as stream:
  data=csv.DictReader(stream)
  cols=list(data.fieldnames)
  if regional:cols=['measure_ru','territory','year','value','unit_ru','level','status','series','indicator','oktmo','okato','raw_value','source_flag','note_id','note','obs_id']
  pool={}
  vals=[]
  for row in data:
   if regional:
    row.update(series[row['series']])
    row['note']=notes[row['note_id']] if row['note_id'] else ''
   for col in ('measure','measure_ru','indicator','territory','country','name_ru','iso3','section_ru'):
    if col in row:terms.add(row[col])
   vals.append([pool.setdefault(row[c],len(pool)) for c in cols])
 assert len(vals)==int(x['rows'])
 home+=f'<article data-era="{x["collection"]}" data-terms="{esc(" ".join(sorted(terms)))}"><div><a href="tables/{k}.html">{title}</a><small>{k}</small></div><div>{x["domain"].title()} · {x["collection"]}<small>{esc(x["period"])}</small></div><div>{int(x["reported"]):,} numeric<small>{int(x["missing"]):,} missing or flagged</small></div></article>'
 head+='''</nav><p>Search across fields. Separate terms with spaces. A dash marks a blank field. Regional views include linked labels and notes.</p><form onsubmit="return false"><input type=search id=q aria-label="Search rows" placeholder="Filter rows"><button id=prev>Previous</button><button id=next>Next</button><output id=count aria-live=polite></output></form><div id=wrap tabindex=0><table><thead><tr>'''+''.join('<th>'+esc(c)+'</th>' for c in cols)+'</tr></thead><tbody id=body></tbody></table></div>'
 put(out/(k+'.html'),head+'<script>const words='+js(list(pool))+',data='+js(vals)+''';
 const lower=words.map(w=>w.toLowerCase()),get=id=>document.getElementById(id);
 let rows=data,start=0;
 function draw(){
 let body=get('body');body.replaceChildren();
 for(let r of rows.slice(start,start+40)){
 let tr=body.insertRow();for(let i of r)tr.insertCell().textContent=words[i]}
 get('count').textContent=(rows.length?start+1:0)+'–'+Math.min(start+40,rows.length)+' of '+rows.length;
 get('prev').disabled=start===0;get('next').disabled=start+40>=rows.length;get('wrap').scrollTop=0}
 get('q').oninput=e=>{let t=e.target.value.toLowerCase().trim().split(/\s+/);
 rows=t[0]?data.filter(r=>t.every(a=>r.some(i=>lower[i].includes(a)))):data;start=0;draw()};
 get('next').onclick=()=>{start+=40;draw()};get('prev').onclick=()=>{start-=40;draw()};draw()</script></body></html>''')
put(dest/'index.html',home+'''<script>
const q=document.querySelector('#q'),era=document.querySelector('#era');
function show(){let n=0;for(let a of document.querySelectorAll('article')){
let text=(a.innerText+' '+a.textContent+' '+a.dataset.terms).toLowerCase();
a.hidden=!!(era.value&&a.dataset.era!==era.value)||!q.value.toLowerCase().trim().split(/\s+/).every(t=>text.includes(t));if(!a.hidden)n++}
document.querySelector('#count').textContent=n+' tables'}
q.oninput=show;era.onchange=show;document.querySelector('form').onreset=()=>setTimeout(show);show()</script></body></html>''')
print(len(index),'pages plus catalog')
