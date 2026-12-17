from linkage import rows,date,key,norm,root
from collections import defaultdict
from bisect import bisect_right
import datetime as dt, calendar, json
import numpy as np
from xgboost import XGBClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score,roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import re
# Fixed symptom vocabulary; no fitting on future narratives.
patterns=[re.compile(x,re.I) for x in [r"\b(leak|leaks|leaking|leakage)\b",r"\b(stall|stalls|stalled|stalling)\b",r"\b(fire|smoke|burning)\b",r"\b(sensor|warning light|fault code)\b",r"\b(vibration|shaking|shudder)\b",r"\b(crack|fracture|broken|breakage)\b",r"\b(overheat|overheating|overheated)\b",r"\b(loss of power|power loss|no power)\b"]]
symptoms=defaultdict(dict)
events=defaultdict(dict)
recalls=defaultdict(set)
known=defaultdict(dict)
vehicle_known=defaultdict(dict)
for p in rows("recalls.zip",29):
    d=date(p[15]); k=key(p,(2,3,4,6))
    if d and k and norm(p[10])=="V":
        recalls[k].add(d.toordinal())
        a=date(p[16]); c=p[1].strip()
        if a and c:
            t=max(d,a).toordinal()
            for m,kk in ((known,k),(vehicle_known,k[:3])):
                m[kk][c]=min(t,m[kk].get(c,t))
for p in rows("complaints.zip",51):
    d=date(p[16]); a=date(p[15]); k=key(p,(3,4,5,11)); ident=p[1].strip()
    if not d or not a or not k or not ident or norm(p[45])!="V" or norm(p[20]) in {"RC","RP"}: continue
    t=max(d,a).toordinal()
    if ident not in events[k] or t<events[k][ident]:
        events[k][ident]=t
        symptoms[k][ident]=tuple(i for i,pat in enumerate(patterns) if pat.search(p[19]))
local_sym=defaultdict(list)
global_sym=defaultdict(list)
make_sym=defaultdict(list)
for k,ids in events.items():
    for ident,t in ids.items():
        for i in symptoms[k][ident]:
            local_sym[k,i].append(t)
            global_sym[k[3],i].append(t)
            make_sym[k[0],k[3],i].append(t)
for mapping in (local_sym,global_sym,make_sym):
    for v in mapping.values(): v.sort()
peer=defaultdict(list)
make_component=defaultdict(list)
for k,ids in events.items():
    peer[k[3]].extend(ids.values())
    make_component[(k[0],k[3])].extend(ids.values())
for v in list(peer.values())+list(make_component.values()): v.sort()
known={k:sorted(v.values()) for k,v in known.items()}
vehicle_known={k:sorted(v.values()) for k,v in vehicle_known.items()}
cutoffs=[dt.date(y,m,calendar.monthrange(y,m)[1]) for y in range(2010,2026) for m in range(1,13)]
parts=[[],[],[]]
for k,ids in events.items():
    ds=sorted(ids.values()); rs=sorted(recalls.get(k,()))
    for d in cutoffs:
        t=d.toordinal(); i=bisect_right(ds,t)
        if not i: continue
        counts=[i-bisect_right(ds,t-w) for w in (30,90,180,365)]
        if not counts[-1]: continue
        end=t+180
        split=0 if d.year<=2018 else 1 if d.year<=2020 else 2
        if split<2 and end>=dt.date(2019 if split==0 else 2021,1,1).toordinal(): continue
        j=bisect_right(rs,t)
        label=int(j<len(rs) and rs[j]<=end)
        # Peer counts use only complaint dates at or before cutoff.
        def recent(v,w): return bisect_right(v,t)-bisect_right(v,t-w)
        other=[recent(peer[k[3]],w)-recent(make_component[(k[0],k[3])],w) for w in (30,90,365)]
        local=[recent(local_sym.get((k,h),()),90) for h in range(len(patterns))]
        semantic=[(recent(global_sym.get((k[3],h),()),90)-recent(make_sym.get((k[0],k[3],h),()),90)) if local[h] else 0 for h in range(len(patterns))]
        kd=known.get(k,()); vd=vehicle_known.get(k[:3],())
        graph=[bisect_right(kd,t),bisect_right(vd,t),recent(kd,365),recent(vd,365)]
        parts[split].append((counts+[counts[0]-(counts[1]-counts[0])/2,d.year-int(k[2])]+other+local+semantic+graph,label))
def unpack(p):
    return np.asarray([x for x,y in p],dtype=np.float32),np.asarray([y for x,y in p])
tr,va,te=[unpack(p) for p in parts]
report={"features":["count30","count90","count180","count365","growth","age","other_make_component30","other_make_component90","other_make_component365"]+["local_symptom_"+str(i) for i in range(8)]+["peer_symptom_"+str(i) for i in range(8)]+["prior_component_campaigns","prior_vehicle_campaigns","recent_component_campaigns","recent_vehicle_campaigns"],"status":"exploratory; linkage manual audit pending; retrospective archive revisions possible","splits":[{"n":len(y),"positive":int(y.sum())} for x,y in (tr,va,te)],"models":{}}
models={n:make_pipeline(StandardScaler(),LogisticRegression(max_iter=300)) for n in ("local","graph","graph_local_symptoms","integrated")}
for name,model in models.items():
    cols={"local":list(range(6)),"graph":list(range(6))+list(range(25,29)),"graph_local_symptoms":list(range(6))+list(range(9,17))+list(range(25,29)),"integrated":list(range(6))+list(range(9,29))}[name]
    if model is not None: model.fit(tr[0][:,cols],tr[1])
    result={}
    for label,(x,y) in (("validation",va),("test",te)):
        score=x[:,1] if model is None else model.predict_proba(x[:,cols])[:,1]
        result[label]={"ap":float(average_precision_score(y,score)),"auc":float(roc_auc_score(y,score))}
    report["models"][name]=result
(root/"integrated.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
