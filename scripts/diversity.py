from linkage import rows,date,key,norm,root
from collections import defaultdict
from bisect import bisect_right
import datetime as dt, calendar, json
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score,roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
events=defaultdict(dict)
recalls=defaultdict(set)
campaigns=defaultdict(set)
known=defaultdict(set)
vehicle_known=defaultdict(set)
for p in rows("recalls.zip",29):
    d=date(p[15]); k=key(p,(2,3,4,6))
    if d and k and norm(p[10])=="V":
        recalls[k].add(d.toordinal())
        if p[1].strip(): campaigns[k].add((d.toordinal(),p[1].strip()))
        a=date(p[16])
        if a and p[1].strip():
            entry=(max(d,a).toordinal(),p[1].strip())
            known[k].add(entry)
            vehicle_known[k[:3]].add(entry)
for p in rows("complaints.zip",51):
    d=date(p[16]); a=date(p[15]); k=key(p,(3,4,5,11)); ident=p[1].strip()
    if not d or not a or not k or not ident or norm(p[45])!="V" or norm(p[20]) in {"RC","RP"}: continue
    t=max(d,a).toordinal()
    events[k][ident]=min(t,events[k].get(ident,t))
known={k:sorted(t for t,c in v) for k,v in known.items()}
vehicle_known={k:sorted(t for t,c in v) for k,v in vehicle_known.items()}
cutoffs=[dt.date(y,m,calendar.monthrange(y,m)[1]) for y in range(2010,2026) for m in range(1,13)]
parts=[[],[],[]]
months=[[],[],[]]
evidence=[]
keys=[]
first=[[],[],[]]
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
        kd=known.get(k,()); vd=vehicle_known.get(k[:3],())
        ki=bisect_right(kd,t); vi=bisect_right(vd,t)
        graph=[ki,vi,ki-bisect_right(kd,t-365),vi-bisect_right(vd,t-365)]
        if split==2:
            keys.append(k[:3])
            evidence.append([(c,r-t) for r,c in campaigns.get(k,()) if t<r<=end] if label else [])
        months[split].append(d.year*100+d.month)
        first[split].append(j==0)
        parts[split].append((counts+[counts[0]-(counts[1]-counts[0])/2,d.year-int(k[2])]+graph,label))
def unpack(p):
    return np.asarray([x for x,y in p],dtype=np.float32),np.asarray([y for x,y in p])
tr,va,te=[unpack(p) for p in parts]
report={"status":"exploratory test-only diversity policy; validation uses original ranking; linkage manual audit pending; retrospective archive revisions possible","splits":[{"n":len(y),"positive":int(y.sum())} for x,y in (tr,va,te)],"models":{}}
models={"history_only":make_pipeline(StandardScaler(),LogisticRegression(max_iter=300)),"graph_logistic":make_pipeline(StandardScaler(),LogisticRegression(max_iter=300)),"graph_boosting":HistGradientBoostingClassifier(max_iter=100,random_state=42),"count_90d":None,"logistic":make_pipeline(StandardScaler(),LogisticRegression(max_iter=300)),"hist_gradient_boosting":HistGradientBoostingClassifier(max_iter=100,random_state=42)}
for name,model in models.items():
    cols=list(range(6,10)) if name=='history_only' else list(range(10 if name.startswith('graph_') else 6))
    if model is not None: model.fit(tr[0][:,cols],tr[1])
    result={}
    for label,(x,y) in (("validation",va),("test",te)):
        score=x[:,1] if model is None else model.predict_proba(x[:,cols])[:,1]
        idx=1 if label=="validation" else 2
        m=np.asarray(months[idx]); mask=np.asarray(first[idx],dtype=bool)
        result[label]={"ap":float(average_precision_score(y,score)),"auc":float(roc_auc_score(y,score)),"first_event":{"n":int(mask.sum()),"positive":int(y[mask].sum()),"ap":float(average_precision_score(y[mask],score[mask]))},"monthly_budget":{}}
        for budget in (100,500,1000):
            detected={}
            eligible={c for row in evidence for c,days in row} if idx==2 else set()
            hits=total=0
            for month in np.unique(m):
                ix=np.flatnonzero(m==month)
                ranked=ix[np.argsort(-score[ix],kind="stable")]
                if idx==2:
                    used=set(); selected=[]
                    for i in ranked:
                        if keys[i] in used: continue
                        used.add(keys[i]); selected.append(i)
                        if len(selected)==budget: break
                    chosen=np.asarray(selected,dtype=int)
                else: chosen=ranked[:budget]
                hits+=int(y[chosen].sum()); total+=len(chosen)
                if idx==2:
                    for i in chosen:
                        for c,days in evidence[i]: detected[c]=max(days,detected.get(c,0))
            result[label]["monthly_budget"][str(budget)]={"alerts":total,"positive_alerts":hits,"precision":hits/total,"row_recall":hits/int(y.sum())}
            if idx==2:
                result[label]["monthly_budget"][str(budget)].update({"eligible_campaigns":len(eligible),"detected_campaigns":len(detected),"campaign_coverage":len(detected)/max(1,len(eligible)),"median_earliest_lead_days":float(np.median(list(detected.values()))) if detected else None})
    report["models"][name]=result
(root/"diversity.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
