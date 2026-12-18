"""Apply local navigation and accessible code scrolling after pkgdown builds."""
from pathlib import Path
import os, re
root=Path('docs-src/site')
style="""<style id="svod-local">
pre:focus-visible, a:focus-visible {outline: 3px solid #b33c1b;outline-offset:2px}
html:not([data-bs-theme=dark]) aside a {color:#08534e!important;text-decoration:underline}
html[data-bs-theme=dark] aside a {color:#92eadc!important}
.svod-path {font-size:1rem;padding:.75rem 0;display:flex;flex-wrap:wrap;gap:1rem}
pre{max-width:100%}
main, aside {min-width:0;overflow-wrap:anywhere}
</style>"""
for page in (root/'reference').rglob('*.html'):
    s=page.read_text(encoding='utf8')
    if 'id="svod-local"' in s:continue
    rel=os.path.relpath(root,page.parent).replace(os.sep,'/')
    nav=f'<nav class="svod-path" aria-label="Local archive"><a href="{rel}/index.html">Data catalog</a><a href="{rel}/reference/reference/index.html">Functions</a><a href="{rel}/reference/articles/population.html">Lesson</a></nav>'
    s=s.replace('</head>',style+'</head>')
    s=re.sub(r'<pre(?=[ >])(?![^>]*tabindex=)', '<pre tabindex="0"',s)
    s=re.sub(r'(<main[^>]*>)',lambda m:m[0]+nav,s,count=1)
    page.write_text(s,encoding='utf8',newline='\n')
