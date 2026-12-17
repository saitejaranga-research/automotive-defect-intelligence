"""Fixed-model, cutoff-aware prospective scoring and delayed outcome evaluation.

Private bundle only: keys, features and scores never go to the public portal.
The immutable workflow artifact hash is the checkpoint for later evaluation.
"""
import argparse,datetime as dt,json,pathlib,zipfile,hashlib,collections
from bisect import bisect_right
import numpy as np
import joblib
from sklearn.metrics import average_precision_score,roc_auc_score
from adi_common import rows,date,key,norm,sha256,verified_manifest

ARCHIVE_HASH="94386b603f021e000fc16a6c57b885d30a8330436f22a11a293fd93a6b138569"
ARCHIVE=pathlib.Path("evidence/run-13/run13.zip")
MODELS={"graph_logistic":list(range(10)),"logistic":list(range(6)),"history_only":list(range(6,10))}
FEATURES=["count30","count90","count180","count365","growth","model_age","prior_component_campaign_date_pairs","prior_vehicle_campaign_date_pairs","recent_component_campaign_date_pairs","recent_vehicle_campaign_date_pairs"]
FIRST=dt.date(2026,12,31);LAST=dt.date(2027,12,31)
def utcnow():return dt.datetime.now(dt.timezone.utc)
def month_end(d):return (d+dt.timedelta(days=1)).month!=d.month

def validate_window(cutoff,manifest,now):
    if not FIRST<=cutoff<=LAST or not month_end(cutoff):raise ValueError("Cutoff is outside frozen prospective protocol")
    expected=cutoff+dt.timedelta(days=1)
    if now.date()!=expected:raise ValueError("Prospective capture must take place on the first UTC day after cutoff. Never backdate.")
    for e in manifest.values():
        if dt.datetime.fromisoformat(e["retrieved_utc"]).astimezone(dt.timezone.utc).date()!=expected:raise ValueError("Input snapshot was not retrieved within the prospective capture day")

def collect(root,cutoff):
    t=cutoff.toordinal()
    known=collections.defaultdict(set);vehicle=collections.defaultdict(set)
    for p in rows(root/"recalls.zip",29):
        d=date(p[15]);a=date(p[16]);k=key(p,(2,3,4,6));c=p[1].strip()
        if not d or not a or not k or norm(p[10])!="V" or not c:continue
        x=max(d,a).toordinal()
        if x<=t:
            known[k].add((x,c));vehicle[k[:3]].add((x,c))
    known={k:sorted(x for x,c in vv) for k,vv in known.items()}
    vehicle={k:sorted(x for x,c in vv) for k,vv in vehicle.items()}
    events=collections.defaultdict(dict)
    for p in rows(root/"complaints.zip",51):
        d=date(p[16]);a=date(p[15]);k=key(p,(3,4,5,11));ident=p[1].strip()
        if not d or not a or not k or not ident or norm(p[45])!="V" or norm(p[20]) in {"RC","RP"}:continue
        x=max(d,a).toordinal()
        if x<=t:events[k][ident]=min(x,events[k].get(ident,x))
    keys=[];features=[]
    for k,ids in events.items():
        ds=sorted(ids.values());i=bisect_right(ds,t);counts=[i-bisect_right(ds,t-w) for w in (30,90,180,365)]
        if not counts[-1]:continue
        kd=known.get(k,());vd=vehicle.get(k[:3],());ki=bisect_right(kd,t);vi=bisect_right(vd,t)
        keys.append(k);features.append(counts+[counts[0]-(counts[1]-counts[0])/2,cutoff.year-int(k[2]),ki,vi,ki-bisect_right(kd,t-365),vi-bisect_right(vd,t-365)])
    if not keys:raise ValueError("No eligible candidates")
    return keys,np.asarray(features,dtype=np.float32)

def load_models(archive=ARCHIVE):
    if sha256(archive)!=ARCHIVE_HASH:raise ValueError("Frozen archive checksum mismatch")
    import io
    result={}
    with zipfile.ZipFile(archive) as z:
        meta=json.loads(z.read("freeze.json"))["frozen_models"]
        for name,cols in MODELS.items():
            raw=z.read(name+".joblib")
            if hashlib.sha256(raw).hexdigest()!=meta[name]["sha256"] or meta[name]["columns"]!=cols:raise ValueError("Frozen model mismatch")
            pack=joblib.load(io.BytesIO(raw)) # only exact trusted archive, after both hash checks
            if pack["columns"]!=cols:raise ValueError("Bad feature order")
            result[name]=pack["model"]
    return result

