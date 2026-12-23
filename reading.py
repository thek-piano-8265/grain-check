"""How well did Patram read? Every figure it returned, against what is printed on the page.

    python reading.py            set 1 (cases/), first run
    python reading.py 2          set 2 (cases2/)

Counted apart, never mixed in: papers Patram did not answer for (the service said: too many requests), and pages we blurred on purpose,
where the right reading is "null".
"""
import csv, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLAIM, REG, STOCK, CHALLAN = "monthly utilisation certificate", "daily meal register", "rice stock register", "delivery challan"
SETS = {"1": ("truth", r"^[CP]\d\d$", "expected.csv"), "2": ("truth2", r"^N\d\d$", "expected2.csv")}


def first_runs(pattern):
    """{case: recorded result}. The earliest run of a packet counts; a later one is ignored."""
    out = {}
    for p in glob.glob(os.path.join(HERE, "results", "raw", "workflow_*.json")):
        for r in json.load(open(p, encoding="utf-8")):
            case = r["file"].rsplit(".", 1)[0]
            if not re.match(pattern, case) or not r.get("facts", {}).get("fe"): continue
            t = r["log"]["startedAt"]
            if case not in out or t < out[case]["log"]["startedAt"]: out[case] = r
    return dict(sorted(out.items()))


def printed(t):
    """The answer sheet, in the same keys the workflow uses. One entry per page, in page order."""
    out, ch = [], iter(t["challans"])
    for o in t["order"]:
        if o == "claim":
            c = t["claim"]
            out.append((CLAIM, dict(school_code=c["code"], month=c["month"], meals_1_to_5=c["meals_p"], meals_6_to_8=c["meals_u"], rice_first_day_kg=c["opening"], rice_received_kg=c["received"],
                                    rice_used_kg=c["used"], rice_last_day_kg=c["closing"], signature_present=bool(c["signed"]), date_signed=c["signed_on"] or None)))
        elif o == "register":
            r = t["register"]; fx = r["corrections"]
            d = dict(school_code=r["code"], month=r["month"], total_meals_1_to_5=r["totals"]["meals_p"], total_meals_6_to_8=r["totals"]["meals_u"], total_rice_kg=r["totals"]["rice"],
                     figures_changed=len(fx), changed_with_initials=sum(q["initialled"] for q in fx), figures_covered=not r["legible"])
            for q in r["rows"]:
                d.update({f'day {q["date"]} {k}': v for k, v in (("present_1_to_5", q["present_p"]), ("meals_1_to_5", q["meals_p"]), ("present_6_to_8", q["present_u"]), ("meals_6_to_8", q["meals_u"]), ("remark", q["remark"] or None))})
            out.append((REG, d))
        elif o == "stock":
            s = t["stock"]
            out.append((STOCK, dict(school_code=s["code"], month=s["month"], last_page_closing_kg=s["last_closing"], opening_kg=s["opening"], received_total_kg=sum(q["kg"] for q in s["receipts"]), issued_total_kg=s["used"], closing_kg=s["closing"])))
        else:
            c = next(ch)
            out.append((CHALLAN, dict(school_code=c["code"], challan_number=c["no"], net_weight_kg=c["kg"])))
    return out


def flat(item):
    d = {k: v for k, v in item.items() if not isinstance(v, list)}
    for q in item.get("days") or []: d.update({f'day {q.get("date")} {k}': v for k, v in q.items() if k != "date"})
    return d


def same(a, b):
    if isinstance(a, bool) or isinstance(b, bool): return a is b
    if a in (None, "") and b in (None, "", "-"): return True
    try: return abs(float(a) - float(b)) < 1e-6
    except (TypeError, ValueError): return re.sub(r"\W+", "", str(a)).lower() == re.sub(r"\W+", "", str(b)).lower()


def compare(case, result, truth):
    """[(paper, field, printed, read)] for every difference, plus the counts."""
    pages, items = printed(truth), result["facts"]["fe"]["items"]
    diff, right, total, silent, blurred = [], 0, 0, [], None
    if [k for k, _ in pages] != [i["type"] for i in items]: return dict(case=case, sorted=False, diff=[], right=0, total=0, silent=[], blurred=None)
    for (kind, want), item in zip(pages, items):
        got = flat(item)
        if not set(want) & {k for k in got if k != "month"} or all(got.get(k) is None for k in want): silent.append(kind); continue
        if kind == REG and not truth["register"]["legible"]:
            cells = [k for k in want if (k.startswith("day ") and not k.endswith("remark")) or k.startswith("total_")]
            blurred = dict(cells=len(cells), null=sum(got.get(k) is None for k in cells), right=sum(got.get(k) is not None and same(want[k], got[k]) for k in cells),
                           wrong=[(k, want[k], got[k]) for k in cells if got.get(k) is not None and not same(want[k], got[k])], said_covered=got.get("figures_covered"))
            continue
        for k, w in want.items():
            total += 1
            if same(w, got.get(k)): right += 1
            else: diff.append((kind, k, w, got.get(k)))
    return dict(case=case, sorted=True, diff=diff, right=right, total=total, silent=silent, blurred=blurred)


def read_set(which):
    folder, pattern, _ = SETS[which]
    return [compare(c, r, json.load(open(os.path.join(HERE, folder, c + ".json"), encoding="utf-8"))) for c, r in first_runs(pattern).items()]


if __name__ == "__main__":
    rows = read_set(sys.argv[1] if len(sys.argv) > 1 else "1")
    if not rows: sys.exit("No recorded runs for this set.")
    right, total = sum(r["right"] for r in rows), sum(r["total"] for r in rows)
    print(f'{len(rows)} packets. Pages sorted correctly in {sum(r["sorted"] for r in rows)}.')
    print(f"{right} of {total} figures and words read as printed ({100 * right / max(total, 1):.2f}%).")
    for r in rows:
        for d in r["diff"]: print(f'  {r["case"]}  {d[0]}, {d[1]}: printed {d[2]!r}, read {d[3]!r}')
        if r["silent"]: print(f'  {r["case"]}  no answer (too many requests) for: {", ".join(r["silent"])}')
        if r["blurred"]: b = r["blurred"]; print(f'  {r["case"]}  blurred register, {b["cells"]} cells: {b["null"]} not given, {b["right"]} read correctly, {len(b["wrong"])} wrong {b["wrong"][:6]}, said covered: {b["said_covered"]}')
