from pathlib import Path
from library_build import inventory,sha
from municipal import root
import shutil
a=root/'run_a'
assert inventory(a)==inventory(root/'run_b')
lib=root/'library'
lib.mkdir()
shutil.copytree(a,lib/'data')
assert inventory(a)==inventory(lib/'data')
start=Path('../svod-private/extended/START.R').read_text(encoding='utf8')
(lib/'START.R').write_text(start.replace('b87dd8633e802404268f6e1e27fee113fd1791ca138dd7c32254751f3770f141',sha(a/'catalog.csv')),encoding='utf8')
shutil.copyfile('qa/municipal_R.R',lib/'PANEL.R')
print(len(inventory(a)))
