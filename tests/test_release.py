import sys, unittest, tempfile, json, hashlib, zipfile
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import brandingoal as bg
from PIL import Image
from pypdf import PdfWriter

class Release(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir=Path(tmp.name)
        self.file=self.dir/"test.png"
        self.manifest=self.dir/"m.json"
        self.today=datetime.now(timezone.utc).date()
        Image.new("RGB",(32,32),"red").save(self.file)
        self.review=dict(status="PASS",reviewer="fixture",reviewer_type="human",
                         checked_at=str(self.today),reviewed_sha256=self.digest())
        self.item=dict(path="test.png",format="PNG",dimensions_px=[32,32],aspect_ratio=[1,1],
                       max_bytes=5000,transparent_background=False,platform="test",placement="feed",
                       visual_review=self.review,composition_review=dict(self.review,checks=dict.fromkeys(
                       bg.load_config()["composition_preflight"]["required_checks"],"PASS")),
                       specification=dict(platform="test",placement="feed",source_type="official",verified=True,
                       source_url="https://example.test/spec",checked_at=str(self.today)))

    def digest(self):
        return hashlib.sha256(self.file.read_bytes()).hexdigest()

    def run_audit(self,*extra):
        self.manifest.write_text(json.dumps(dict(schema_version=1,project="fixture",assets=[self.item,*extra])))
        return bg.audit(self.manifest)

    def expect(self,state):
        self.assertEqual(self.run_audit()["overall_readiness"],state)

    def test_valid_fixture(self):
        self.expect("READY")

    def test_mixed_batch(self):
        (self.dir/"bad.png").write_bytes(b"invalid")
        result=self.run_audit(dict(path="missing.jpg"),dict(path="bad.png"),dict(path="../file"))
        self.assertEqual([i["readiness"] for i in result["assets"]],["READY"]+["NEEDS_CORRECTION"]*3)

    def test_changed_pixels(self):
        Image.new("RGB",(32,32),"blue").save(self.file)
        self.expect("UNVERIFIED")

    def test_evidence(self):
        for k,v in [("checked_at","invalid"),("checked_at",str(self.today+timedelta(days=1))),
                    ("reviewer","  "),("reviewer_type","model"),("reviewed_sha256","0"*64)]:
            with self.subTest(k=k,v=v):
                self.item["visual_review"]=dict(self.review,**{k:v})
                self.expect("UNVERIFIED")

    def test_composition_future(self):
        self.item["composition_review"]["checked_at"]="2999-01-01"
        self.expect("UNVERIFIED")

    def test_source(self):
        original=self.item["specification"]
        for k,v in [("checked_at",str(self.today-timedelta(days=31))),("source_url","x"),
                    ("placement","other"),("source_type","secondary"),("verified",False)]:
            self.item["specification"]=dict(original,**{k:v})
            self.expect("UNVERIFIED")

    def test_failed_review(self):
        for k in ["visual_review","composition_review","platform_preview","transparent_background_review"]:
            old=self.item.copy()
            self.item[k]={"status":"FAIL"}
            self.expect("NEEDS_CORRECTION")
            self.item=old

    def test_secondary(self):
        self.item["specification"]["source_type"]="secondary"
        self.item["platform_preview"]=dict(self.review)
        self.expect("READY")
        self.item["platform_preview"]["checked_at"]="2999-01-01"
        self.expect("UNVERIFIED")

    def test_alpha(self):
        Image.new("RGBA",(32,32),(1,1,1,80)).save(self.file)
        for key in ["composition_review","visual_review"]:
            self.item[key]["reviewed_sha256"]=self.digest()
        self.item["transparent_background"]=True
        self.expect("UNVERIFIED")
        self.item["transparent_background_review"]=dict(self.review)
        self.expect("READY")

    def test_svg(self):
        (self.dir/"unsafe.svg").write_text('<svg viewBox="0 0 32 32" onload="x"/>')
        self.item.update(path="unsafe.svg",format="SVG")
        self.expect("NEEDS_CORRECTION")

    def test_formats(self):
        for fmt in ("JPEG","WEBP","GIF","PNG"):
            p=self.dir/("img."+fmt.lower())
            Image.new("RGB",(32,32),"blue").save(p,fmt)
            self.assertEqual(bg.image_info(p)["format"],fmt)

    def test_pdf(self):
        out=self.dir/"test.pdf"
        w=PdfWriter()
        w.add_blank_page(width=300,height=300)
        w.write(out)
        self.item=dict(path=out.name,format="PDF",units=1)
        self.expect("UNVERIFIED")
        self.item["units"]=2
        self.expect("NEEDS_CORRECTION")

    def test_contrast(self):
        self.assertEqual(bg.contrast("000000","ffffff")["ratio"],21)
        self.assertFalse(bg.contrast("ffffff","eeeeee")["ordinary"])

    def test_compare(self):
        p=self.dir/"other.png"
        im=Image.new("RGB",(32,32),"red")
        im.putpixel((2,3),(0,0,0))
        im.save(p)
        self.assertEqual(bg.compare(self.file,p)["first_frame_bounds"],(2,3,3,4))

    def test_package(self):
        folder=self.dir/"final"
        folder.mkdir()
        (folder/"test.png").write_bytes(self.file.read_bytes())
        out=self.dir/"test.zip"
        self.assertEqual(bg.package(folder,out)["entries"]["test.png"]["sha256"],self.digest())
        with self.assertRaises(FileExistsError):
            bg.package(folder,out)

    def test_schema(self):
        with self.assertRaises(ValueError):
            bg.validate("asset-manifest",dict(schema_version=1,project=" ",assets=[]))
        with self.assertRaises(ValueError):
            bg.validate("review",dict(status="PASS"))
        bad=bg.read(ROOT/"assets/templates/brand-tokens.json")
        bad["semantic"]["ink"]="unknown"
        with self.assertRaises(ValueError):
            bg.validate("brand-tokens",bad)

    def test_untrusted_archive(self):
        from lib.documents import safe_zip
        out=self.dir/"bad.zip"
        with zipfile.ZipFile(out,"w") as z:
            z.writestr("../out","test")
        with zipfile.ZipFile(out) as z,self.assertRaises(ValueError):
            safe_zip(z)

    def test_tool_contracts(self):
        contracts=bg.read(ROOT/"config/tool-routing.json")
        self.assertEqual(set(contracts),{"Google Drive","Product Design","imagegen","Creative Production","Visualize","PDF","Documents","Presentations","Spreadsheets"})
        for v in contracts.values():
            for k in ["skill","input","output","fallback","stop","procedure"]:
                self.assertTrue(v[k].strip())

    def test_human_approval(self):
        bg.validate("review",self.review)
        with self.assertRaises(ValueError):
            bg.validate("review",dict(self.review,checked_at="2999-01-01"))

    def test_legacy_entrypoint(self):
        import brandkit
        self.run_audit()
        self.assertEqual(brandkit.audit(self.manifest)["overall_readiness"],"READY")

    def test_document_approval(self):
        out=self.dir/"proof.pdf"
        w=PdfWriter()
        w.add_blank_page(width=300,height=300)
        w.write(out)
        digest=hashlib.sha256(out.read_bytes()).hexdigest()
        r=dict(self.review,reviewed_sha256=digest)
        self.item=dict(path=out.name,format="PDF",visual_review=r,
                       composition_review=dict(self.item["composition_review"],reviewed_sha256=digest),
                       document_review=dict(r,checks=dict.fromkeys(bg.load_config()["document_checks"],"PASS")))
        self.expect("READY")
        self.item["document_review"]["checks"]["accessibility"]="FAIL"
        self.expect("NEEDS_CORRECTION")
