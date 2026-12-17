import csv,datetime as dt,json,pathlib,sys,tempfile,unittest,zipfile
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
from prospective import collect,validate_window,load_models,ARCHIVE
from audit_agreement import summarize
from adi_common import sha256
def zfile(path,lines):
    with zipfile.ZipFile(path,"w") as z:z.writestr("rows.txt","\n".join("\t".join(p) for p in lines)+"\n")
def complaint(id,received,added,component="BRAKES:DISC",source="VOQ"):
    p=[""]*51;p[1]=id;p[3]="MAKE";p[4]="MODEL";p[5]="2020";p[11]=component;p[15]=added;p[16]=received;p[20]=source;p[45]="V";return p
def recall(id,report,created,component="BRAKES:DISC"):
    p=[""]*29;p[1]=id;p[2]="MAKE";p[3]="MODEL";p[4]="2020";p[6]=component;p[10]="V";p[15]=report;p[16]=created;return p
class ResearchTests(unittest.TestCase):
    def test_frozen_models(self):
        models=load_models()
        for n,m in models.items():
            result=m.predict_proba(np.zeros((1,m.n_features_in_),dtype=np.float32))
            self.assertTrue(np.isfinite(result).all())
    def test_temporal_filters_and_features(self):
        with tempfile.TemporaryDirectory() as directory:
            d=pathlib.Path(directory)
            zfile(d/"complaints.zip",[complaint("1","20261215","20261216"),complaint("1","20261218","20261218"),complaint("2","20260915","20260915"),complaint("3","20261220","20270101"),complaint("4","20261220","20261220",source="RC"),complaint("5","20251229","20251229")])
            zfile(d/"recalls.zip",[recall("A","20260601","20260601"),recall("A","20260601","20260601"),recall("B","20261230","20270101"),recall("C","20260120","20260120","ENGINE")])
            k,x=collect(d,dt.date(2026,12,31))
            self.assertEqual(k,[("MAKE","MODEL","2020","BRAKES")])
            self.assertEqual(x.tolist(),[[1,1,2,2,1,6,1,2,1,2]])
    def test_window_guard(self):
        d=dt.date(2026,12,31);n=dt.datetime(2027,1,1,1,tzinfo=dt.timezone.utc)
        m={"x":{"retrieved_utc":n.isoformat()}}
        validate_window(d,m,n)
        with self.assertRaises(ValueError):validate_window(d,m,n+dt.timedelta(days=1))
        with self.assertRaises(ValueError):validate_window(d,m,n-dt.timedelta(days=1))
        with self.assertRaises(ValueError):validate_window(dt.date(2026,12,30),m,n)
    def test_review_agreement(self):
        with tempfile.TemporaryDirectory() as directory:
            d=pathlib.Path(directory);ids=[f"ADI-{i:03d}" for i in range(1,301)]
            with (d/"key.csv").open("w",newline="") as f:
                w=csv.writer(f);w.writerow(["sample_id","stratum"]);w.writerows((i,"exact_prefix" if j<150 else "near_miss") for j,i in enumerate(ids))
            for name in ("a.csv","b.csv"):
                with (d/name).open("w",newline="") as f:
                    w=csv.writer(f);w.writerow(["sample_id","judgment","reason"]);w.writerows((i,"match" if j<150 else "not_match","test fixture") for j,i in enumerate(ids))
            r=summarize(d/"key.csv",d/"a.csv",d/"b.csv");self.assertEqual(r["cohen_kappa"],1);self.assertEqual(r["unresolved"],0)
    def test_schema_change_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            d=pathlib.Path(directory);zfile(d/"recalls.zip",[["wrong"]]);zfile(d/"complaints.zip",[complaint("1","20261215","20261216")])
            with self.assertRaises(ValueError):collect(d,dt.date(2026,12,31))
if __name__=="__main__":unittest.main()
