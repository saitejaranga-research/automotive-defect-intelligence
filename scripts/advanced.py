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
events=defaultdict(dict)
recalls=defaultdict(set)
for p in rows("recalls.zip",29):
    d=date(p[15]); k=key(p,(2,3,4,6))
    if d and k and norm(p[10])=="V": recalls[k].add(d.toordinal())
for p in rows("complaints.zip",51):
    d=date(p[16]); a=date(p[15]); k=key(p,(3,4,5,11)); ident=p[1].strip()
    if not d or not a or not k or not ident or norm(p[45])!="V" or norm(p[20]) in {"RC","RP"}: continue
    t=max(d,a).toordinal()
    events[k][ident]=min(t,events[k].get(ident,t))
peer=defaultdict(list)
make_component=defaultdict(list)
for k,ids in events.items():
    peer[k[3]].extend(ids.values())
    make_component[(k[0],k[3])].extend(ids.values())
for v in list(peer.values())+list(make_component.values()): v.sort()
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
        parts[split].append((counts+[counts[0]-(counts[1]-counts[0])/2,d.year-int(k[2])]+other,label))
def unpack(p):
    return np.asarray([x for x,y in p],dtype=np.float32),np.asarray([y for x,y in p])
tr,va,te=[unpack(p) for p in parts]
report={"features":["count30","count90","count180","count365","growth","age","other_make_component30","other_make_component90","other_make_component365"],"status":"exploratory; linkage manual audit pending; retrospective archive revisions possible","splits":[{"n":len(y),"positive":int(y.sum())} for x,y in (tr,va,te)],"models":{}}
models={"count_90d":None,"xgb_local":XGBClassifier(n_estimators=100,max_depth=5,learning_rate=.1,n_jobs=2,random_state=42,tree_method="hist"),"xgb_peer":XGBClassifier(n_estimators=100,max_depth=5,learning_rate=.1,n_jobs=2,random_state=42,tree_method="hist"),"logistic":make_pipeline(StandardScaler(),LogisticRegression(max_iter=300)),"hist_gradient_boosting":HistGradientBoostingClassifier(max_iter=100,random_state=42)}
for name,model in models.items():
    width=9 if name=="xgb_peer" else 6
    if model is not None: model.fit(tr[0][:,:width],tr[1])
    result={}
    for label,(x,y) in (("validation",va),("test",te)):
        score=x[:,1] if model is None else model.predict_proba(x[:,:width])[:,1]
        result[label]={"ap":float(average_precision_score(y,score)),"auc":float(roc_auc_score(y,score))}
    report["models"][name]=result
(root/"advanced.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
