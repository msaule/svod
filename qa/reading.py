"""Supplement axe with contrast calculations for unclassified text and a scaled layout test."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os

def luminance(rgb):
    x=[n/255 for n in rgb[:3]]
    return sum(w*(v/12.92 if v<=0.04045 else ((v+.055)/1.055)**2.4)
               for w,v in zip([.2126,.7152,.0722],x))
def contrast(fg,bg):
    a,b=sorted([luminance(fg),luminance(bg)])
    return (b+.05)/(a+.05)

if not __debug__:raise RuntimeError('Enable assertions')
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel=os.getenv('SVOD_BROWSER','msedge'))
    t=browser.new_page(offline=True)
    unresolved=[]
    for f in sorted(Path('docs-src/site').rglob('*.html')):
        t.goto(f.resolve().as_uri())
        t.add_script_tag(path=os.environ['SVOD_AXE'])
        for width,zoom in [(320,1),(1280,2),(1280,1)]:
            t.set_viewport_size({'width':width,'height':800})
            t.evaluate("zoom => document.body.style.zoom=String(zoom)",zoom)
            assert t.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),(f,width,zoom)
            if zoom!=1:continue
            entries=t.evaluate("""async()=>{
             const result=await axe.run(document,{runOnly:['color-contrast']});
             const channels=x=>x.match(/[0-9.]+/g).map(Number)
             return result.incomplete.flatMap(v=>v.nodes.map(n=>{
               let el=document.querySelector(n.target[0]),parent=el,bg,solid=true
               while(parent){
                 const s=getComputedStyle(parent)
                 if(s.backgroundImage!=='none'||s.opacity!=='1')solid=false
                 bg=channels(s.backgroundColor)
                 if(bg.length===3||bg[3]===1)break
                 if(bg[3]!==0)solid=false
                 parent=parent.parentElement
               }
               return [n.target[0],channels(getComputedStyle(el).color),bg,solid&&!!parent]
             }))
            }""")
            for selector,fg,bg,solid in entries:
                if len(fg)==4:
                    fg=[f*fg[3]+b*(1-fg[3]) for f,b in zip(fg[:3],bg[:3])]
                ratio=contrast(fg,bg)
                print(f.name,width,selector,fg,bg,round(ratio,2),solid)
                if not solid or ratio<4.5 or len(fg)!=3:unresolved.append((f.name,selector))
    browser.close()
print('Pending visual checks',unresolved)
assert not unresolved
print('PASS body zoom 200 percent at 1280, 320px reflow and supplemental text contrast')

