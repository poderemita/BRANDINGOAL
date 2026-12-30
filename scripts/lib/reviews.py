from datetime import date, datetime, timezone
from urllib.parse import urlsplit
import re

def valid_date(s, days=None):
    try:
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", s):
            return False
        age = (datetime.now(timezone.utc).date() - date.fromisoformat(s)).days
        return age >= 0 and (days is None or age <= days)
    except (ValueError, TypeError):
        return False

def valid_url(s):
    try:
        u = urlsplit(s)
        host = u.hostname.encode("idna").decode()
        return (u.scheme in ("http","https") and not u.username and not u.password
                and not re.search(r"[\s\\]",s) and "." in host and u.port != 0
                and all(re.fullmatch("[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?",v) for v in host.split(".")))
    except (AttributeError, TypeError, ValueError, UnicodeError):
        return False

def review(r,sha):
    if not isinstance(r,dict):
        return "UNVERIFIED"
    if r.get("status") == "FAIL":
        return "NEEDS_CORRECTION"
    if (r.get("status")=="PASS" and r.get("reviewer_type")=="human"
        and isinstance(r.get("reviewer"),str) and r["reviewer"].strip() and r["reviewer"].strip().casefold() not in {"model","ai","unknown","n/a"}
        and valid_date(r.get("checked_at")) and r.get("reviewed_sha256")==sha):
        return "PASS"
    return "UNVERIFIED"

def finalize(item,result,config,document=False):
    checks=result["checks"]
    def add(name,status):
        checks.append(dict(rule=name,status=status))
    def state():
        statuses={c["status"] for c in checks}
        if "NEEDS_CORRECTION" in statuses:
            return "NEEDS_CORRECTION"
        return "UNVERIFIED" if "UNVERIFIED" in statuses else "READY"
    technical=state()
    reviews=["visual_review","composition_review"]
    if document:
        reviews.append("document_review")
    elif item.get("transparent_background"):
        reviews.append("transparent_background_review")
    if not document or "specification" in item:
        s=item.get("specification") or {}
        ok=(valid_url(s.get("source_url")) and valid_date(s.get("checked_at"),config["readiness_policy"]["specification_max_age_days"])
            and s.get("source_type") in ("secondary","official") and s.get("verified") is True
            and all(isinstance(item.get(k),str) and item[k].strip() and item[k]==s.get(k) for k in ("platform","placement")))
        add("specification.current","PASS" if ok else "UNVERIFIED")
        if s.get("source_type")=="secondary":
            reviews.append("platform_preview")
        result["specification"]=s
    for key in sorted(set(reviews).union(k for k in item if k.endswith("_review") or k=="platform_preview")):
        r=item.get(key) or {}
        result[key]=r or "UNVERIFIED"
        add(key,review(r,result["sha256"]))
        if key in ("composition_review","document_review"):
            names=config["composition_preflight"]["required_checks"] if key=="composition_review" else config["document_checks"]
            for name in names:
                status=r.get("checks",{}).get(name)
                add(key+"."+name,{"PASS":"PASS","FAIL":"NEEDS_CORRECTION"}.get(status,"UNVERIFIED"))
    result.update(technical_state="TECHNICALLY_VALID" if technical=="READY" else technical,readiness=state())
    result["visual_state"]="VISUALLY_APPROVED" if review(item.get("visual_review"),result["sha256"])=="PASS" else "UNVERIFIED"
    return result
