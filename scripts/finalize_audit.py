"""Offline, privacy-preserving finalization of the frozen structural audit.

Synthetic tests prove behavior, not reviewer judgment or scientific validity.
Do not publish input forms, reviewer notes, sampling key or adjudication sheets.
"""
import argparse
import collections
import csv
import hashlib
import json
import pathlib
from audit_agreement import LABELS, load_reviews, summarize, wilson

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def design(packet, key, manifest):
    m=json.loads(manifest.read_text())
    if digest(packet)!=m["packet_sha256"] or digest(key)!=m["sampling_key_sha256"]:
        raise ValueError("Frozen packet or sampling key checksum mismatch")
    with packet.open(newline="") as f:
        rows=list(csv.DictReader(f))
    with key.open(newline="") as f:
        keys=list(csv.DictReader(f))
    ids={r["sample_id"] for r in rows}
    counts=collections.Counter((r["year"],r["stratum"]) for r in keys)
    expected={(str(y),s):30 for y in range(2021,2026) for s in ("exact_prefix","near_miss")}
    if (len(rows)!=300 or len(ids)!=300 or len(keys)!=300 or
        {r["sample_id"] for r in keys}!=ids or counts!=expected):
        raise ValueError("Incomplete or changed frozen 300-pair design")
    return rows,{r["sample_id"]:r["stratum"] for r in keys}

def adjudication_ids(strata,a,b):
    return {i for i in strata if a[i]!=b[i] or a[i]=="uncertain" or b[i]=="uncertain"}

def prepare(packet,key,manifest,a_path,b_path,out):
    rows,strata=design(packet,key,manifest)
    a,b=load_reviews(a_path,set(strata)),load_reviews(b_path,set(strata))
    needed=adjudication_ids(strata,a,b)
    # No strata, reviewer labels or notes in the third reviewer's independent packet.
    cols=list(rows[0])+["judgment","reason"]
    with out.open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader()
        w.writerows({**r,"judgment":"","reason":""} for r in rows if r["sample_id"] in needed)
    return len(needed)

def finalize(packet,key,manifest,a_path,b_path,third_path):
    _,strata=design(packet,key,manifest)
    ids=set(strata);a,b=load_reviews(a_path,ids),load_reviews(b_path,ids)
    needed=adjudication_ids(strata,a,b)
    if needed and not third_path:raise ValueError("Independent third adjudication is required")
    third=load_reviews(third_path,needed) if third_path else {}
    labels={i:third[i] if i in needed else a[i] for i in ids}
    pre=summarize(key,a_path,b_path)
    # Distinguish disagreement from agreed uncertainty.
    pre["disagreements"]=sum(a[i]!=b[i] for i in ids)
    pre["both_uncertain"]=sum(a[i]==b[i]=="uncertain" for i in ids)
    pre["unresolved"]=len(needed)
    strata_result={}
    for s in ("exact_prefix","near_miss"):
        group=[i for i in ids if strata[i]==s]
        counts=collections.Counter(labels[i] for i in group)
        n=len(group);supported=counts["match"]
        strata_result[s]={"n":n,**{l:counts[l] for l in LABELS},
                         "structural_match_fraction":supported/n,
                         "wilson_95_interval_descriptive":wilson(supported,n)}
    return {"status":"aggregate adjudication computed; private attestations and author approval still required",
            "scope":"balanced cohort-level structural metadata plausibility; no causality, population error rate, or confirmed defect inference",
            "packet_sha256":digest(packet),"sampling_key_sha256":digest(key),
            "pre_adjudication":pre,"adjudication_required":len(needed),
            "final_uncertain":sum(labels[i]=="uncertain" for i in ids),
            "final_strata":strata_result}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    for name in ("prepare","finalize"):
        s=sub.add_parser(name)
        for arg in ("packet","key","manifest","reviewer-a","reviewer-b","out"):
            s.add_argument("--"+arg,type=pathlib.Path,required=True)
        if name=="finalize":s.add_argument("--adjudicator",type=pathlib.Path)
    args=p.parse_args()
    common=(args.packet,args.key,args.manifest,args.reviewer_a,args.reviewer_b)
    if args.command=="prepare":
        n=prepare(*common,args.out);print(f"{n} samples require independent adjudication; private packet written.")
    else:
        result=finalize(*common,args.adjudicator)
        with args.out.open("x") as f:json.dump(result,f,indent=2);f.write("\n")
        print("Aggregate report written; independent attestations and author approval remain required.")
if __name__=="__main__":main()
