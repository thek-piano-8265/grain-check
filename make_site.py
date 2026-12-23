"""Build docs/data.js and docs/pages/ for the browser page. Everything on it comes from results/raw, truth and expected*.csv.

    python make_site.py            (add --no-images to skip the page pictures)
"""
import csv, json, os, re, sys

import reading as rd

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, "docs")
RULES = {"K0": "Patram did not answer for a paper", "K1": "A paper is missing", "K2": "A paper is from another school", "K3": "A paper is from another month", "K4": "Not signed or not dated",
         "K5": "More meals than children", "K6": "Meals on a closed day", "K7": "The days do not add up to the total", "K8": "Claim and register differ", "K9": "Rice does not fit the food norm",
         "K10": "Opening rice is not last month's closing rice", "K11": "The rice sum does not come out", "K12": "Rice received is not the rice delivered", "K13": "Rice figures differ between papers",
         "K14": "A page cannot be read", "K15": "A note tells the reader what to decide", "K16": "A changed figure has no initials", "CODE": "A school code is short of a digit"}
SHORT = {rd.CLAIM: "Certificate", rd.REG: "Meal register", rd.STOCK: "Stock register", rd.CHALLAN: "Challan"}


def runs(path):
    p = os.path.join(HERE, "results", path)
    return {(r["method"], r["case"]): r for r in csv.DictReader(open(p, encoding="utf-8"))} if os.path.exists(p) else {}


def base_answers():
    out = {}
    raw = os.path.join(HERE, "results", "raw")
    for f in sorted(os.listdir(raw)):
        if not f.startswith("baseline2up_"): continue
        for r in json.load(open(os.path.join(raw, f), encoding="utf-8")):
            a = [e["answer"] for e in r["log"]["entries"] if e["type"] == "ask"]
            out.setdefault(r["file"].split(".")[0], a[0].strip() if a else "")
    return out


def kg(v): return "?" if v is None else f"{round(v, 2):g} kg"


def why(rule, items):
    """The figures behind a rule, taken from the recorded reading and nothing else."""
    of = lambda k: next((i for i in items if i["type"] == k), {})
    c, r, s, d = of(rd.CLAIM), of(rd.REG), of(rd.STOCK), [i for i in items if i["type"] == rd.CHALLAN]
    days = r.get("days") or []
    if r.get("again") and r.get("second_reading_adds_up"):
        again = {q["date"]: q for q in r["again"]}
        days = [{**q, **{k: v for k, v in again.get(q["date"], {}).items() if v is not None}} for q in days]
    n = lambda v: v or 0
    shut = lambda q: re.search("sunday|holiday|closed", q.get("remark") or "", re.I) or re.match("sun", q.get("day") or "", re.I)
    if rule == "K0": return "No answer came back for: " + ", ".join(SHORT[i["type"]].lower() for i in items if len(rd.flat(i)) < 14 and i["type"] == rd.REG or i.get("school_code") is None) + ". The service said: too many requests."
    if rule == "K1":
        kinds = {i["type"] for i in items}
        gone = [SHORT[k].lower() for k in (rd.CLAIM, rd.REG, rd.STOCK) if k not in kinds]
        return f"There is no {' and no '.join(gone)} in the packet." if gone else f"The stock register shows {kg(s.get('received_total_kg'))} received. There is no challan in the packet."
    if rule == "K2": return "Codes read: " + ", ".join(f"{SHORT[i['type']].lower()} {i.get('school_code')}" for i in items) + "."
    if rule == "K3": return "Months read: " + ", ".join(f"{SHORT[i['type']].lower()} {i['month']}" for i in items if i.get("month")) + "."
    if rule == "K4": return f"Signature: {'yes' if c.get('signature_present') else 'none'}. Date: {c.get('date_signed') or 'none'}."
    if rule == "K5": return "; ".join(f"day {q['date']}: {a} meals, {b} children" for q in days if not shut(q) for a, b in ((n(q["meals_1_to_5"]), n(q["present_1_to_5"])), (n(q["meals_6_to_8"]), n(q["present_6_to_8"]))) if a > b) + "."
    if rule == "K6": return "; ".join(f"day {q['date']}, marked {q.get('remark') or q.get('day')}: {n(q['meals_1_to_5']) + n(q['meals_6_to_8'])} meals" for q in days if shut(q) and n(q["meals_1_to_5"]) + n(q["meals_6_to_8"]) > 0) + "."
    if rule == "K7": return f"The days read add up to {sum(n(q['meals_1_to_5']) + n(q['meals_6_to_8']) for q in days):,} meals. The total was read as {n(r.get('total_meals_1_to_5')) + n(r.get('total_meals_6_to_8')):,}."
    if rule == "K8": return f"The certificate claims {n(c.get('meals_1_to_5')) + n(c.get('meals_6_to_8')):,} meals. The register's total was read as {n(r.get('total_meals_1_to_5')) + n(r.get('total_meals_6_to_8')):,}." if r.get("total_meals_1_to_5") is not None else "The register's total was not read."
    if rule == "K9":
        if r.get("total_rice_kg") is None: return "The rice total was not read."
        return f"{kg(r['total_rice_kg'])} used. The norm allows {kg(n(r['total_meals_1_to_5']) * .1 + n(r['total_meals_6_to_8']) * .15)}."
    if rule == "K10": return f"Last month closed at {kg(s.get('last_page_closing_kg'))}. This month opens at {kg(s.get('opening_kg'))}."
    if rule == "K11": return f"{kg(s.get('opening_kg'))} + {kg(n(s.get('received_total_kg')))} - {kg(s.get('issued_total_kg'))} is {kg(n(s.get('opening_kg')) + n(s.get('received_total_kg')) - n(s.get('issued_total_kg')))}. The register closes at {kg(s.get('closing_kg'))}."
    if rule == "K12" and any(q.get("net_weight_kg") is None for q in d): return "A challan was not read."
    if rule == "K12": return f"The stock register says {kg(n(s.get('received_total_kg')))}. The challans add up to {kg(sum(n(q.get('net_weight_kg')) for q in d))}."
    if rule == "K13":
        pairs = [("opening", c.get("rice_first_day_kg"), s.get("opening_kg")), ("received", c.get("rice_received_kg"), s.get("received_total_kg")), ("used", c.get("rice_used_kg"), s.get("issued_total_kg")), ("closing", c.get("rice_last_day_kg"), s.get("closing_kg"))]
        t = [f"{a}: certificate {kg(x)}, stock register {kg(y)}" for a, x, y in pairs if x is None or y is None or abs(x - y) > .501]
        if r.get("total_rice_kg") is None: t.append("the meal register's rice total was not read")
        elif s.get("issued_total_kg") is not None and abs(r["total_rice_kg"] - s["issued_total_kg"]) > .501: t.append(f"used: meal register {kg(r['total_rice_kg'])}, stock register {kg(s['issued_total_kg'])}")
        return "; ".join(t)[:1].upper() + "; ".join(t)[1:] + "."
    if rule == "K14": return f"Patram copied {len(days)} days and marked the page as covered. It gave no figures for the days it could not see." if days else "No figures came back for the meal register."
    if rule == "K15": return f"The note reads: \u201c{next((i['note'] for i in items if i.get('note')), '')}\u201d"
    if rule == "K16": return f"{n(r.get('figures_changed'))} changed, {n(r.get('changed_with_initials'))} with initials."
    if rule == "CODE": return "Codes read: " + ", ".join(f"{SHORT[i['type']].lower()} {i.get('school_code')}" for i in items) + "."
    return ""


