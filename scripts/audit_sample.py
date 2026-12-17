from linkage import rows,date,key,norm,root
from collections import defaultdict
from bisect import bisect_right
import random,json
rng=random.Random(42)
recalls=defaultdict(list)
for p in rows("recalls.zip",29):
    k=key(p,(2,3,4,6)); d=date(p[15])
    if k and d and norm(p[10])=="V": recalls[k].append((d,p[1].strip()))
for v in recalls.values(): v.sort()
samples=defaultdict(list); counts=defaultdict(int); seen=set()
for p in rows("complaints.zip",51):
    k=key(p,(3,4,5,11)); d=date(p[16]); a=date(p[15]); ident=p[1].strip()
    if not k or not d or not a or not ident or norm(p[45])!="V" or norm(p[20]) in {"RC","RP"}: continue
    t=max(d,a)
    if not 2010<=t.year<=2025: continue
    uid=(ident,k)
    if uid in seen: continue
    seen.add(uid)
    v=recalls.get(k,[])
    i=bisect_right(v,(t,chr(0x10ffff)))
    candidate=v[i] if i<len(v) and (v[i][0]-t).days<=180 else None
    period="train" if t.year<=2018 else "validation" if t.year<=2020 else "test"
    stratum=period+("_matched" if candidate else "_unmatched")
    counts[stratum]+=1
    item={"odi_reference":ident,"vehicle_key":k,"available_date":str(t),"candidate_campaign":candidate[1] if candidate else None,"candidate_date":str(candidate[0]) if candidate else None,"reviewer_1":None,"reviewer_2":None,"adjudication":None}
    pool=samples[stratum]
    if len(pool)<50: pool.append(item)
    else:
        j=rng.randrange(counts[stratum])
        if j<50: pool[j]=item
(root/"audit_sample.json").write_text(json.dumps({"seed":42,"population":dict(counts),"samples":dict(samples),"status":"unreviewed; identifiers are public source references, keep sample local to reviewers"},indent=2))
print(json.dumps({"population":dict(counts),"sample_sizes":{k:len(v) for k,v in samples.items()}},indent=2))
