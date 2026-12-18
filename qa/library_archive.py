from library_build import dest,inventory,private,sha,read
import tempfile,zipfile,re
from pathlib import Path
root=dest.resolve()
for page in [root/'index.html',*sorted((root/'tables').glob('*.html'))]:
 h=page.read_text(encoding='utf8').split('<script>',1)[0]
 for url in re.findall('href="([^"]+)"',h):
  f=(page.parent/url).resolve()
  assert f.is_relative_to(root) and f.is_file(),f
files=inventory(root)
assert len([f for f in files if f.name=='manifest.json'])==82
assert len([f for f in files if f.suffix=='.html'])==83
assert all(f.suffix in ('.html','.R','.json','.csv','.bib','.txt','.sha256','.md') for f in files)
z=private/'svod-library-private.zip'
with zipfile.ZipFile(z,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as archive:
 for f in sorted(files):archive.write(root/f,Path('library')/f)
with tempfile.TemporaryDirectory(dir=private) as tmp,zipfile.ZipFile(z) as archive:
 archive.extractall(tmp)
 assert inventory(Path(tmp)/'library')==files
print('restored',len(files),'files',z.stat().st_size,'bytes',sha(z))
