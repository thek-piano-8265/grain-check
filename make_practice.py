"""Three packets for building the workflow. They are not part of the test and never count in the results."""
import os
import make_cases as m

P = os.path.join(m.HERE, "practice")
for d in ("", "_pages", "truth", "_html"): os.makedirs(os.path.join(P, d), exist_ok=True)
m.OUT, m.PAGES, m.TRUTH, m.TMP = P, os.path.join(P, "_pages"), os.path.join(P, "truth"), os.path.join(P, "_html")


def cases():
    a = m.base("D01", "Govt Primary School, Practice One", "99030300101", 41, 76, 0, 70.0, ((4, 200.0),), head="P. Das")
    a["look"], a["expected"] = dict(font="Handlee"), dict(outcome="PASS", rules=[], why="Practice, clean.")
    b = m.base("D02", "Govt Upper Primary School, Practice Two", "99030300212", 42, 90, 40, 110.0, ((3, 300.0),), head="Q. Roy")
    m.day(b, 11)["meals_u"] = m.day(b, 11)["present_u"] + 14; r = m.day(b, 11); r["rice"] = m.r2(r["meals_p"] * .1 + r["meals_u"] * .15); m.resum(b)
    b["look"], b["expected"] = dict(font="Patrick", skew=1.8), dict(outcome="CHECK", rules=["K5"], why="Practice, too many meals on the 11th.")
    c = m.base("D03", "Govt Primary School, Practice Three", "99030300323", 43, 83, 0, 95.0, ((5, 250.0),), head="W. Sen")
    c["claim"].update(signed=False, signed_on="")
    c["look"], c["expected"] = dict(font="Gochi"), dict(outcome="RETURN", rules=["K4"], why="Practice, not signed.")
    return [a, b, c]


m.cases = cases
if __name__ == "__main__":
    m.main()
