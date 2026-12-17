from linkage import rows,date,key,norm,root
from collections import Counter
import datetime as dt,json
cutoff=dt.date(2018,6,30)
edges=Counter()
seen=set()
for p in rows("complaints.zip",51):
    k=key(p,(3,4,5,11)); d=date(p[16]); a=date(p[15]); ident=p[1].strip()
    if not k or not d or not a or not ident or max(d,a)>cutoff or norm(p[45])!="V" or norm(p[20]) in {"RC","RP"}: continue
    if (ident,k) in seen: continue
    seen.add((ident,k))
    make,model,year,component=k
    vehicle=("vehicle",make,model,year)
    edges[(("make",make),vehicle,"has_vehicle")]+=1
    edges[(vehicle,("component",component),"reported_component")]+=1
for p in rows("recalls.zip",29):
    k=key(p,(2,3,4,6)); d=date(p[15]); a=date(p[16])
    if not k or not d or not a or max(d,a)>cutoff or norm(p[10])!="V" or not p[1].strip(): continue
    make,model,year,component=k
    campaign=("campaign",p[1].strip())
    edges[(("vehicle",make,model,year),campaign,"historical_recall")]+=1
    edges[(campaign,("component",component),"recall_component")]+=1
nodes={n for a,b,r in edges for n in (a,b)}
report={"cutoff":str(cutoff),"node_count":len(nodes),"edge_count":len(edges),"node_types":dict(Counter(n[0] for n in nodes)),"edge_types":dict(Counter(r for a,b,r in edges)),"status":"aggregate retrospective graph prototype; no predictive graph evaluation"}
(root/"graph_summary.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
