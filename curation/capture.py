"""Explicit, manual acquisition for internal review. Never called by the package."""
import datetime, hashlib, json, sys
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlsplit

sources = {
    "S01": ("https://istmat.org/files/uploads/19967/sssr_1989_naselenie.pdf","pdf"),
    "S29": ("https://api.worldbank.org/v2/country/RUS;UKR;POL;EST;LVA;LTU;BLR;MDA/indicator/SP.DYN.LE00.IN?date=1990:2019&format=json&per_page=500","json")
}
def acquire(key):
    url, ext = sources[key]
    dest = Path("../svod-private/captures")
    dest.mkdir(exist_ok=True)
    with urlopen(url,timeout=25) as r:
        final=r.geturl()
        if urlsplit(final).scheme!='https' or urlsplit(final).hostname!=urlsplit(url).hostname:
            raise ValueError("Unexpected redirect")
        b=r.read(20_000_001)
        if len(b)>20_000_000 or r.status!=200:
            raise ValueError("Unexpected response")
        metadata=dict(source=key,url=url,final_url=final,
            retrieved_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            sha256=hashlib.sha256(b).hexdigest(),media_type=r.headers.get_content_type(),
            bytes=len(b),rights='Internal review only. No public permission decision.')
    if ext=="pdf" and not b.startswith(b"%PDF-"):
        raise ValueError("Expected a PDF")
    if ext=="json":
        meta,items=json.loads(b)
        if meta["pages"]!=1 or meta["total"]!=len(items) or len(items)!=240:
            raise ValueError("Recheck pagination")
        metadata.update(api=meta)
    folder=dest/(key+'-'+metadata['sha256'])
    folder.mkdir()
    (folder/('capture.'+ext)).write_bytes(b)
    (folder/'record.json').write_text(json.dumps(metadata,indent=2),encoding='utf8')
    print(key,metadata['sha256'],len(b))
if __name__=="__main__":
    acquire(sys.argv[1])
