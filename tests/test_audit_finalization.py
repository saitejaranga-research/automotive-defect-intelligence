import csv,json,pathlib,sys,tempfile,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
from finalize_audit import digest,prepare,finalize

class AuditFinalizationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.d=pathlib.Path(self.tmp.name)
        d=self.d;ids=[];keys=[]
        for y in range(2021,2026):
            for s in ("exact_prefix","near_miss"):
                for _ in range(30):
                    i=f"TEST-{len(ids)+1:03}";ids.append(i);keys.append([i,str(y),s])
        self.ids=ids
        self.write("packet.csv",["sample_id","component"],[[i,"synthetic metadata"] for i in ids])
        self.write("key.csv",["sample_id","year","stratum"],keys)
        (d/"manifest.json").write_text(json.dumps({"packet_sha256":digest(d/"packet.csv"),"sampling_key_sha256":digest(d/"key.csv")}))
        a=["match"]*300;b=["match"]*300
        a[0]="uncertain";b[0]="uncertain" # agreement but unresolved
        b[1]="not_match"                # disagreement
        self.review("a.csv",ids,a);self.review("b.csv",ids,b)
    def write(self,name,head,rows):
        with (self.d/name).open("w",newline="") as f:
            w=csv.writer(f);w.writerow(head);w.writerows(rows)
    def review(self,name,ids,labels):
        self.write(name,["sample_id","judgment","reason"],[[i,l,"synthetic test fixture"] for i,l in zip(ids,labels)])
    def args(self):
        return tuple(self.d/n for n in ("packet.csv","key.csv","manifest.json","a.csv","b.csv"))
    def test_both_uncertain_and_disagreement_need_third_review(self):
        out=self.d/"third.csv"
        self.assertEqual(prepare(*self.args(),out),2)
        with out.open(newline="") as f: rows=list(csv.DictReader(f))
        self.assertEqual({r["sample_id"] for r in rows},set(self.ids[:2]))
        self.assertNotIn("stratum",rows[0]);self.assertEqual(rows[0]["judgment"],"")
        with self.assertRaisesRegex(ValueError,"adjudication is required"):finalize(*self.args(),None)
        self.review("third.csv",self.ids[:2],["uncertain","not_match"])
        r=finalize(*self.args(),out)
        self.assertEqual(r["adjudication_required"],2);self.assertEqual(r["final_uncertain"],1)
        self.assertEqual(r["pre_adjudication"]["both_uncertain"],1)
        self.assertEqual(r["pre_adjudication"]["disagreements"],1)
        self.assertEqual(r["final_strata"]["exact_prefix"]["uncertain"],1)
        self.assertEqual(r["final_strata"]["exact_prefix"]["not_match"],1)
        self.assertNotIn(self.ids[0],json.dumps(r));self.assertNotIn("synthetic test fixture",json.dumps(r))
    def test_wrong_third_sample_and_incomplete_form_fail(self):
        self.review("third.csv",self.ids[:1],["match"])
        with self.assertRaises(ValueError):finalize(*self.args(),self.d/"third.csv")
        self.review("third.csv",[self.ids[0],self.ids[2]],["match","match"])
        with self.assertRaises(ValueError):finalize(*self.args(),self.d/"third.csv")
    def test_altered_key_or_sample_rejected(self):
        with (self.d/"key.csv").open("a") as f:f.write("changed,2026,near_miss\n")
        with self.assertRaisesRegex(ValueError,"checksum mismatch"):prepare(*self.args(),self.d/"out.csv")
if __name__=="__main__":unittest.main()
