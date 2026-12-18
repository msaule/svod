"""Keyboard and contrast spot checks supplement the automated audit."""
from current_library import dest
from playwright.sync_api import sync_playwright
def lum(s):
 v=[int(s[i:i+2],16)/255 for i in (0,2,4)]
 return sum(k*(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for k,c in zip((.2126,.7152,.0722),v))
page=(dest/'index.html').read_text(encoding='utf8')
for fg,bg,target in [('152f39','faf9f4',4.5),('152f39','e4efeb',4.5),('48636d','faf9f4',4.5),('93412c','faf9f4',4.5),('065d5d','faf9f4',4.5),('ffffff','154753',4.5),('766859','e4efeb',4.5),('766859','faf9f4',4.5),('759095','faf9f4',3),('9a3814','faf9f4',3)]:
 assert ('#'+fg in page or fg=='ffffff' and 'color:white' in page) and '#'+bg in page
 ratio=(max(lum(fg),lum(bg))+.05)/(min(lum(fg),lum(bg))+.05)
 print(fg,bg,round(ratio,3))
 assert ratio>=target
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge')
 p=b.new_page(offline=True,viewport={'width':640,'height':460})
 for path in ['index.html','tables/ussr_trade_partners.html','tables/rus_regions_03.html']:
  p.goto((dest/path).resolve().as_uri())
  assert p.locator('h1').count()==1
  for i in range(30):
   p.keyboard.press('Tab')
   tag,ident,outline,visible=p.evaluate("""()=>{let e=document.activeElement,r=e.getBoundingClientRect();return [e.tagName,e.id,getComputedStyle(e).outlineStyle,r.bottom>0&&r.top<innerHeight]}""")
   assert outline=='solid' and visible,(path,tag,ident,outline,visible)
   if ident=='q':
    p.keyboard.type('zznonexistentzz')
    assert p.locator('#count').inner_text().startswith('0')
    p.keyboard.press('Control+a')
    p.keyboard.press('Backspace')
   if ident in ('reset','wrap'):break
  assert ident==('reset' if path=='index.html' else 'wrap')
  print(path,'keyboard sequence',i+1)
 b.close()
