"""Generate private, offline review pages outside the package and public site."""
import csv,json,html
from pathlib import Path
from collections import Counter
base=Path('../svod-private/expansion')
root=base/'first'
view=base/'browse'
view.mkdir(exist_ok=True)
esc=html.escape
def load(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
index=load(root/'catalog.csv')
indicator=load(root/'indicators.csv')
domains={'demography':'Демография','nationalities':'Национальный состав','trade':'Внешняя торговля','housing':'Жильё','healthcare':'Здравоохранение','education':'Образование','industry':'Промышленность','labor':'Труд','transport':'Транспорт','economy':'Экономика','consumption':'Потребление','environment':'Окружающая среда','agriculture':'Сельское хозяйство'}
style="""*{box-sizing:border-box}body{margin:0;background:#f6f5f1;color:#152f35;font:16px/1.55 system-ui,sans-serif}main{max-width:1220px;margin:auto;padding:24px 4vw 72px}header{border-top:5px solid #964722;border-bottom:1px solid #b9c4c4;padding:12px 0;display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px}header b{letter-spacing:.23em}h1,h2{font-family:Georgia,serif;font-weight:normal;line-height:1.12}h1{font-size:clamp(34px,4vw,55px);margin:36px 0 16px}h2{font-size:30px;margin:28px 0 0}p{max-width:86ch}a{color:#07535a;text-underline-offset:3px}a:hover{color:#8b3915}small,.minor{color:#4d6368}strong{color:#873f1d}nav,.controls,.tags{display:flex;gap:12px 20px;align-items:center;flex-wrap:wrap;margin:18px 0}input,select,button{font:inherit;color:inherit;background:white;padding:9px 12px;border:1px solid #859b9e;border-radius:3px;max-width:100%}input{flex:1;min-width:min(220px,100%)}button{cursor:pointer}button:disabled{opacity:.5}article{border-top:1px solid #bcc8c8;display:grid;grid-template-columns:1fr auto;gap:10px;align-items:center;padding:17px 0}article a:first-child{font-size:19px;font-weight:650}article[hidden],section[hidden]{display:none}code{font-size:14px;overflow-wrap:anywhere}summary{cursor:pointer}details{margin:12px 0}section{margin:36px 0}section h2{margin-bottom:14px}h2 small{font:16px system-ui,sans-serif}.scroll{max-height:66vh;overflow:auto;background:#fff;border:1px solid #bacaca}table{border-collapse:collapse;font:14px/1.4 system-ui,sans-serif;white-space:nowrap;width:100%;font-variant-numeric:tabular-nums}th,td{padding:10px 14px;text-align:left}th{background:#153e43;color:white;position:sticky;top:0}tbody tr:nth-child(even){background:#f1f5f4}tbody tr:hover{background:#fbe9cf}.flag{background:#f5e8da;border-left:3px solid #99451d;padding:14px 20px}button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #a54416;outline-offset:2px}@media(max-width:680px){article{grid-template-columns:1fr}.controls>*{width:100%}h2 small{display:block;margin:6px 0}}"""
def page(title,main,script):
 return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'"><title>{esc(title)} · Svod</title><style>{style}</style><main><header><b>SVOD</b><span>Local research edition &nbsp; / &nbsp; 13 December 2026</span><strong>Private · Review pending</strong></header>{main}</main><script>{script}</script></html>"""
def links(prefix,key):
 return ' &nbsp; '.join(f'<a href="{prefix}first/{key}/{path}">{name}</a>' for name,path in [('CSV','data/observations.csv'),('Sources','metadata/sources.csv'),('Codebook','metadata/codebook.csv'),('Lineage','metadata/lineage.csv'),('Manifest','manifest.json')])
head="""<h1>Soviet and modern statistics</h1>
<p>38 tables across 13 domains. Explore 58,137 reported values and 7,151 missing entries. A count, rate or index occupies one row. Totals can overlap with their components.</p>
<nav><a href="START.R">R examples</a><a href="first/catalog.csv">Catalog CSV</a><a href="first/indicators.csv">69 World Bank indicators</a><a href="first/availability.csv">Country coverage</a><a href="REVIEW.md">Review notes</a></nav>
<p class="flag">Historical borders, currency bases and census categories change. Read each table’s scope before joining years. All files are local research drafts.</p>
<div class="controls"><input id="q" type="search" aria-label="Search tables and indicators" placeholder="Search by subject, indicator or country"><select id="era" aria-label="Collection"><option value="">All collections</option><option value="soviet">Soviet</option><option value="russia">Russia</option><option value="comparison">Comparison</option></select><button id="clear">Reset</button><output id="count" aria-live="polite">38 tables</output></div>"""
for domain,ru in domains.items():
 head+=f'<section><h2>{domain.title()} &nbsp; <small lang="ru">{ru}</small></h2>'
 for x in sorted([x for x in index if x['domain']==domain],key=lambda x:x['collection']!='soviet'):
  key=x['dataset_id'];title=esc(x['title']);note=esc(x['method']);scope=esc(x['scope'])
  data=load(root/key/'data/observations.csv')
  headers=list(data[0])
  period=esc(x['period']);era=x['collection']
  summary=f"{era.title()} · {period} · {int(x['reported']):,} reported · {int(x['missing']):,} missing"
  terms=' '.join(sorted({r.get(n,'') for r in data for n in ('iso3','country','indicator','measure','label_ru','label_en','category','series')}))
  head+=f"""<article data-era="{era}" data-tags="{esc(terms+' '+domain+' '+ru)}"><div><a href="browse/{key}.html">{title}</a><br>{summary}<br><code>{key}</code> <small>v{x['version']}</small></div><div><a href="first/{key}/data/observations.csv">CSV</a> &nbsp; <a href="first/{key}/metadata/sources.csv">Sources</a></div></article>"""
  options=''
  filters=['iso3','measure','year','period','level','status','series','reference','label_en','category']
  for n in filters:
   if n not in headers:continue
   vals=sorted({r[n] for r in data if r[n]})
   if len(vals)<2:continue
   options+=f'<select data-column="{headers.index(n)}" aria-label="{n}"><option value="">All · {n}</option>'+''.join('<option>'+esc(v)+'</option>' for v in vals)+'</select>'
  main=f"""<nav><a href="../index.html">← Catalog</a><code>{key} / {x['version']}</code></nav><h1>{title}</h1><p>{summary}</p><p>{scope}</p><p class="flag">{note}</p><nav>{links('../',key)}</nav>
  <details><summary>R access and checksum</summary><p>Run START.R from the expansion directory. Then use <code>get_local("{key}")</code>.</p><code>{x['sha256']}</code></details>
  <div class="controls"><input id="q" type="search" placeholder="Search this table" aria-label="Search this table">{options}<button id="clear">Reset</button></div>
  <nav><output id="count" aria-live="polite"></output><button id="prev">Previous</button><button id="next">Next</button><small>— marks an empty field. CSV includes the full table.</small></nav>
  <noscript>Open the CSV above to view the data.</noscript><div class="scroll" tabindex="0" role="region" aria-label="Data rows"><table><thead><tr>{''.join('<th scope="col">'+n+'</th>' for n in headers)}</tr></thead><tbody></tbody></table></div>"""
  script='const rows='+json.dumps([list(r.values()) for r in data],ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+""";
const $=s=>document.querySelector(s),sel=Array.from(document.querySelectorAll("select"));let start=0;
function render(){let q=$('#q').value.toLowerCase().trim();
let found=rows.filter(r=>sel.every(s=>!s.value||r[s.dataset.column]===s.value)&&(!q||r.join(" ").toLowerCase().includes(q)));
let n=found.length; $('#count').textContent=(n?start+1:0)+'–'+Math.min(n,start+50)+' of '+n;
$('#prev').disabled=!start;$('#next').disabled=start+50>=n;
let body=$('tbody');body.replaceChildren();for(let r of found.slice(start,start+50)){let tr=body.insertRow();for(let v of r)tr.insertCell().textContent=v||'—'}
$('.scroll').scrollTop=0}
function refresh(){start=0;render()}
$('#q').oninput=refresh;sel.forEach(s=>s.onchange=refresh);$('#clear').onclick=()=>{sel.forEach(s=>s.value='');$('#q').value='';refresh()};
$('#next').onclick=()=>{start+=50;render()};$('#prev').onclick=()=>{start-=50;render()};refresh();"""
  (view/(key+'.html')).write_text(page(x['title'],main,script),encoding='utf8')
 head+='</section>'
script="""const q=document.querySelector('#q'),e=document.querySelector('#era');
function run(){let n=0;for(let t of document.querySelectorAll('article')){t.hidden=(e.value&&e.value!==t.dataset.era)||!(t.textContent+' '+t.dataset.tags).toLowerCase().includes(q.value.trim().toLowerCase());if(!t.hidden)n++}
for(let s of document.querySelectorAll('section'))s.hidden=!s.querySelector('article:not([hidden])');
document.querySelector('#count').textContent=n+' tables'}
q.oninput=run;e.onchange=run;document.querySelector('#clear').onclick=()=>{e.value='';q.value='';run()};run()"""
(base/'index.html').write_text(page('Research catalog',head,script),encoding='utf8')
print(len(index),'local table views')

