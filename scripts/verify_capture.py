"""Offline verification of an ADI encrypted archive and its locally decrypted TAR.

Never upload the decrypted TAR or private key. No file is extracted or written
by this verifier; the custodian runs GPG locally before calling it.
"""
import argparse,hashlib,json,pathlib,tarfile

RAW="data/raw/"
CAP="outputs/capture/"
EXPECTED={RAW+"complaints.zip",RAW+"recalls.zip",RAW+"manifest.json",
          RAW+"complaints_dictionary.txt",RAW+"recalls_dictionary.txt",
          CAP+"checkpoint.json",CAP+"predictions.npz"}

def hash_stream(f):
    h=hashlib.sha256()
    for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()

def digest(path):
    with path.open("rb") as f:return hash_stream(f)

def verify(commitment,encrypted,decrypted):
    c=json.loads(commitment.read_text())
    if digest(encrypted)!=c["encrypted_bundle_sha256"]:raise ValueError("Encrypted archive checksum mismatch")
    hashes={};metadata={};seen=set()
    with tarfile.open(decrypted,"r:") as f:
        for m in f:
            name=m.name.rstrip("/")
            if name in seen:raise ValueError("Duplicate archive member")
            seen.add(name)
            if m.isdir() and name=="outputs/capture":continue
            if not m.isfile() or name not in EXPECTED:raise ValueError("Unexpected or unsafe archive member")
            with f.extractfile(m) as stream:
                if name.endswith(".json"):
                    if m.size>4*1024*1024:raise ValueError("Metadata exceeds size limit")
                    raw=stream.read();hashes[name]=hashlib.sha256(raw).hexdigest();metadata[name]=json.loads(raw)
                else:hashes[name]=hash_stream(stream)
    if set(hashes)!=EXPECTED:raise ValueError("Incomplete captured archive")
    checkpoint=metadata[CAP+"checkpoint.json"];manifest=metadata[RAW+"manifest.json"]
    if hashes[CAP+"checkpoint.json"]!=c["checkpoint_sha256"]:raise ValueError("Checkpoint checksum mismatch")
    for k in ("cutoff","model_archive_sha256","candidate_count","private_predictions_sha256"):
        if checkpoint[k]!=c[k]:raise ValueError(f"Public checkpoint field mismatch: {k}")
    if hashes[CAP+"predictions.npz"]!=checkpoint["private_predictions_sha256"]:raise ValueError("Prediction checksum mismatch")
    for name in ("complaints.zip","recalls.zip","complaints_dictionary.txt","recalls_dictionary.txt"):
        h=hashes[RAW+name]
        if h!=manifest[name]["sha256"]:raise ValueError(f"Source manifest mismatch: {name}")
        if name in ("complaints.zip","recalls.zip") and (h!=c["source_hashes"][name] or h!=checkpoint["retrieved"][name]["sha256"]):
            raise ValueError(f"Source checkpoint mismatch: {name}")
    return {"status":"encrypted checksum and decrypted TAR contents verified locally; durable retention and custodian attestation still required",
            "cutoff":c["cutoff"],"encrypted_bundle_sha256":c["encrypted_bundle_sha256"],"checkpoint_sha256":c["checkpoint_sha256"]}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("commitment","encrypted","decrypted"):p.add_argument("--"+arg,type=pathlib.Path,required=True)
    a=p.parse_args();print(json.dumps(verify(a.commitment,a.encrypted,a.decrypted),indent=2))
