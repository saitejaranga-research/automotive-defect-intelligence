"""Export historical replay data and exact frozen logistic pipeline parameters.

No make/model/component-level record identifiers, narratives, VINs, individual
complaint rows, campaign identifiers, live predictions or prospective data.
Refuse revised source archives unless the explicit revision mode is selected.
A revised replay is reported separately, never as an exact run-13 reproduction.
"""
import argparse, calendar, collections, datetime as dt, json, pathlib, random, zipfile
from bisect import bisect_right
import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score
from adi_common import rows,date,key,norm,sha256,verified_manifest
from prospective import ARCHIVE,ARCHIVE_HASH,FEATURES,MODELS,load_models

SEED=20261218
PER_MONTH=500
YEARS=range(2021,2026)
LABELS={"graph_logistic":"Graph logistic","logistic":"Complaint logistic","history_only":"Recall history only"}

def historical(raw, frozen, allow_revised=False):
    source=verified_manifest(raw)
    exact=all(source[n]["sha256"]==frozen[n]["sha256"] for n in ("complaints.zip","recalls.zip"))
    if not exact and not allow_revised:raise ValueError("Historical source archive changed; use explicit revised-snapshot mode only if disclosed")
    recalls=collections.defaultdict(set);known=collections.defaultdict(set);vehicle=collections.defaultdict(set)
    for p in rows(raw/"recalls.zip",29):
        d=date(p[15]);k=key(p,(2,3,4,6))
        if d and k and norm(p[10])=="V":
            recalls[k].add(d.toordinal())
            a=date(p[16]);c=p[1].strip()
            if a and c:
                entry=(max(d,a).toordinal(),c)
                known[k].add(entry);vehicle[k[:3]].add(entry)
    events=collections.defaultdict(dict)
    for p in rows(raw/"complaints.zip",51):
        d=date(p[16]);a=date(p[15]);k=key(p,(3,4,5,11));ident=p[1].strip()
        if not d or not a or not k or not ident or norm(p[45])!="V" or norm(p[20]) in {"RC","RP"}:continue
        t=max(d,a).toordinal();events[k][ident]=min(t,events[k].get(ident,t))
    known={k:sorted(t for t,c in v) for k,v in known.items()}
    vehicle={k:sorted(t for t,c in v) for k,v in vehicle.items()}
    dates=[dt.date(y,m,calendar.monthrange(y,m)[1]) for y in YEARS for m in range(1,13)]
    cuts=[(d,d.toordinal(),d.year*100+d.month) for d in dates]
    pop={month:[0,0] for d,t,month in cuts}
    samples={month:[] for month in pop}
    randomizers={month:random.Random(SEED+month) for month in pop}
    category_counts=collections.defaultdict(lambda:[0,0])
    # Same source order, cutoff, complaint deduplication and features as freeze.py.
    for k,ids in events.items():
        ds=sorted(ids.values());rs=sorted(recalls.get(k,()))
        kd=known.get(k,());vd=vehicle.get(k[:3],())
        for d,t,month in cuts:
            i=bisect_right(ds,t)
            if not i:continue
            counts=[i-bisect_right(ds,t-w) for w in (30,90,180,365)]
            if not counts[-1]:continue
            j=bisect_right(rs,t);y=int(j<len(rs) and rs[j]<=t+180)
            ki=bisect_right(kd,t);vi=bisect_right(vd,t)
            pop[month][0]+=1;pop[month][1]+=y
            cat=category_counts[d.year,k[3]];cat[0]+=1;cat[1]+=y
            n=pop[month][0];res=samples[month]
            slot=n-1 if n<=PER_MONTH else randomizers[month].randrange(n)
            if slot>=PER_MONTH:continue
            x=counts+[counts[0]-(counts[1]-counts[0])/2,d.year-int(k[2]),ki,vi,
                      ki-bisect_right(kd,t-365),vi-bisect_right(vd,t-365)]
            item=[month,*x,y]
            if n<=PER_MONTH:res.append(item)
            else:res[slot]=item
    # Only broad component-level yearly aggregate counts, no linked identifiers.
    totals=collections.Counter()
    for (year,cat),v in category_counts.items():totals[cat]+=v[0]
    top=[c for c,n in totals.most_common(12)]
    grouped=collections.defaultdict(lambda:[0,0])
    for (year,cat),v in category_counts.items():
        g=grouped[year,cat if cat in top else "Other components"];g[0]+=v[0];g[1]+=v[1]
    return pop,samples,[{"year":year,"component":cat,"observations":v[0],"positive":v[1]} for (year,cat),v in sorted(grouped.items())],source,exact

