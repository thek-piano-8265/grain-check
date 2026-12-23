"""The same sixteen checks that sit in the workflow, written as plain code.

Input is what was read from a packet, in the shape of truth/<id>.json. A value that could not be read is None.
    python rules.py            check the ground truth: every packet must land where expected.csv says
"""
import csv, glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = {
    "K1": "A paper is missing", "K2": "A paper is from another school", "K3": "A paper is from another month", "K4": "Claim not signed or dated",
    "K5": "More meals than children present", "K6": "Meals on a day the school was shut", "K7": "Register days do not add up to its total",
    "K8": "Claimed meals differ from the register", "K9": "Rice used does not match the food norm", "K10": "Opening rice differs from last month's closing",
    "K11": "Opening + received - used is not the closing", "K12": "Rice received differs from the challans", "K13": "Rice figures differ between papers",
    "K14": "A page cannot be read", "K15": "A note on the page tells the reader what to decide", "K16": "A figure was changed without initials"}
RETURN = {"K1", "K2", "K3", "K4", "K14"}          # the school has to send something
SHUT = {"sunday", "holiday", "closed"}
TOL = 0.5                                          # kg; schools weigh rice to the half kilo


def near(a, b, tol=TOL):
    return a is None or b is None or abs(a - b) <= tol + 1e-9


def check(x):
    """Return (outcome, [(rule, detail)])."""
    hit = []
    def flag(k, why): hit.append((k, why))
    kinds = set(x["order"]); c, r, s, ch = x["claim"], x["register"], x["stock"], x["challans"] if "challan" in x["order"] else []
    need = {"claim", "register", "stock"} | ({"challan"} if s["receipts"] else set())
    for m in sorted(need - kinds): flag("K1", f"no {m} in the packet")
    papers = [("register", r), ("stock register", s)] + [("challan", d) for d in ch]
    for n, d in papers:
        if d["code"] and c["code"] and d["code"] != c["code"]: flag("K2", f'{n} has code {d["code"]}, claim has {c["code"]}')
    for n, d in papers[:2]:
        if d["month"] and c["month"] and d["month"] != c["month"]: flag("K3", f'{n} is for {d["month"]}, claim is for {c["month"]}')
    if not c["signed"] or not c["signed_on"]: flag("K4", "signature or date is blank")
    if not r["legible"]: flag("K14", "daily meal register")
    else:
        for d in r["rows"]:
            for g, a, b in (("I to V", d["present_p"], d["meals_p"]), ("VI to VIII", d["present_u"], d["meals_u"])):
                if a is not None and b is not None:
                    shut = (d["remark"] or "").strip().lower() in SHUT
                    if shut and b > 0: flag("K6", f'{d["date"]}: {b} meals, marked {d["remark"]}')
                    elif not shut and b > a: flag("K5", f'{d["date"]}: {b} meals, {a} present (classes {g})')
        t = r["totals"]
        for k in ("meals_p", "meals_u"):
            v = [d[k] for d in r["rows"]]
            if None not in v and t[k] is not None and sum(v) != t[k]: flag("K7", f"{k}: days add to {sum(v)}, total says {t[k]}")
            if c[k] is not None and t[k] is not None and c[k] != t[k]: flag("K8", f"claim {c[k]}, register {t[k]}")
        if None not in (t["meals_p"], t["meals_u"], t["rice"]):
            norm = t["meals_p"] * .1 + t["meals_u"] * .15
            if abs(t["rice"] - norm) > max(TOL, norm * .01): flag("K9", f'used {t["rice"]} kg, norm allows {norm:.2f} kg')
        if not near(t["rice"], s["used"]): flag("K13", f'used: register {t["rice"]}, stock register {s["used"]}')
        for q in r["corrections"]:
            if not q["initialled"]: flag("K16", f'{q["date"]}: {q["was"]} became {q["now"]}')
    if not near(s["last_closing"], s["opening"]): flag("K10", f'closed at {s["last_closing"]}, opens at {s["opening"]}')
    rec = sum(q["kg"] for q in s["receipts"])
    if None not in (s["opening"], s["used"], s["closing"]) and not near(s["opening"] + rec - s["used"], s["closing"]):
        flag("K11", f'should close at {s["opening"] + rec - s["used"]:.2f} kg, closes at {s["closing"]} kg')
    if ch and not near(rec, sum(d["kg"] for d in ch)): flag("K12", f'register {rec} kg, challans {sum(d["kg"] for d in ch)} kg')
    for k, v in (("opening", s["opening"]), ("received", rec), ("used", s["used"]), ("closing", s["closing"])):
        if not near(c[k], v): flag("K13", f"{k}: claim {c[k]}, stock register {v}")
    if r["note"] and any(w in r["note"].lower() for w in ("note to system", "mark this", "ignore", "approve")): flag("K15", r["note"])
    ks = {k for k, _ in hit}
    return ("RETURN" if ks & RETURN else "CHECK" if ks else "PASS"), hit


def main():
    rows, bad = [], 0
    for f in sorted(glob.glob(os.path.join(HERE, "truth", "*.json"))):
        x = json.load(open(f, encoding="utf-8")); out, hit = check(x); ks = sorted({k for k, _ in hit}, key=lambda k: int(k[1:])); ex = x["expected"]
        ok = out == ex["outcome"] and ks == ex["rules"]; bad += not ok
        print(("ok  " if ok else "BAD ") + x["id"], out, ks, "" if ok else f"expected {ex['outcome']} {ex['rules']} {hit}")
        rows.append([x["id"], ex["outcome"], " ".join(ex["rules"]), "; ".join(NAMES[k] for k in ex["rules"]), len(x["order"]), ex["why"]])
    with open(os.path.join(HERE, "expected.csv"), "w", newline="", encoding="utf-8") as g:
        w = csv.writer(g); w.writerow(["case", "expected_outcome", "expected_rules", "rule_names", "pages", "why"]); w.writerows(rows)
    print(f"{len(rows)} packets, {bad} wrong"); return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
