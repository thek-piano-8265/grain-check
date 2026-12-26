"""docs/writeup_source.md + results/runs.csv -> docs/WRITEUP.md and docs/grain_check_writeup.pdf (two pages)

    python make_writeup.py            refuses while set 2 has not been run
    python make_writeup.py --set1     only set 1 has been run; says so
    python make_writeup.py --draft    marks the open figures, for checking the layout
"""
import csv, html, os, re, subprocess, sys, tempfile
from score import SETS, score

H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "docs"); draft = "--draft" in sys.argv; one = "--set1" in sys.argv
rows = [r for r in csv.DictReader(open(os.path.join(H, "results", "runs.csv"), encoding="utf-8")) if r["case"] in SETS[2]]
got = score(rows); full = all(m in got and got[m]["run"] == len(SETS[2]) for m in ("workflow", "baseline"))
if not full and not draft and not one: sys.exit("Set 2 has not been run on every packet. Use --draft to look at the layout.")
v = dict.fromkeys(("S2_CAUGHT", "S2_FALSE", "S2_RIGHT", "S2_CREDITS", "S2_REASON", "S2_BASEREASON", "S2_BASE", "S2_BASEFALSE", "S2_BASERIGHT"), "[open]")
if full:
    w, b = got["workflow"], got["baseline"]; of = lambda x, n: f"{x} of {n}"
    v = dict(S2_CAUGHT=of(*w["caught"]), S2_REASON=of(*w["right_reason"]), S2_BASEREASON=of(*b["right_reason"]), S2_FALSE=of(len(w["false_flags"]), w["clean"]), S2_RIGHT=of(w["right_answer"], w["run"]), S2_CREDITS=str(round(w["credits"] / w["run"])),
             S2_BASE=of(*b["caught"]), S2_BASEFALSE=of(len(b["false_flags"]), b["clean"]), S2_BASERIGHT=of(b["right_answer"], b["run"]))
para = os.path.join(D, "SET2_PARAGRAPH.md"); v["S2_PARAGRAPH"] = open(para, encoding="utf-8").read().strip() if os.path.exists(para) else "[open]"
if full and v["S2_PARAGRAPH"] == "[open]": sys.exit("Write docs/SET2_PARAGRAPH.md first: what set 2 showed.")
s = open(os.path.join(D, "writeup_source.md"), encoding="utf-8").read()
if one:  # only set 1 has been run: leave the set 2 columns out and say why
    s = "\n".join("|".join(l.split("|")[:4]) + "|" if l.startswith("|") else l for l in s.split("\n"))
    a = "For each set, the packets and the answer each should get were committed before the first run (`7826dd2`, `e366a50`)"; assert a in s
    s = s.replace(a, "The packets and the answer each should get were committed before the first run (`7826dd2`)")
    v["S2_PARAGRAPH"] = "**Version 2 is built but not proven.** Its 22 new packets and their expected answers were committed on 24 December (`e366a50`). Our Playground credits ran out before we could run them, so we do not know yet whether these changes hold."
s = re.sub(r"\{\{(\w+)\}\}", lambda m: v[m[1]], s)
if full: open(os.path.join(D, "WRITEUP.md"), "w", encoding="utf-8", newline="\n").write(s)

ink = lambda t: re.sub(r"`(.+?)`", r"<code>\1</code>", re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(t, quote=False)))
out = []
for blk in re.split(r"\n\s*\n", s.strip()):
    L = blk.split("\n")
    if L[0].startswith("#"): n = len(L[0]) - len(L[0].lstrip("#")); out.append(f"<h{n}>{ink(L[0].lstrip('# '))}</h{n}>")
    elif L[0].startswith("|"):
        c = [[ink(x.strip()) for x in l.strip("|").split("|")] for l in L if not re.match(r"^[|\-]+$", l)]
        out.append("<table><tr>" + "".join(f"<th>{x}</th>" for x in c[0]) + "</tr>" + "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in c[1:]) + "</table>")
    elif L[0].startswith("!["): m = re.match(r"!\[(.+?)\]\((.+?)\)", L[0]); out.append(f'<figure><img src="{m[2]}"><figcaption>{ink(m[1])}</figcaption></figure>')
    elif L[0].startswith("- "): out.append("<ul>" + "".join(f"<li>{ink(x[2:])}</li>" for x in L) + "</ul>")
    elif re.match(r"\d\. ", L[0]): out.append("<ol>" + "".join(f"<li>{ink(x[3:])}</li>" for x in L) + "</ol>")
    else: out.append("<p>" + "<br>".join(map(ink, L)) + "</p>")
css = """@page { size: A4; margin: 15mm 17mm 13mm } body { font: 10.4pt/1.36 Cambria, Georgia, serif; color: #1d2433; margin: 0 } h1 { font-size: 23pt; margin: 0 0 1mm; line-height: 1 } h2 { font-size: 11.5pt; margin: 3.6mm 0 1mm; break-after: avoid }
p { margin: 0 0 1.9mm } h1 + p { font: 9pt/1.45 "Segoe UI", sans-serif; color: #535c6b } ul, ol { margin: 0 0 1.9mm; padding-left: 4.6mm } li { margin-bottom: .9mm } ol { font-size: 8.6pt } code { font: 8.6pt Consolas, monospace }
table { border-collapse: collapse; width: 100%; margin: 1.5mm 0 2.5mm; font: 8.8pt/1.35 "Segoe UI", sans-serif; break-inside: avoid; font-variant-numeric: tabular-nums } th, td { text-align: left; padding: 1.2mm 2mm; border-bottom: .3mm solid #cfd6cd } th { color: #535c6b; font-weight: 600 } td:nth-child(2), td:nth-child(4) { font-weight: 700 } figure { margin: 3mm 0 3mm; break-inside: avoid } figure img { display: block; width: 100%; border: .3mm solid #cfd6cd } figcaption { font: 8.4pt \"Segoe UI\", sans-serif; color: #535c6b; margin-top: 1mm }"""
name = "writeup_draft" if draft else "grain_check_writeup"; tmp = os.path.join(D, name + ".html"); pdf = os.path.join(D, name + ".pdf")
open(tmp, "w", encoding="utf-8").write(f"<!doctype html><html lang=en><meta charset=utf-8><title>Grain Check</title><style>{css}</style><body>{''.join(out)}</body></html>")
subprocess.run([r"C:\Program Files\Google\Chrome\Application\chrome.exe", "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--user-data-dir=" + os.path.join(tempfile.gettempdir(), "grain_check_pdf"), "--print-to-pdf=" + pdf, "file:///" + tmp.replace("\\", "/")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=0x08000000)
os.remove(tmp)
from pypdf import PdfReader
n = len(PdfReader(pdf).pages); print(pdf, n, "pages"); assert n <= 2, "longer than two pages"
