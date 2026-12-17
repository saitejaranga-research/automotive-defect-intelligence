import hashlib,io,json,pathlib,sys,tarfile,tempfile,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
from verify_capture import verify
def h(b):return hashlib.sha256(b).hexdigest()
class CaptureVerificationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.d=pathlib.Path(self.tmp.name)
        d=self.d;self.members={};self.data={n:("synthetic "+n).encode() for n in ("complaints.zip","recalls.zip","complaints_dictionary.txt","recalls_dictionary.txt")}
        for n,b in self.data.items():self.members["data/raw/"+n]=b
        manifest={n:{"sha256":h(b)} for n,b in self.data.items()}
        self.members["data/raw/manifest.json"]=json.dumps(manifest).encode()
        pred=b"synthetic scores";self.members["outputs/capture/predictions.npz"]=pred
        checkpoint={"cutoff":"2026-12-31","model_archive_sha256":"synthetic fixture","candidate_count":2,"private_predictions_sha256":h(pred),"retrieved":{n:manifest[n] for n in ("complaints.zip","recalls.zip")}}
        raw=json.dumps(checkpoint).encode();self.members["outputs/capture/checkpoint.json"]=raw
        encoded=b"synthetic encrypted payload (GPG independently tested)"
        (d/"capture.gpg").write_bytes(encoded)
        self.commitment={k:v for k,v in checkpoint.items() if k!="retrieved"}
        self.commitment.update({"source_hashes":{n:manifest[n]["sha256"] for n in ("complaints.zip","recalls.zip")},"checkpoint_sha256":h(raw),"encrypted_bundle_sha256":h(encoded)})
        (d/"commit.json").write_text(json.dumps(self.commitment))
        self.build()
    def build(self):
        with tarfile.open(self.d/"capture.tar","w") as t:
            for n,b in self.members.items():
                info=tarfile.TarInfo(n);info.size=len(b);t.addfile(info,io.BytesIO(b))
    def args(self):return tuple(self.d/n for n in ("commit.json","capture.gpg","capture.tar"))
    def test_valid_fixture_and_tampered_encrypted(self):
        self.assertEqual(verify(*self.args())["cutoff"],"2026-12-31")
        (self.d/"capture.gpg").write_bytes(b"tampered")
        with self.assertRaisesRegex(ValueError,"Encrypted archive checksum mismatch"):verify(*self.args())
    def test_tampered_predictions_and_unsafe_member(self):
        self.members["outputs/capture/predictions.npz"]=b"tampered";self.build()
        with self.assertRaisesRegex(ValueError,"Prediction checksum mismatch"):verify(*self.args())
        self.members["../outside"]=b"bad";self.build()
        with self.assertRaisesRegex(ValueError,"unsafe archive member"):verify(*self.args())
    def test_missing_dictionary(self):
        del self.members["data/raw/complaints_dictionary.txt"];self.build()
        with self.assertRaisesRegex(ValueError,"Incomplete captured archive"):verify(*self.args())
if __name__=="__main__":unittest.main()