def score(root,cutoff,out):
    manifest=verified_manifest(root);validate_window(cutoff,manifest,utcnow())
    keys,X=collect(root,cutoff);models=load_models()
    scores={n:models[n].predict_proba(X[:,c])[:,1] for n,c in MODELS.items()}
    if any(not np.all(np.isfinite(v)) for v in scores.values()):raise ValueError("Invalid scores")
    out.mkdir(parents=True,exist_ok=False)
    np.savez_compressed(out/"predictions.npz",keys=np.asarray(keys,dtype=str),features=X,**scores)
    record={"schema":1,"status":"prospective scored; outcomes pending","cutoff":cutoff.isoformat(),
       "retrieved":manifest,"created_utc":utcnow().isoformat(),"model_archive_sha256":ARCHIVE_HASH,
       "feature_order":FEATURES,"candidate_count":len(keys),"private_predictions_sha256":sha256(out/"predictions.npz"),
       "target_horizon_days":180,"minimum_outcome_lag_days":30,"tie_policy":"stable descending score, input order for ties",
       "eligible_outcome_review_on_or_after":(cutoff+dt.timedelta(days=210)).isoformat()}
    (out/"checkpoint.json").write_text(json.dumps(record,indent=2)+"\n")
    print(json.dumps({k:v for k,v in record.items() if k!="retrieved"},indent=2))

def evaluate(bundle,root,out,expected_checkpoint_hash):
    checkpoint=bundle/"checkpoint.json"
    if sha256(checkpoint)!=expected_checkpoint_hash:raise ValueError("Checkpoint does not match committed digest")
    m=json.loads(checkpoint.read_text());cutoff=dt.date.fromisoformat(m["cutoff"]);t=cutoff.toordinal()
    if m["model_archive_sha256"]!=ARCHIVE_HASH or m["feature_order"]!=FEATURES:raise ValueError("Not frozen ADI scoring protocol")
    if sha256(bundle/"predictions.npz")!=m["private_predictions_sha256"]:raise ValueError("Prediction archive checksum mismatch")
    later=verified_manifest(root,("recalls.zip",));retrieved=dt.datetime.fromisoformat(later["recalls.zip"]["retrieved_utc"]).date()
    if retrieved<cutoff+dt.timedelta(days=210):raise ValueError("Outcome window plus 30-day reporting lag not complete")
    with np.load(bundle/"predictions.npz",allow_pickle=False) as data:
        keys=[tuple(x) for x in data["keys"]];scores={n:data[n] for n in MODELS}
    if len(keys)!=m["candidate_count"] or len(set(keys))!=len(keys):raise ValueError("Candidate universe mismatch")
    outcome=collections.defaultdict(set);positive=set()
    for p in rows(root/"recalls.zip",29):
        d=date(p[15]);k=key(p,(2,3,4,6));c=p[1].strip()
        if d and k and norm(p[10])=="V" and t<d.toordinal()<=t+180:
            positive.add(k)
            if c:outcome[k].add((c,d.toordinal()-t))
    y=np.asarray([int(k in positive) for k in keys]);eligible={c for k in keys for c,_ in outcome[k]}
    report={"status":"delayed prospective outcome read; archive completeness and independent review required",
            "cutoff":m["cutoff"],"outcome_source":later,"candidate_count":len(keys),"positive_count":int(y.sum()),"eligible_campaigns":len(eligible),"models":{}}
    for name,s in scores.items():
        r={"ap":float(average_precision_score(y,s)) if y.sum() else None,"auc":float(roc_auc_score(y,s)) if 0<y.sum()<len(y) else None,"budgets":{}}
        for budget in (100,500,1000):
            ix=np.argsort(-s,kind="stable")[:budget];hits=int(y[ix].sum());detected={}
            for i in ix:
                for c,days in outcome[keys[i]]:detected[c]=max(days,detected.get(c,0))
            r["budgets"][str(budget)]={"selected":len(ix),"precision":hits/len(ix),"row_recall":hits/int(y.sum()) if y.sum() else None,"campaigns_matched":len(detected),"campaign_coverage":len(detected)/len(eligible) if eligible else None,"median_earliest_lead_days":float(np.median(list(detected.values()))) if detected else None}
        report["models"][name]=r
    out.write_text(json.dumps(report,indent=2)+"\n")
if __name__=="__main__":
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest="cmd",required=True)
    s=sub.add_parser("score");s.add_argument("--raw",type=pathlib.Path,required=True);s.add_argument("--cutoff",type=dt.date.fromisoformat,required=True);s.add_argument("--out",type=pathlib.Path,required=True)
    e=sub.add_parser("evaluate");e.add_argument("--bundle",type=pathlib.Path,required=True);e.add_argument("--raw",type=pathlib.Path,required=True);e.add_argument("--out",type=pathlib.Path,required=True);e.add_argument("--checkpoint-sha256",required=True)
    a=p.parse_args()
    if a.cmd=="score":score(a.raw,a.cutoff,a.out)
    else:evaluate(a.bundle,a.raw,a.out,a.checkpoint_sha256)
