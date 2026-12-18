"""Private offline directory across separately pinned libraries."""
from library_build import private,read,write,sha
from pathlib import Path
from bs4 import BeautifulSoup
import html,json
folders={'core':'extended','regional':'regions_next/library','municipal':'municipal/library','yearbooks':'yearbooks/library'}
labels=['Core collection','Russian regions','Municipal demography','Soviet yearbooks']
def build():
 rows=[];terms={};links=[]
 for (name,path),label in zip(folders.items(),labels):
  f=private/path
  page=BeautifulSoup((f/'index.html').read_text(encoding='utf8'),'html.parser')
  links.append(f'<a href="{path}/index.html">{label}</a>')
  for article in page.select('article'):
   k=Path(article.a['href']).stem
   assert k not in terms
   terms[k]=article['data-terms']
  for x in read(f/'data/catalog.csv'):
   k=x['dataset_id']
   folder=f/'data'/k
   assert sha(folder/'checksums.sha256')==x['sha256']
   m=json.loads((folder/'manifest.json').read_bytes())
   terms[k]+=' '+m['scope']+' '+' '.join(r['title_original'] for r in read(folder/'metadata/sources.csv'))
   rows.append(dict(library=name,dataset_id=k,title=x['title'],version=m['version'],period=x['period'],domain=x['domain'],reported=x['reported'],missing=x['missing'],sha256=x['sha256'],view=path+'/tables/'+k+'.html',csv=path+'/data/'+k+'/data/observations.csv',sources=path+'/data/'+k+'/metadata/sources.csv'))
 assert len(terms)==len(rows)==143
 write(private/'TABLES.csv',rows)
 esc=html.escape
 page="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>Svod | Research library</title>
 <style>*{box-sizing:border-box}body{max-width:1200px;margin:3em auto;padding:0 4%;background:#faf9f4;color:#18393e;font:16px/1.5 system-ui}
 header{font-size:.85rem;letter-spacing:.12em;font-weight:700;color:#89341f}
 h1{font:400 clamp(2rem,5vw,3.8rem)/1.1 Georgia;margin:.45em 0}p{max-width:86ch}
 a{color:#065d5d;text-underline-offset:3px}nav,form{display:flex;gap:1rem;flex-wrap:wrap;align-items:center;margin:1.2rem 0}
 input,select,button{background:white;color:inherit;border:1px solid #59767c;padding:.6em;font:inherit;max-width:100%;border-radius:.3em}
 input{width:26em}article{display:grid;grid-template-columns:2fr 1fr .8fr;gap:.6em;padding:1em 0;border-top:1px solid #c5d3cd;overflow-wrap:anywhere}
 article[hidden]{display:none}small{display:block;color:#48636d}a:focus-visible,:focus-visible{outline:3px solid #963712;outline-offset:3px}
 @media(max-width:700px){article{grid-template-columns:1fr}body{margin:1em auto}}</style>
 <header>SVOD &nbsp; / &nbsp; <span lang=ru>СВОД</span> &nbsp; · &nbsp; PRIVATE RESEARCH</header>
 <main><h1>Soviet and modern statistics</h1>
 <p>Search 143 tables across four collections. The two Russian regional releases overlap. Choose a vintage before calculating totals. All research data remain under review.</p>
 <nav>"""+' '.join(links)+"""</nav>
 <nav><a href="WORKSPACE.R">R workspace</a><a href="TABLES.csv">Table directory</a><a href="HOWTO.md">Analysis guide</a></nav>
 <form onsubmit="return false"><input type=search aria-label="Search titles and terms" id=q placeholder="Search in English or Russian"><select id=lib aria-label="Collection"><option value="">All collections</option>"""+''.join(f'<option value="{k}">{v}</option>' for k,v in zip(folders,labels))+"""</select><button type=reset>Reset</button><output id=count aria-live=polite></output></form>"""
 for x in sorted(rows,key=lambda r:r['title'].lower()):
  k=x['dataset_id']
  page+=f"""<article data-lib="{x['library']}" data-search="{esc(terms[k]+' '+x['domain'])}"><div><strong><a href="{x['view']}">{esc(x['title'])}</a></strong><small>{k} · v{x['version']}</small></div><div>{esc(x['period'])}<small>{int(x['reported']):,} numeric · {int(x['missing']):,} missing</small></div><div><a href="{x['csv']}">CSV</a> · <a href="{x['sources']}">Sources</a><small>{x['library']}</small></div></article>"""
 page+=r"""</main><script>
 const q=document.querySelector('#q'),lib=document.querySelector('#lib');
 const items=Array.from(document.querySelectorAll('article'),a=>[a,(a.textContent+' '+a.dataset.search).toLowerCase()]);
 function filter(){let n=0;const words=q.value.trim().toLowerCase().split(/\s+/);
 for(const [a,text] of items){a.hidden=(lib.value!==''&&a.dataset.lib!==lib.value)||!words.every(t=>text.includes(t));if(!a.hidden)n++}
 document.querySelector('#count').textContent=n+' tables'}
 q.oninput=filter;lib.onchange=filter;document.querySelector('form').onreset=()=>setTimeout(filter);filter()</script></html>"""
 (private/'index.html').write_text(page,encoding='utf8')
if __name__=='__main__':build()
