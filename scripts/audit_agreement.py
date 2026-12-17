"""Summarize two independent completed structural audit forms, no notes published."""
import argparse,csv,json,math,pathlib

LABELS=("match","not_match","uncertain")
def load_reviews(path,ids):
    result={}
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            i=r["sample_id"];v=r["judgment"].strip().lower()
            if i in result or i not in ids or v not in LABELS or not r["reason"].strip():
                raise ValueError("Duplicate/unknown sample ID, invalid judgment, or missing reason")
            result[i]=v
    if set(result)!=ids:raise ValueError("Unfinished review form")
    return result

def wilson(k,n):
    if not n:return None
    z=1.959963984540054;p=k/n
    c=(p+z*z/(2*n))/(1+z*z/n);d=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return [max(0,c-d),min(1,c+d)]

def summarize(key,a,b):
    with key.open(newline="") as f: strata={r["sample_id"]:r["stratum"] for r in csv.DictReader(f)}
    ids=set(strata)
    if len(ids)!=300 or list(strata.values()).count("exact_prefix")!=150 or list(strata.values()).count("near_miss")!=150:
        raise ValueError("Expected the complete preregistered 300-pair design")
    r1=load_reviews(a,ids);r2=load_reviews(b,ids)
    n=len(ids);agree=sum(r1[i]==r2[i] for i in ids);po=agree/n
    pe=sum(sum(r1[i]==l for i in ids)*sum(r2[i]==l for i in ids)/n**2 for l in LABELS)
    out={"status":"two completed reviews; adjudication required for disagreements","n":n,
         "agreement":po,"cohen_kappa":None if pe==1 else (po-pe)/(1-pe),"unresolved":n-agree,"strata":{}}
    for s in ("exact_prefix","near_miss"):
        group=[i for i in ids if strata[i]==s];d=len(group)
        supported=sum(r1[i]==r2[i]=="match" for i in group)
        rejected=sum(r1[i]==r2[i]=="not_match" for i in group)
        out["strata"][s]={"n":d,"both_match":supported,"both_not_match":rejected,
          "unresolved_or_uncertain":d-supported-rejected,"both_match_fraction":supported/d,
          "wilson_95_interval_descriptive":wilson(supported,d)}
    return out
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("key",type=pathlib.Path);p.add_argument("reviewer_a",type=pathlib.Path);p.add_argument("reviewer_b",type=pathlib.Path);p.add_argument("--out",type=pathlib.Path,required=True)
    a=p.parse_args();a.out.write_text(json.dumps(summarize(a.key,a.reviewer_a,a.reviewer_b),indent=2)+"\n")
