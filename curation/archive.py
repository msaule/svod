"""Check the local source artifact without unpacking it into the checkout."""
from pathlib import Path
from hashlib import sha256
import tarfile
if not __debug__:
    raise RuntimeError('Assertions required')
p = Path("svod_0.1.2.tar.gz")
assert p.stat().st_size < 2*1024**2
fixture = Path('release-staging/verified_a')
expected = {str(x.relative_to(fixture).as_posix()):x.read_bytes()
            for x in fixture.rglob('*') if x.is_file()}
assert sum(map(len,expected.values())) < 500*1024
seen = {}
with tarfile.open(p) as t:
    for member in t:
        name = member.name
        assert member.isdir() or member.isfile()
        if member.isdir():
            continue
        assert name.startswith('svod/') and '..' not in name
        assert name.split('/')[1] in {'DESCRIPTION','NAMESPACE','LICENSE','R','tests','man','inst','vignettes','build'}
        data = t.extractfile(member).read()
        assert not any(k in data for k in (b'svod-private', b'soviet_population.csv', b'147400',b'C:/Users/',b'C:\\Users\\'))
        prefix = 'svod/inst/extdata/example/'
        if name.startswith(prefix):
            seen[name[len(prefix):]] = data
        print(name,len(data))
assert seen == expected
print('SHA256',sha256(p.read_bytes()).hexdigest(),p.stat().st_size,'bytes')
print('Fixture matches all',len(seen),'files')
