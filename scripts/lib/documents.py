import zipfile, re
from pathlib import PurePosixPath
from defusedxml import ElementTree as ET

def safe_zip(z):
    entries=z.infolist()
    if len(entries)>5000 or sum(i.file_size for i in entries)>300_000_000:
        raise ValueError("Archive exceeds inspection budget")
    seen=set()
    for i in entries:
        p=PurePosixPath(i.filename)
        if (p.is_absolute() or ".." in p.parts or ":" in i.filename or "\\" in i.filename
            or (i.external_attr>>16)&0o170000==0o120000 or i.flag_bits&1
            or str(p).casefold() in seen):
            raise ValueError("Unsafe, duplicate or encrypted archive entry")
        seen.add(str(p).casefold())
    if z.testzip():
        raise ValueError("CRC error")

def inspect_doc(path):
    fmt=path.suffix[1:].upper()
    flags=set()
    units=0
    if fmt=="PDF":
        from pypdf import PdfReader
        if not path.read_bytes().startswith(b"%PDF-"):
            raise ValueError("Invalid PDF header")
        doc=PdfReader(path,strict=True)
        if doc.is_encrypted:
            raise ValueError("Encrypted PDF")
        units=len(doc.pages)
        root=doc.trailer["/Root"]
        for k in ("/OpenAction","/AA","/AF"):
            if k in root:
                flags.add(k)
        names=root.get("/Names",{})
        for k in ("/JavaScript","/EmbeddedFiles"):
            if k in names:
                flags.add(k)
        for page in doc.pages:
            if min(page.mediabox.width,page.mediabox.height)<=0:
                raise ValueError("Invalid page geometry")
            if "/AA" in page:
                flags.add("Page action")
            for ref in page.get("/Annots",[]):
                annotation=ref.get_object()
                if "/A" in annotation or "/AA" in annotation or annotation.get("/Subtype")=="/FileAttachment":
                    flags.add("Annotation action or attachment")
    else:
        main,tag,mime={"DOCX":("word/document.xml","document","wordprocessingml.document"),
                       "XLSX":("xl/workbook.xml","workbook","spreadsheetml.sheet"),
                       "PPTX":("ppt/presentation.xml","presentation","presentationml.presentation")}[fmt]
        with zipfile.ZipFile(path) as z:
            safe_zip(z)
            if mime+".main+xml" not in z.read("[Content_Types].xml").decode("utf-8-sig"):
                raise ValueError("Unexpected document content type")
            if ET.fromstring(z.read(main)).tag.split("}")[-1]!=tag:
                raise ValueError("Unexpected root")
            for n in z.namelist():
                if re.search(r"vbaProject|/embeddings/|externalLinks|activeX|oleObject",n,re.I):
                    flags.add("Embedded or active content")
                if not n.endswith((".xml",".rels")):
                    continue
                tree=ET.fromstring(z.read(n))
                if n==main and fmt=="DOCX":
                    units=sum(1 for node in tree.iter() if node.tag.endswith("}p"))
                if re.fullmatch(r"xl/worksheets/sheet\d+\.xml|ppt/slides/slide\d+\.xml",n):
                    units+=1
                for node in tree.iter():
                    if node.get("TargetMode","").lower()=="external":
                        flags.add("External link")
                    if node.tag.endswith("}f") and re.search(r"\[|WEBSERVICE\(|HYPERLINK\(|RTD\(",node.text or "",re.I):
                        flags.add("Formula requires review")
    if not units:
        raise ValueError("Empty document")
    return dict(format=fmt,units=units,flags=sorted(flags))
