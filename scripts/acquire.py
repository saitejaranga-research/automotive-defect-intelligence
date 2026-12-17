import hashlib, json, pathlib, urllib.request, zipfile
from datetime import datetime, timezone
ROOT = pathlib.Path("data/raw")
SOURCES = {
 "complaints.zip": "https://static.nhtsa.gov/odi/ffdd/cmpl/FLAT_CMPL.zip",
 "recalls.zip": "https://static.nhtsa.gov/odi/ffdd/rcl/FLAT_RCL_POST_2010.zip",
 "recalls_dictionary.txt": "https://static.nhtsa.gov/odi/ffdd/rcl/RCL.txt",
 "investigations.zip": "https://static.nhtsa.gov/odi/ffdd/inv/FLAT_INV.zip",
 "complaints_dictionary.txt": "https://static.nhtsa.gov/odi/ffdd/cmpl/CMPL.txt",
}
def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for name, url in SOURCES.items():
        path = ROOT / name
        temp = path.with_suffix(path.suffix + ".part")
        try:
            h = hashlib.sha256()
            with urllib.request.urlopen(url, timeout=120) as response, temp.open("wb") as out:
                while True:
                    chunk = response.read(1024*1024)
                    if not chunk: break
                    h.update(chunk)
                    out.write(chunk)
            members = []
            if name.endswith(".zip"):
                with zipfile.ZipFile(temp) as z:
                    if z.testzip() is not None: raise ValueError("ZIP integrity failure")
                    members = [{"name": i.filename, "bytes": i.file_size} for i in z.infolist()]
            temp.replace(path)
            manifest[name] = {"url":url,"sha256":h.hexdigest(),"bytes":path.stat().st_size,"members":members,"retrieved_utc":datetime.now(timezone.utc).isoformat()}
        except Exception as exc:
            temp.unlink(missing_ok=True)
            manifest[name] = {"url":url,"error":str(exc)}
    (ROOT / "manifest.json").write_text(json.dumps(manifest,indent=2))
    print(json.dumps(manifest,indent=2))
    if any("error" in v for v in manifest.values()): raise SystemExit(1)
if __name__ == "__main__": main()
