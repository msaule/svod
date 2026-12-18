"""Static workflow audit. Does not claim execution on hosted runners."""
import re,yaml
from pathlib import Path
if not __debug__:raise RuntimeError("Enable assertions")
w=yaml.safe_load(Path(".github/workflows/client.yml").read_text(encoding='utf8'))
assert w['permissions']=={'contents':'read'} and list(w['on'])==['workflow_dispatch']
job=w['jobs']['client']
assert {tuple((i['os'],i['r'])) for i in job['strategy']['matrix']['include']}=={
 ('ubuntu-latest','release'),('ubuntu-latest','oldrel-1'),('ubuntu-latest','devel'),
 ('macos-latest','release'),('windows-latest','release'),('ubuntu-22.04','4.2.3')}
for s in job['steps']:
    if 'uses' in s:
        assert re.fullmatch(r'(actions/checkout|r-lib/actions/setup-(r|pandoc|r-dependencies))@[a-f0-9]{40}',s['uses'])
    else:
        assert s['run']=='Rscript --vanilla qa/client.R'
print("PASS local workflow structure, six configurations, pinned actions and read-only permissions. Hosted execution pending.")
