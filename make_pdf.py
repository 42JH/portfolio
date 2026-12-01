"""Rebuild Portfolio_LeeJaehun.pdf from the site itself: python make_pdf.py
Prints index.html + every project page with headless Edge (print CSS in style.css), then merges."""
import re, subprocess, sys, tempfile
from pathlib import Path
from pypdf import PdfWriter
from pypdf.generic import NameObject, TextStringObject

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
SITE = "https://42jh.github.io/portfolio/"
root = Path(__file__).resolve().parent
ids = re.findall(r"id: '(\w+)'", (root / "data.js").read_text(encoding="utf-8"))
pages = ["index.html"] + [f"project.html?p={i}" for i in ids]

tmp = Path(tempfile.mkdtemp())
out = PdfWriter()
for n, page in enumerate(pages):
    pdf = tmp / f"{n}.pdf"
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--force-prefers-reduced-motion",
                    "--no-pdf-header-footer", "--window-size=1280,1810", "--virtual-time-budget=8000", f"--user-data-dir={tmp / 'profile'}",
                    f"--print-to-pdf={pdf}", (root / "index.html").as_uri().replace("index.html", page)], check=True)
    out.append(str(pdf))

# local file:// links -> live site
for p in out.pages:
    for a in p.get("/Annots") or []:
        act = a.get_object().get("/A")
        if act and str(act.get("/URI", "")).startswith("file:"):
            rel = str(act["/URI"]).split("/portfolio/", 1)[1].split("#")[0].replace("index.html", "")
            act[NameObject("/URI")] = TextStringObject(SITE + rel)
out.write(sys.argv[1] if len(sys.argv) > 1 else root / "Portfolio_LeeJaehun.pdf")
print(len(out.pages), "pages")