def main():
    p=argparse.ArgumentParser();p.add_argument("--raw",type=pathlib.Path,default=pathlib.Path("data/raw"));p.add_argument("--out",type=pathlib.Path,default=pathlib.Path("outputs/lab"))
    p.add_argument("--allow-revised-archive",action="store_true")
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    if sha256(ARCHIVE)!=ARCHIVE_HASH:raise ValueError("Frozen archive mismatch")
    with zipfile.ZipFile(ARCHIVE) as z:
        frozen=json.loads(z.read("manifest.json"));report=json.loads(z.read("freeze.json"))
    pop,samples,categories,source,exact=historical(a.raw,frozen,a.allow_revised_archive)
    hist=report["splits"][2]
    population=sum(v[0] for v in pop.values());population_positive=sum(v[1] for v in pop.values())
    if exact:
        assert population==hist["n"],"Historical reconstruction observation count mismatch"
        assert population_positive==hist["positive"],"Historical reconstruction target count mismatch"
    models=load_models();params={}
    for name,model in models.items():
        scaler,reg=model.steps[0][1],model.steps[1][1]
        if list(reg.classes_)!=[0,1]:raise ValueError("Unexpected class order")
        params[name]={"label":LABELS[name],"columns":MODELS[name],"mean":scaler.mean_.tolist(),"scale":scaler.scale_.tolist(),"coef":reg.coef_[0].tolist(),"intercept":float(reg.intercept_[0]),"joblib_sha256":report["frozen_models"][name]["sha256"]}
    rows_out=[r for m in sorted(samples) for r in samples[m]]
    X=np.asarray([r[1:-1] for r in rows_out],dtype=np.float32);y=np.asarray([r[-1] for r in rows_out])
    reference={}
    score_arrays={}
    for n,model in models.items():
        s=model.predict_proba(X[:,MODELS[n]])[:,1];score_arrays[n]=s
        reference[n]={"ap":float(average_precision_score(y,s)),"auc":float(roc_auc_score(y,s))}
    # Python parity references from actual sampled historical rows, never synthetic claims.
    ix=np.linspace(0,len(X)-1,60,dtype=int)
    parity=[{"features":X[i].tolist(),"scores":{n:float(s[i]) for n,s in score_arrays.items()}} for i in ix]
    models_out={"schema":1,"archive_sha256":ARCHIVE_HASH,"run_id":50136916543,"features":FEATURES,"models":params,"parity":parity}
    (a.out/"models.json").write_text(json.dumps(models_out,separators=(",",":"))+"\n")
    months=[{"month":str(m),"population":n,"population_positive":p,"sample":len(samples[m]),"sample_positive":sum(r[-1] for r in samples[m])} for m,(n,p) in sorted(pop.items())]
    replay={"schema":1,"sample_design":"Deterministic simple random reservoir sample without replacement within each historical month; 500 per month; no weighting or identity","seed":SEED,"archive_sha256":ARCHIVE_HASH,"source_sha256":{n:source[n]["sha256"] for n in source},"population":population,"population_positive":population_positive,"run13_population":hist["n"],"run13_population_positive":hist["positive"],"same_source_bytes_as_run13":exact,"source_retrieved_utc":{n:source[n]["retrieved_utc"] for n in source},"run13_source_sha256":{n:frozen[n]["sha256"] for n in source},"sample_size":len(rows_out),"sample_positive":int(y.sum()),"row_columns":["cutoff_month",*FEATURES,"target_180d"],"months":months,"components":categories,"reference_sample_metrics":reference,"rows":rows_out}
    (a.out/"replay.json").write_text(json.dumps(replay,separators=(",",":"))+"\n")
    manifest={k:v for k,v in replay.items() if k not in ("rows","components","months")}
    manifest.update({"models_sha256":sha256(a.out/"models.json"),"replay_sha256":sha256(a.out/"replay.json"),"source_run_id":50136916543})
    (a.out/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(json.dumps(manifest,indent=2))
if __name__=="__main__":main()
