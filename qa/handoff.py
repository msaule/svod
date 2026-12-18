"""Create and restore-test a local engineering bundle with an explicit file allowlist.
Never include the sibling research directory, private correspondence or raw input files.
"""
from pathlib import Path
import hashlib, json, zipfile, tempfile, re
from bs4 import BeautifulSoup
from urllib.parse import unquote,urlsplit
if not __debug__:raise RuntimeError('Enable assertions')
out=Path('release-staging/handoff')
out.mkdir(exist_ok=True,parents=True)
package=Path('svod_0.1.2.tar.gz')
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
assert sha(package.read_bytes())=='cc42fc88d141f1d4a95cfe8d807253d073d6e2f78b7df5dd0814de6f7a3ab8f8'
paths=[package,Path('README.md'),Path('PROGRESS.md'),Path('OPERATIONS.md'),Path('.gitignore'),Path('.gitattributes')]
for folder in ['.github','catalog','curation','decisions','docs-src','fixtures','pkg','qa','schemas']:
    paths.extend(f for f in Path(folder).rglob('*') if f.is_file() and '__pycache__' not in f.parts)
records=['release-gate','verified','site-check','axe','reading','matrix','replication','independent-reader','reconcile','archive','catalog']
paths.extend(Path('records')/(key+'.txt') for key in records)
paths=sorted(paths,key=lambda p:p.as_posix())
assert len(set(paths))==len(paths)
files={}
for f in paths:
    assert not f.is_symlink() and f.resolve().is_relative_to(Path.cwd()) and f.suffix not in {'.pyc','.pem','.key','.exe','.dll','.rds'}
    name=f.as_posix()
    assert f.name not in {'capture.pdf','capture.json','rights.json','decisions.json','soviet_population.csv','life_expectancy.csv','page36.csv','lookup_private.csv'}
    raw=f.read_bytes()
    if name=='README.md':
        raw=re.sub(rb'\[([^\]]+)\]\(\.\./([^)]+)\)',rb'\1 (workspace only, `../\2`)',raw)
    if re.search(rb'[A-Za-z]:[\\/]Users[\\/][A-Za-z0-9_. -]+[\\/]',raw,re.I):
        raise ValueError('Local path in '+name)
    files[name]=raw
files['CONTENTS.sha256']=''.join(sha(b)+'  '+k+'\n' for k,b in files.items()).encode()
def write(name):
    with zipfile.ZipFile(name,'w') as archive:
        for k,b in files.items():
            entry=zipfile.ZipInfo('svod-project/'+k)
            archive.writestr(entry,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
dest=out/'svod-local-0.1.2.zip'
write(dest)
with tempfile.TemporaryDirectory(prefix='svod-restore-') as td:
    repeat=Path(td)/'repeat.zip'
    write(repeat)
    assert repeat.read_bytes()==dest.read_bytes()
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None
        z.extractall(td)
    root=Path(td)/'svod-project'
    for k,b in files.items():assert (root/k).read_bytes()==b
    for link in re.findall(r'\]\(([^)]+)\)',(root/'README.md').read_text(encoding='utf8')):
        if not urlsplit(link).scheme:assert (root/link).is_file(),link
    site=root/'docs-src/site'
    pages=list(site.rglob('*.html'))
    assert len(pages)>=15
    for page in pages:
        for tag in BeautifulSoup(page.read_bytes(),'html.parser').select('a[href],script[src],link[rel=stylesheet]'):
            url=urlsplit(tag.get('href',tag.get('src','')))
            if not url.scheme and url.path:
                target=(page.parent/unquote(url.path)).resolve()
                assert target.is_relative_to(site) and target.is_file(),target
pin=sha(dest.read_bytes())
dest.with_suffix('.sha256').write_text(pin+'  '+dest.name+'\n',encoding='ascii')
print('Local handoff restored and verified',len(files),'files and',len(pages),'HTML documents')
print('SHA256',pin)
print('Private research and machine-specific logs excluded. Keep this engineering bundle local.')
