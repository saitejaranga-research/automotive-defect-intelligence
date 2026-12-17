import collections, json, pathlib, zipfile
root=pathlib.Path("data/raw")
report={}
for path in sorted(root.glob("*.zip")):
    members=[]
    with zipfile.ZipFile(path) as z:
        for member in z.infolist():
            if not member.filename.lower().endswith((".txt",".csv")): continue
            widths=collections.Counter()
            rows=0
            with z.open(member) as f:
                for line in f:
                    if not line.strip(): continue
                    rows+=1
                    widths[line.count(b"\t")+1]+=1
            members.append({"member":member.filename,"nonempty_physical_lines":rows,"tab_field_count_histogram":dict(widths)})
    report[path.name]=members
for path in root.glob("*dictionary.txt"):
    report[path.name]=path.read_text(encoding="latin-1")
(root/"profile.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
