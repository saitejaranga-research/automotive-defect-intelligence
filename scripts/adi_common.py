"""Pure data helpers; matching rules intentionally mirror scripts/freeze.py."""
import datetime as dt
import hashlib
import json
import pathlib
import re
import zipfile

def sha256(path):
    h=hashlib.sha256()
    with pathlib.Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def rows(path,width):
    with zipfile.ZipFile(path) as z:
        with z.open(z.namelist()[0]) as f:
            for line in f:
                p=line.decode("latin-1").rstrip("\r\n").split("\t")
                if len(p)!=width: raise ValueError(f"Schema change: expected {width} columns, found {len(p)} in {path.name}")
                yield p

def date(s):
    try:return dt.datetime.strptime(s.strip(),"%Y%m%d").date()
    except ValueError:return None

def norm(s):return re.sub(r"\s+"," ",s.strip().upper())

def key(p,ix):
    a,b,y,c=(norm(p[i]) for i in ix)
    if not a or not b or not c or not y.isdigit() or not 1900<=int(y)<=2035:return None
    return a,b,y,c.split(":")[0].strip()

def verified_manifest(root,names=("complaints.zip","recalls.zip")):
    manifest=json.loads((root/"manifest.json").read_text())
    for name in names:
        entry=manifest[name]
        if entry["sha256"]!=sha256(root/name):raise ValueError(f"Manifest hash mismatch: {name}")
        stamp=dt.datetime.fromisoformat(entry["retrieved_utc"])
        if stamp.tzinfo is None:raise ValueError("Missing retrieval timezone")
    return {name:manifest[name] for name in names}