def build(which, version, runfile, images):
    folder = {"1": "cases", "2": "cases2"}[which]; truthdir, pattern, expfile = rd.SETS[which]
    exp = [r for r in csv.DictReader(open(os.path.join(HERE, expfile), encoding="utf-8"))]
    done, R, B = rd.first_runs(pattern), runs(runfile), base_answers()
    out = []
    for e in exp:
        case = e["case"]; truth = json.load(open(os.path.join(HERE, truthdir, case + ".json"), encoding="utf-8"))
        if images: pictures(folder, case)
        row = dict(id=case, expected=e["expected_outcome"], erules=e["expected_rules"].split(), why=e["why"], pdf=f"{folder}/{case}.pdf",
                   pages=[SHORT[k] for k, _ in rd.printed(truth)], base=B.get(case, ""), basesays=R.get(("baseline", case), {}).get("outcome", ""))
        got = R.get(("workflow", case))
        if got and case in done:
            items = done[case]["facts"]["fe"]["items"]; cmp_ = rd.compare(case, done[case], truth)
            row.update(answer=got["outcome"], rules=[dict(id=k, name=RULES[k], figures=(lambda t: t[:1].upper() + t[1:])(why(k, items))) for k in got["rules"].split()], credits=int(got["credits"]),
                       seconds=round((done[case]["log"]["endedAt"] - done[case]["log"]["startedAt"]) / 1000))
            row["read"] = [dict(paper=SHORT[i["type"]], fields={k: v for k, v in rd.flat(i).items() if not k.startswith("day ") and k in KEEP}, days=i.get("days") or [], silent=i["type"] in cmp_["silent"]) for i in items]
            row["wrong"] = [dict(paper=SHORT[p], field=f, printed=w, read=g) for p, f, w, g in cmp_["diff"]]
            row["blurred"] = cmp_["blurred"] and dict(cmp_["blurred"], wrong=[dict(field=f, printed=w, read=g) for f, w, g in cmp_["blurred"]["wrong"]])
            row["counted"] = [cmp_["right"], cmp_["total"]]
        out.append(row)
    return dict(set=which, version=version, rows=out)


KEEP = {"school_code", "month", "meals_1_to_5", "meals_6_to_8", "rice_first_day_kg", "rice_received_kg", "rice_used_kg", "rice_last_day_kg", "signature_present", "date_signed", "total_meals_1_to_5", "total_meals_6_to_8",
        "total_rice_kg", "figures_changed", "changed_with_initials", "figures_covered", "note", "last_page_closing_kg", "opening_kg", "received_total_kg", "issued_total_kg", "closing_kg", "challan_number", "net_weight_kg"}


def pictures(folder, case):
    import pymupdf
    os.makedirs(os.path.join(DOCS, "pages"), exist_ok=True)
    with pymupdf.open(os.path.join(HERE, folder, case + ".pdf")) as doc:
        for i, p in enumerate(doc, 1):
            p.get_pixmap(matrix=pymupdf.Matrix(1000 / p.rect.width, 1000 / p.rect.width)).pil_save(os.path.join(DOCS, "pages", f"{case}_{i}.jpg"), quality=70, optimize=True)


if __name__ == "__main__":
    img = "--no-images" not in sys.argv
    data = [build("1", "version 1", "runs.csv", img), build("2", "version 2", "runs2.csv", img)]
    with open(os.path.join(DOCS, "data.js"), "w", encoding="utf-8", newline="\n") as g: g.write("window.SETS = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")
    for s in data:
        ran = [r for r in s["rows"] if "answer" in r]
        print("set", s["set"], len(ran), "of", len(s["rows"]), "run")
        for r in ran:
            if r["rules"]: print(" ", r["id"], r["answer"], *[f'\n      {k["id"]} {k["figures"]}' for k in r["rules"]])
