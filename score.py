"""Score real runs against expected.csv (set 1) and expected2.csv (set 2).

results/runs.csv has one line per packet and method, typed in from the Playground:
    method,case,outcome,rules,credits
    workflow,C01,PASS,,25
    baseline,C01,CHECK,,5
    python score.py            print the table for the write-up
    python score.py --selftest prove the arithmetic on made-up input (nothing is saved)
"""
import csv, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SETS = {n: {r["case"]: r for r in csv.DictReader(open(os.path.join(HERE, f), encoding="utf-8"))} for n, f in ((1, "expected.csv"), (2, "expected2.csv"))}
EXP = {**SETS[1], **SETS[2]}


def score(rows):
    out = {}
    for m in dict.fromkeys(r["method"] for r in rows):
        R = {r["case"]: r for r in rows if r["method"] == m}
        clean = [c for c in R if EXP[c]["expected_outcome"] == "PASS"]; bad = [c for c in R if c not in clean]
        silent = [c for c in bad if R[c]["outcome"] == "PASS"]
        out[m] = dict(run=len(R), caught=(len(bad) - len(silent), len(bad)), silent=silent,
                      false_flags=[c for c in clean if R[c]["outcome"] != "PASS"], clean=len(clean),
                      right_answer=sum(R[c]["outcome"] == EXP[c]["expected_outcome"] for c in R),
                      right_reason=(sum(set(EXP[c]["expected_rules"].split()) <= set(R[c]["rules"].split()) for c in bad), len(bad)),
                      extra=[c for c in bad if set(R[c]["rules"].split()) - set(EXP[c]["expected_rules"].split())],
                      credits=sum(int(r["credits"] or 0) for r in R.values()))
    return out


def show(o):
    for m, s in o.items():
        print(f'{m}: {s["run"]} packets run\n  problems caught {s["caught"][0]}/{s["caught"][1]}, missed without a word: {s["silent"] or "none"}'
              f'\n  clean packets stopped {len(s["false_flags"])}/{s["clean"]} {s["false_flags"]}\n  right answer {s["right_answer"]}/{s["run"]}, right reason {s["right_reason"][0]}/{s["right_reason"][1]}'
              f'\n  extra reasons on {s["extra"] or "none"}\n  credits {s["credits"]}')


def selftest():
    rows = [dict(method="t", case=c, outcome=r["expected_outcome"], rules=r["expected_rules"], credits="25") for c, r in SETS[1].items()]
    s = score(rows)["t"]; assert s["caught"] == (14, 14) and not s["false_flags"] and s["right_answer"] == 22 and s["credits"] == 550
    rows = [dict(x, outcome="PASS", rules="") for x in rows]; s = score(rows)["t"]
    assert s["caught"] == (0, 14) and len(s["silent"]) == 14 and s["right_answer"] == 8 and s["right_reason"] == (0, 14)
    print("scoring arithmetic is right")


if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest(); sys.exit()
    f = os.path.join(HERE, "results", "runs.csv")
    if not os.path.exists(f): sys.exit("No runs yet. Nothing to score.")
    rows = list(csv.DictReader(open(f, encoding="utf-8")))
    for n, exp in SETS.items():
        mine = [r for r in rows if r["case"] in exp]; print(f"SET {n}, workflow version {n}"); show(score(mine))
        for m in ("workflow", "baseline"):
            miss = sorted(set(exp) - {r["case"] for r in mine if r["method"] == m})
            if miss: print(f"NOT RUN with {m}: {len(miss)} packets, {miss[0]} to {miss[-1]}")
