import json, hashlib, zipfile, os
from pathlib import Path


ROOT=Path(__file__).resolve().parents[2]

def read(path):
    def unique(pairs):
        obj=dict(pairs)
        if len(obj)!=len(pairs):
            raise ValueError("Duplicate JSON keys")
        return obj
    def invalid(value):
        raise ValueError("Invalid number "+value)
    return json.loads(Path(path).read_text(encoding="utf-8-sig"),object_pairs_hook=unique,parse_constant=invalid)

def validate(kind,data):
    from jsonschema import Draft202012Validator, FormatChecker
    if kind not in {p.name.split(".")[0] for p in (ROOT/"schemas").glob("*.schema.json")}:
        raise ValueError("Unknown schema")
    schema=read(ROOT/"schemas"/(kind+".schema.json"))
    for error in Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(data):
        raise ValueError(f"{error.json_path}: {error.message}")
    if kind=="review" and data.get("status")=="PASS":
        from lib.reviews import review
        if review(data,data["reviewed_sha256"])!="PASS":
            raise ValueError("Invalid human approval")
    if kind=="font-license":
        from lib.reviews import valid_date,valid_url
        if not valid_date(data["checked_at"]) or not all(valid_url(data[k]) for k in ("source_url","license_url")):
            raise ValueError("Invalid license evidence")
    if kind=="brand-tokens":
        for k,v in data["semantic"].items():
            if v not in data["primitive"]:
                raise ValueError("Unknown primitive for "+k)
        if set(data["components"].values())-set(data["semantic"]):
            raise ValueError("Unknown semantic reference")
    return {"validation":"PASS","schema":kind}

def package(folder,out):
    from lib.documents import safe_zip
    if not folder.is_dir() or out.resolve().is_relative_to(folder.resolve()):
        raise ValueError("Select a source directory and a separate new ZIP")
    def entries():
        paths={}
        for p in folder.rglob("*"):
            if p.is_symlink() or p.is_junction() or not p.resolve().is_relative_to(folder.resolve()):
                raise ValueError("Linked path")
            if p.is_file():
                paths[p.relative_to(folder).as_posix()]=p
        return paths
    files=entries()
    if not files or len(files)>5000 or sum(p.stat().st_size for p in files.values())>300000000:
        raise ValueError("Empty or oversized package")
    hashes={}
    with out.open("xb+") as stream:
        try:
            with zipfile.ZipFile(stream,"w",zipfile.ZIP_DEFLATED) as z:
                for n,p in files.items():
                    z.write(p,n)
            with zipfile.ZipFile(stream) as z:
                safe_zip(z)
                if set(z.namelist())!=set(entries()):
                    raise ValueError("Archive inventory mismatch")
                for n,p in files.items():
                    data=z.read(n)
                    if data!=p.read_bytes() or z.getinfo(n).file_size!=p.stat().st_size:
                        raise ValueError("Archive mismatch "+n)
                    hashes[n]=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
        except Exception:
            stream.close()
            out.unlink(missing_ok=True)
            raise
    return dict(entries=hashes,crc="PASS",approval="NOT_ASSESSED")

def contrast(a,b):
    def luminance(h):
        import re
        if not re.fullmatch("#?[0-9A-Fa-f]{6}",h):
            raise ValueError("Expected RRGGBB")
        def linear(c):
            c=c/255
            return c/12.92 if c<=0.04045 else ((c+.055)/1.055)**2.4
        return sum(w*linear(c) for w,c in zip((.2126,.7152,.0722),bytes.fromhex(h.lstrip("#"))))
    lo,hi=sorted([luminance(a),luminance(b)])
    ratio=(hi+.05)/(lo+.05)
    return dict(ratio=round(ratio,4),ordinary=ratio>=4.5,large_or_ui=ratio>=3)

def compare(a,b):
    result={"identical_bytes":a.read_bytes()==b.read_bytes()}
    if all(x.suffix.lower() in (".png",".webp",".jpg",".jpeg",".gif",".ico") for x in (a,b)):
        from PIL import Image,ImageChops
        with Image.open(a) as x,Image.open(b) as y:
            result["same_size"]=x.size==y.size
            if x.size==y.size:
                result["first_frame_bounds"]=ImageChops.difference(x.convert("RGBA"),y.convert("RGBA")).getbbox(alpha_only=False)
    return result
