from regions_next import root,raw,sha,check,Path
from library_build import read,write,inventory
import shutil
src=root/'run_a'
dest=root/'library'
if __name__=='__main__':
 dest.mkdir()
 shutil.copytree(src,dest/'data')
 assert inventory(src)==inventory(dest/'data')
 template=(root.parent/'extended/START.R').read_text(encoding='utf8')
 stub=template.replace('b87dd8633e802404268f6e1e27fee113fd1791ca138dd7c32254751f3770f141',sha(src/'catalog.csv'))
 stub+="""
local({
 con <- file(file.path(svod_root,"measures.csv"),"rb")
 on.exit(close(con))
 stopifnot(paste0(openssl::sha256(con), collapse="")=="PIN")
})
measures <- read.csv(file.path(svod_root,"measures.csv"),fileEncoding="UTF-8",colClasses=c(indicator="character"))
""".replace('PIN',sha(src/'measures.csv'))
 (dest/'START.R').write_text(stub,encoding='utf8')
 shutil.copyfile('qa/regional_latest.R',dest/'LATEST.R')
 shutil.copyfile('qa/regions_notes.md',dest/'REVIEW.md')
 pending=[]
 for x in read(src/'catalog.csv'):
  for asset in ['source material','data','translated labels','metadata']:
   pending.append(dict(dataset_id=x['dataset_id'],release_pin=x['sha256'],edition_id='TOCHNO_20260313',asset=asset,redistribution='unresolved',public_archive='unresolved',cran='unresolved',reviewer='',decision_date=''))
 write(dest/'rights_review.csv',pending)
 print(sha(src/'catalog.csv'),len(pending))
