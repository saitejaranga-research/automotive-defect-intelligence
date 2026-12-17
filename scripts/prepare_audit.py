"""Historical structural-linkage audit: balanced, blinded review instrument.
No complaint ID, VIN, operator, narrative, or live scores are written."""
import argparse, collections, csv, datetime as dt, hashlib, json, pathlib, random
from bisect import bisect_right
from adi_common import rows,date,key,norm,verified_manifest,sha256
SEED=20261217
YEARS=range(2021,2026)
FIELDS=["sample_id","make","model","model_year","complaint_component","complaint_available_month","recall_component","recall_report_month","gap_band"]
def sample(root,out):
    manifest=verified_manifest(root)
    # For each vehicle identity, retain unique campaign-date/component metadata.
    events=collections.defaultdict(set)
    for p in rows(root/"recalls.zip",29):
        d=date(p[15]);k=key(p,(2,3,4,6));c=p[1].strip()
        if d and k and c and norm(p[10])=="V":
            events[k[:3]].add((d,c,k[3],norm(p[6])))
    for k,v in list(events.items()):events[k]=sorted(v)
    dates={k:[r[0] for r in v] for k,v in events.items()}
    # Freeze-compatible identity/key dedup: earliest available record.
    complaints={}
    for p in rows(root/"complaints.zip",51):
        d=date(p[16]);a=date(p[15]);k=key(p,(3,4,5,11));ident=p[1].strip()
        if not d or not a or not k or not ident or norm(p[45])!="V" or norm(p[20]) in {"RC","RP"}:continue
        t=max(d,a);idx=(ident,k)
        if idx not in complaints or t<complaints[idx][0]:
            complaints[idx]=(t,norm(p[11]))
    # A stable pseudorandom priority with bounded reservoirs by year/stratum.
    import heapq
    heaps=collections.defaultdict(list);counts=collections.Counter(); seen=collections.defaultdict(set)
    for (ident,k),(t,component) in complaints.items():
        if t.year not in YEARS or k[:3] not in events:continue
        v=events[k[:3]];ds=dates[k[:3]]
        lo=bisect_right(ds,t);hi=bisect_right(ds,t+dt.timedelta(days=180))
        # At most one earliest candidate in each category per complaint-key identity.
        options={}
        for d,c,cp,full in v[lo:hi]:
            label="exact_prefix" if cp==k[3] else "near_miss"
            if label not in options:options[label]=(d,c,full)
        for label,(d,c,full) in options.items():
            stratum=(t.year,label)
            gap=(d-t).days
            rec=(k[0],k[1],k[2],component,t.strftime("%Y-%m"),full,d.strftime("%Y-%m"),"1–30" if gap<=30 else "31–90" if gap<=90 else "91–180")
            if rec in seen[stratum]:continue
            seen[stratum].add(rec);counts[stratum]+=1
            rank=int.from_bytes(hashlib.sha256(repr((SEED,stratum,rec)).encode()).digest(),"big")
            h=heaps[stratum];item=(-rank,rec)
            if len(h)<30:heapq.heappush(h,item)
            elif item>h[0]:heapq.heapreplace(h,item)
    selected=[]
    for year in YEARS:
        for label in ["exact_prefix","near_miss"]:
            h=heaps[(year,label)]
            if len(h)!=30:raise ValueError(f"Insufficient candidates in {year} {label}")
            selected.extend((year,label,rec) for _,rec in sorted(h))
    random.Random(SEED).shuffle(selected)
    out.mkdir(parents=True,exist_ok=False)
    with (out/"review_packet.csv").open("w",newline="") as f,(out/"sampling_key.csv").open("w",newline="") as g:
        wr=csv.writer(f);wr.writerow(FIELDS)
        wk=csv.writer(g);wk.writerow(["sample_id","year","stratum"])
        for i,(year,label,rec) in enumerate(selected,1):
            sid=f"ADI-{i:03d}";wr.writerow([sid,*rec]);wk.writerow([sid,year,label])
    with (out/"reviewer_template.csv").open("w",newline="") as f:
        wr=csv.writer(f);wr.writerow(["sample_id","judgment","reason"])
        wr.writerows([[f"ADI-{i:03d}","",""] for i in range(1,301)])
    reference=json.loads(pathlib.Path("portal/evidence.json").read_text())["manifest"]
    summary={"status":"sample generated; independent judgments pending","sample_size":len(selected),"seed":SEED,
             "design":"30 distinct cohort-level exact-prefix and 30 near-miss metadata pairs per year, 2021–2025; months and gap bands only; no individual identifiers",
             "stratum_candidate_counts":{f"{y}:{l}":v for (y,l),v in sorted(counts.items())},
             "source_hashes":{k:v["sha256"] for k,v in manifest.items()},
             "same_source_bytes_as_run13":all(v["sha256"]==reference[k]["sha256"] for k,v in manifest.items()),
             "packet_sha256":sha256(out/"review_packet.csv")}
    (out/"sample_manifest.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--raw",type=pathlib.Path,default=pathlib.Path("data/raw"));p.add_argument("--out",type=pathlib.Path,default=pathlib.Path("outputs/audit"))
    a=p.parse_args();sample(a.raw,a.out)
