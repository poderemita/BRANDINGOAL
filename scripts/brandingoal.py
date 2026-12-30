#!/usr/bin/env python3
"""Single entrypoint for BRANDINGOAL skill checks and image-asset quality audits."""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from importlib.metadata import version
from pathlib import Path
import hashlib,zipfile,shutil
sys.path.insert(0,str(Path(__file__).resolve().parent))
runtime=Path.home()/".agents"/"brandingoal-runtime"
if runtime.is_dir():
    sys.path.insert(1,str(runtime))
from lib.reviews import finalize

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "quality-control.json"


def load_config() -> dict:
    data = json.loads(CONFIG.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1 or data.get("skill") != "brandingoal":
        raise ValueError("Unsupported or mismatched BRANDINGOAL quality-control config")
    if data.get("commands", {}).get("controller") != "scripts/brandingoal.py":
        raise ValueError("Quality-control config must point to this single controller")
    if data.get("output_policy", {}).get("generated_python_files_in_asset_or_project_directories") is not False:
        raise ValueError("Config must prohibit Python files in project asset directories")
    policy = data.get("readiness_policy", {})
    if policy.get("unverified_properties_never_promoted_to_pass") is not True:
        raise ValueError("Config weakens the non-promotion invariant")
    if policy.get("secondary_specification_requires_platform_preview_pass") is not True:
        raise ValueError("Config must require a platform preview for secondary specifications")
    composition = data.get("composition_preflight", {})
    required_checks = composition.get("required_checks", [])
    if composition.get("required_for_ready") is not True or not required_checks:
        raise ValueError("Config must require composition review for READY")
    return data


def check_skill() -> list[str]:
    errors = []
    required = [
        ROOT / "SKILL.md", ROOT / "agents" / "openai.yaml",
        ROOT / "references" / "toolkit.md",
        ROOT / "assets" / "icon.png", ROOT / "assets" / "logo.svg",
        ROOT / "references" / "platform-specs.md",
        ROOT / "references" / "image-production.md", CONFIG,
        ROOT / "scripts" / "brandkit.py",
    ]
    errors.extend(f"Missing required skill file: {p.relative_to(ROOT)}" for p in required if not p.is_file())
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8") if (ROOT / "SKILL.md").is_file() else ""
    for marker in ("platform specifications", "spatial feasibility", "READY", "NEEDS_CORRECTION", "UNVERIFIED", "scripts/brandingoal.py"):
        if marker.casefold() not in skill.casefold():
            errors.append(f"SKILL.md does not document required control: {marker}")
    try:
        load_config()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        errors.append(f"Invalid quality-control config: {exc}")
    for link in re.findall(r"\]\(([^)]+)\)",skill):
        if not (ROOT/link).is_file():
            errors.append("Missing "+link)
    for name in ("brand-project","brand-tokens","font-license","asset-manifest","review"):
        if not (ROOT/"schemas"/(name+".schema.json")).is_file():
            errors.append("Missing schema "+name)
    if len(read(ROOT/"config/tool-routing.json"))!=9:
        errors.append("Expected nine tool contracts")
    for folder in ("schemas","config","assets/templates"):
        for path in (ROOT/folder).glob("*.json"):
            data=read(path)
            if folder=="schemas":
                from jsonschema import Draft202012Validator
                Draft202012Validator.check_schema(data)
            elif folder=="assets/templates":
                validate(path.stem,data)
    return errors


def image_info(path: Path) -> dict:
    suffix = path.suffix.lower()
    if suffix == ".svg":
        from defusedxml import ElementTree as ET
        root = ET.parse(path,forbid_dtd=True).getroot()
        if root.tag.split("}")[-1]!="svg":
            raise ValueError("Invalid SVG root")
        viewbox_text = root.attrib.get("viewBox") or root.attrib.get("viewbox")
        if not viewbox_text:
            raise ValueError("SVG is missing viewBox")
        nums = [float(x) for x in re.split(r"[ ,]+", viewbox_text.strip())]
        if not all(map(math.isfinite,nums)) or len(nums) != 4 or nums[2] <= 0 or nums[3] <= 0:
            raise ValueError("SVG viewBox must contain four values with positive width and height")
        nodes = list(root.iter())
        for node in nodes:
            if node.tag.split("}")[-1].lower() in ("script","foreignobject","style","animate","set","iframe"):
                raise ValueError("Active SVG or stylesheet requires review")
            for k,v in node.attrib.items():
                k=k.split("}")[-1].lower()
                if k.startswith("on") or (k in ("href","src") and not v.startswith("#") and not node.tag.endswith("image")) or re.search(r"url\((?!#)|javascript:|@import",v,re.I):
                    raise ValueError("SVG event or external reference")
        has_image = any(node.tag.rsplit("}", 1)[-1].lower() == "image" for node in nodes)
        external = any(
            key.rsplit("}", 1)[-1].lower() in ("href", "src")
            and (value.startswith(("http:", "https:", "//", "data:")) or value.lower().endswith((".png", ".jpg", ".jpeg", ".webp")))
            for node in nodes for key, value in node.attrib.items()
        )
        return {"format": "SVG", "dimensions": None, "ratio": nums[2] / nums[3], "alpha": None,
                "viewbox": nums, "embedded_or_external_image": has_image or external}
    from PIL import Image
    with Image.open(path) as im:
        if im.width*im.height*getattr(im,"n_frames",1)>120000000:
            raise ValueError("Image exceeds inspection budget")
        all_alpha=[]
        if getattr(im,"is_animated",False):
            for i in range(im.n_frames):
                im.seek(i)
                im.load()
                all_alpha.append(im.convert("RGBA").getchannel("A").getextrema()[0]<255)
            im.seek(0)
        frames = {}
        if im.format == "ICO":
            sizes = sorted(im.ico.sizes())
            for size in sizes:
                frame=im.ico.getimage(size)
                frame.load()
                all_alpha.append(frame.convert("RGBA").getchannel("A").getextrema()[0]<255)
            frames["ico_sizes"] = [list(size) for size in sizes]
        im.load()
        alpha = im.convert("RGBA").getchannel("A").getextrema()[0] < 255
        if all_alpha:
            frames["mixed_alpha"]=any(all_alpha) and not all(all_alpha)
        frames["gps_metadata"]=bool(im.getexif().get(34853))
        return {**frames, "format": "JPEG" if im.format == "MPO" else im.format, "dimensions": list(im.size),
                "ratio": im.width / im.height, "alpha": alpha, "mode": im.mode}


def check_asset(item: dict, manifest_path: Path, allowed: set[str]) -> dict:
    if not isinstance(item, dict):
        raise ValueError("Every assets[] entry must be an object")
    rel = item.get("path")
    if not isinstance(rel, str) or not rel.strip():
        raise ValueError("Each asset requires a relative path")
    asset = (manifest_path.parent / rel).resolve()
    try:
        asset.relative_to(manifest_path.parent.resolve())
    except ValueError as exc:
        raise ValueError(f"Asset path escapes manifest directory: {rel}") from exc
    checks = []

    def add(rule: str, status: str, detail):
        checks.append({"rule": rule, "status": status, "detail": detail})

    if Path(rel).is_absolute() or ":" in rel or ".." in Path(rel).parts:
        raise ValueError("Expected a safe relative path")
    if asset.is_file() and asset.stat().st_size>150000000:
        raise ValueError("File exceeds inspection budget")
    if not asset.is_file():
        add("file.exists", "NEEDS_CORRECTION", "Asset file not found")
        return {"path": rel, "sha256": None, "checks": checks, "technical_state": "NEEDS_CORRECTION", "readiness":"NEEDS_CORRECTION"}
    raw = asset.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if asset.suffix.upper()[1:] in load_config()["scope"]["documents"]:
        from lib.documents import inspect_doc
        info=inspect_doc(asset)
        add("document.format","PASS" if info["format"]==item.get("format","").upper() else "NEEDS_CORRECTION",info)
        add("document.flags","UNVERIFIED" if info["flags"] else "PASS",info["flags"])
        if item.get("max_bytes"):
            add("file_size","PASS" if len(raw)<=item["max_bytes"] else "NEEDS_CORRECTION",len(raw))
        if "units" in item:
            add("document.units","PASS" if info["units"]==item["units"] else "NEEDS_CORRECTION",info["units"])
        return finalize(item,dict(path=rel,sha256=sha,bytes=len(raw),actual=info,checks=checks),load_config(),True)
    try:
        info = image_info(asset)
        add("file.readable", "PASS", "Image decoded")
    except Exception as exc:
        add("file.readable", "NEEDS_CORRECTION", str(exc))
        return {"path": rel, "sha256": sha, "checks": checks, "technical_state": "NEEDS_CORRECTION", "readiness":"NEEDS_CORRECTION"}

    if info.get("mixed_alpha") or info.get("gps_metadata"):
        add("metadata.or_frame_review","UNVERIFIED","Inspect GPS metadata or inconsistent frame transparency")
    fmt = info["format"]
    if fmt == "ICO":
        required = item.get("ico_sizes", [])
        actual = info["ico_sizes"]
        add("ico.frames", "PASS" if all([n, n] in actual for n in required) else "NEEDS_CORRECTION", actual)
    suffix = asset.suffix.lower()
    valid_suffixes = {"PNG": {".png"}, "JPEG": {".jpg", ".jpeg"}, "WEBP": {".webp"}, "GIF": {".gif"}, "ICO": {".ico"}, "SVG": {".svg"}}
    add("extension.matches_format", "PASS" if suffix in valid_suffixes.get(fmt, set()) else "NEEDS_CORRECTION",
        {"extension": suffix, "actual_format": fmt})
    expected_fmt = item.get("format")
    add("format.allowed", "PASS" if fmt in allowed else "NEEDS_CORRECTION", {"actual": fmt, "allowed": sorted(allowed)})
    if expected_fmt:
        add("format.matches_manifest", "PASS" if expected_fmt.upper() == fmt.upper() else "NEEDS_CORRECTION",
            {"expected": expected_fmt, "actual": fmt})
    else:
        add("format.declared", "UNVERIFIED", "Manifest has no requested/export format")

    expected_dims = item.get("dimensions_px")
    if info["dimensions"] is not None:
        if expected_dims is None:
            add("dimensions", "UNVERIFIED", {"actual_px": info["dimensions"], "expected_px": None})
        else:
            ok = expected_dims == info["dimensions"]
            add("dimensions", "PASS" if ok else "NEEDS_CORRECTION", {"actual_px": info["dimensions"], "expected_px": expected_dims})
    else:
        add("dimensions", "UNVERIFIED", {"viewBox": info.get("viewbox"), "note": "SVG vector canvas has no raster pixel dimensions"})

    expected_ratio = item.get("aspect_ratio")
    if expected_ratio and len(expected_ratio) == 2 and expected_ratio[1]:
        target = float(expected_ratio[0]) / float(expected_ratio[1])
        actual = info["ratio"]
        tolerance = float(item.get("ratio_tolerance", 0.002))
        ok = math.isclose(actual, target, rel_tol=tolerance, abs_tol=tolerance)
        add("aspect_ratio", "PASS" if ok else "NEEDS_CORRECTION", {"actual": round(actual, 6), "expected": round(target, 6), "tolerance": tolerance})
    else:
        add("aspect_ratio", "UNVERIFIED", "Manifest does not declare the target placement aspect ratio")

    limit = item.get("max_bytes")
    if isinstance(limit, int) and limit > 0:
        add("file_size", "PASS" if len(raw) <= limit else "NEEDS_CORRECTION", {"actual_bytes": len(raw), "maximum_bytes": limit})
    else:
        add("file_size", "UNVERIFIED", {"actual_bytes": len(raw), "maximum_bytes": None})

    transparent = item.get("transparent_background")
    if isinstance(transparent, bool):
        if fmt == "SVG":
            add("transparency.alpha_channel", "UNVERIFIED", "SVG alpha/background behavior requires rendered inspection")
        elif transparent and fmt=="JPEG":
            add("transparency.alpha_channel", "NEEDS_CORRECTION", f"{fmt} cannot satisfy the declared transparent-background requirement")
        elif transparent:
            has_alpha = info["alpha"]
            add("transparency.alpha_channel", "PASS" if has_alpha else "NEEDS_CORRECTION",
                {"required_transparency": True, "actual_nonopaque_alpha": has_alpha})
        else:
            ok = not info["alpha"]
            add("transparency.opacity", "PASS" if ok else "NEEDS_CORRECTION",
                {"required_transparency": False, "actual_nonopaque_alpha": info["alpha"]})
    else:
        add("transparency", "UNVERIFIED", "Manifest does not declare whether transparency is required")
    if fmt == "SVG":
        add("svg.vector_source", "NEEDS_CORRECTION" if info["embedded_or_external_image"] else "PASS",
            {"viewBox": info["viewbox"], "embedded_or_external_image": info["embedded_or_external_image"]})

    return finalize(item,dict(path=rel,sha256=sha,bytes=len(raw),actual=info,checks=checks),load_config())

from lib.operations import read,validate,package,contrast,compare

def audit(manifest_path):
    manifest_path=manifest_path.resolve(strict=True)
    data=read(manifest_path)
    validate("asset-manifest",data)
    allowed=set(load_config()["scope"]["formats"])
    assets=[]
    for item in data["assets"]:
        try:
            assets.append(check_asset(item,manifest_path,allowed))
        except Exception as exc:
            assets.append(dict(path=item["path"],readiness="NEEDS_CORRECTION",technical_state="NEEDS_CORRECTION",
                               checks=[dict(rule="inspection",status="NEEDS_CORRECTION",detail=str(exc))]))
    states={a["readiness"] for a in assets}
    overall="NEEDS_CORRECTION" if "NEEDS_CORRECTION" in states else "UNVERIFIED" if "UNVERIFIED" in states else "READY"
    return dict(schema_version=1,project=data["project"],assets=assets,overall_readiness=overall,
                limitations=["Evidence is declared, not independently authenticated. Review content, rights and destination separately."])

def doctor():
    import importlib,platform
    versions={}
    for name in ("PIL","pypdf","jsonschema","defusedxml","resvg_py","fontTools"):
        try:
            mod=importlib.import_module(name)
            versions[name]=version("Pillow" if name=="PIL" else name)
        except ImportError:
            versions[name]=None
    try:
        errors=check_skill()
    except ImportError as exc:
        errors=[str(exc)]
    return dict(python=platform.python_version(),dependencies=versions,office=shutil.which("soffice"),
                fonts=[str(p) for p in (Path("C:/Windows/Fonts"),Path("/usr/share/fonts"),Path("/Library/Fonts")) if p.exists()],
                errors=errors,status="BLOCKED" if errors or not all(list(versions.values())[:4]) else "PASS")

def cli():
    parser=argparse.ArgumentParser()
    subs=parser.add_subparsers(dest="cmd",required=True)
    for cmd,fields in {"doctor":[],"check":[],"inspect":["file"],"validate":["schema","file"],
                       "audit":["file"],"package":["directory","zip"],"compare":["a","b"],"contrast":["a","b"]}.items():
        sub=subs.add_parser(cmd)
        for field in fields:
            sub.add_argument(field)
        sub.add_argument("--report",type=Path)
    x=parser.parse_args()
    try:
        if x.cmd=="doctor":
            result=doctor()
        elif x.cmd=="check":
            errors=check_skill()
            result=dict(errors=errors,status="FAIL" if errors else "PASS")
        elif x.cmd=="inspect":
            from lib.documents import inspect_doc
            path=Path(x.file)
            result=inspect_doc(path) if path.suffix[1:].upper() in load_config()["scope"]["documents"] else image_info(path)
            result["sha256"]=hashlib.sha256(path.read_bytes()).hexdigest()
        elif x.cmd=="validate":
            result=validate(x.schema,read(x.file))
        elif x.cmd=="audit":
            result=audit(Path(x.file))
        elif x.cmd=="compare":
            result=compare(Path(x.a),Path(x.b))
        elif x.cmd=="contrast":
            result=contrast(x.a,x.b)
        else:
            if x.report and x.report.resolve().is_relative_to(Path(x.directory).resolve()):
                raise ValueError("Keep report outside the package source")
            result=package(Path(x.directory),Path(x.zip))
        rendered=json.dumps(result,indent=2)
        if x.report:
            x.report.parent.mkdir(parents=True,exist_ok=True)
            with x.report.open("x",encoding="utf8") as out:
                out.write(rendered+"\n")
        print(rendered)
        return int(result.get("overall_readiness")=="NEEDS_CORRECTION" or result.get("status") in ("FAIL","BLOCKED"))
    except Exception as exc:
        print(json.dumps(dict(status="BLOCKED",error=str(exc))),file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(cli())
