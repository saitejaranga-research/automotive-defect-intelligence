import collections as c
import datetime as dt
import json, pathlib, zipfile, re
from bisect import bisect_right
root=pathlib.Path("data/raw")
def rows(name,width):
    with zipfile.ZipFile(root/name) as z:
        with z.open(z.namelist()[0]) as f:
            for line in f:
                p=line.decode("latin-1").rstrip("\r\n").split("\t")
                if len(p)==width: yield p
def date(s):
    try: return dt.datetime.strptime(s.strip(),"%Y%m%d").date()
    except ValueError: return None
def norm(s): return re.sub(r"\s+"," ",s.strip().upper())
def key(p,ix):
    a,b,y,component=(norm(p[i]) for i in ix)
    if not a or not b or not component or not y.isdigit() or not 1900<=int(y)<=2035: return None
    return a,b,y,component.split(":")[0].strip()
recalls=c.defaultdict(set); campaigns=set(); ryears=c.Counter(); types=c.Counter()
for p in rows("recalls.zip",29):
    types[norm(p[10])]+=1
    d=date(p[15]); k=key(p,(2,3,4,6))
    if d and k and norm(p[10])=="V" and p[1].strip():
        recalls[k].add((d,p[1].strip())); campaigns.add(p[1].strip()); ryears[d.year]+=1
dates={k:sorted({d for d,_ in v}) for k,v in recalls.items()}
counts=c.Counter(); yearly=c.defaultdict(c.Counter); seen=set()
for p in rows("complaints.zip",51):
    d=date(p[16]); added=date(p[15]); k=key(p,(3,4,5,11))
    counts["raw_rows"]+=1
    if not d or not added or not k or norm(p[45])!="V" or not p[1].strip(): continue
    available=max(d,added)
    if not 2010<=available.year<=2025: continue
    identity=(p[1].strip(),k,available)
    if identity in seen: continue
    seen.add(identity)
    counts["eligible_unique_complaint_key_date"]+=1
    y=yearly[available.year]; y["eligible"]+=1
    if k in dates:
        y["ever_matching_key"]+=1
        ds=dates[k]; i=bisect_right(ds,available)
        if i<len(ds) and (ds[i]-available).days<=180: y["future_recall_180d"]+=1
report={"method":"exact normalized make/model/year and component prefix; retrospective feasibility only; ever-match is not a model feature","counts":dict(counts),"recall_keys":len(recalls),"unique_campaigns":len(campaigns),"recall_types":dict(types),"recall_rows_by_year":dict(ryears),"complaints_by_year":{str(k):dict(v) for k,v in sorted(yearly.items())}}
(root/"linkage.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
