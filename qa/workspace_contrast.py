"""Sample rendered text and focus outlines in the private workspace offline."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import re
if not __debug__:raise RuntimeError('Assertions required')
root=Path('../svod-private').resolve()
def lum(rgb):
    assert rgb.startswith('rgb('),rgb
    xs=[int(n)/255 for n in re.findall(r'\d+',rgb)]
    assert len(xs)==3
    return sum(w*(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4)
               for x,w in zip(xs,[.2126,.7152,.0722]))
def ratio(pair):
    a,b=sorted(map(lum,pair))
    return (b+.05)/(a+.05)
js="""() => {
 const bg=e=>{
   for(;e;e=e.parentElement){
     const s=getComputedStyle(e);
     if(s.backgroundImage!=='none'||s.opacity!='1')throw Error(e.outerHTML.slice(0,60));
     if(s.backgroundColor!=='rgba(0, 0, 0, 0)')return s.backgroundColor;
   }
   return 'rgb(255, 255, 255)';
 };
 const pairs=new Map();
 for(const e of document.body.querySelectorAll('*')){
   if(e.matches(':disabled')||!e.getClientRects().length) continue;
   if(!e.matches('select,input,button')&&![...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()))continue;
   const pair=[getComputedStyle(e).color,bg(e)];
   pairs.set(pair.join('|'),pair);
 }
 return [...pairs.values()];
}"""
with sync_playwright() as app:
    b=app.chromium.launch(channel='msedge')
    p=b.new_page(offline=True)
    for f in [root/'index.html',*sorted((root/'yearbooks/library').rglob('*.html'))]:
        for width in (320,1280):
            p.set_viewport_size(dict(width=width,height=760))
            p.goto(f.as_uri())
            pairs=p.evaluate(js)
            assert len(pairs)>=3
            for pair in pairs: assert ratio(pair)>=4.5,(f,pair,ratio(pair))
            for i in range(30):
                p.keyboard.press('Tab')
                ident,outline,fg,bg=p.evaluate("""()=>{const e=document.activeElement,s=getComputedStyle(e);
                return [e.id,s.outlineStyle,s.outlineColor,getComputedStyle(document.body).backgroundColor]}""")
                assert outline=='solid' and ratio([fg,bg])>=3,(f,ident,outline,fg,bg)
                if ident=='q':break
            assert ident=='q'
            p.keyboard.type('zzabsentzz')
            assert p.locator('#count').inner_text().startswith('0')
            print(f.relative_to(root),width,len(pairs),'pairs, minimum',round(min(map(ratio,pairs)),2),'search reached in',i+1,'tabs')
    b.close()


