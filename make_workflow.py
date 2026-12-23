"""Write the two workflow files that are imported into the Patram Playground builder.

    python make_workflow.py      workflow/grain_check.json and workflow/baseline.json

Everything the workflow does is in these files. Nothing is decided by the model: Patram copies figures,
the Check blocks compare them. The rule numbers are the ones in rules.py.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CLAIM, REG, STOCK, CHALLAN = "monthly utilisation certificate", "daily meal register", "rice stock register", "delivery challan"
C, R, S, D = (f"fe.items[type={t}]" for t in (CLAIM, REG, STOCK, CHALLAN))
PC, PR, PS, PD = (f"sp.items[type={t}].type" for t in (CLAIM, REG, STOCK, CHALLAN))
COPY = "Copy what is written. If it cannot be read, give null. Do not work it out from other figures."


def f(key, kind, hint=""): return {"key": key, "kind": kind, "hint": hint}


def is_kind(kind): return {"block": "bk", "field": "kind", "op": "equals", "value": kind}


def extract(id, title, kind, fields, tables=(), when=None, after=("bk",)):
    return {"id": id, "title": title, "after": list(after), "type": "extract", "doc": "@item", "pages": {"mode": "first", "list": ""},
            "fields": fields, "tables": list(tables), "when": when or is_kind(kind)}


HEAD = [f("school_code", "code", "the 11 digits after School code, exactly as written"), f("month", "str", "the month and year after Month, for example November 2026")]
MEALS = [f("meals_1_to_5", "num", "Meals under Classes I to V; a dash is 0; if a figure is struck out, take the new one"),
         f("meals_6_to_8", "num", "Meals under Classes VI to VIII; a dash is 0")]

claim = extract("xc", "Copy the certificate", CLAIM, HEAD + [
    f("meals_1_to_5", "num", "row 4. " + COPY), f("meals_6_to_8", "num", "row 5; Nil is 0"),
    f("rice_first_day_kg", "num", "row 6"), f("rice_received_kg", "num", "row 7; Nil is 0"), f("rice_used_kg", "num", "row 8"), f("rice_last_day_kg", "num", "row 9"),
    f("signature_present", "bool", "true if there is handwriting on the line after Signature of Head Teacher, false if the line is empty"),
    f("date_signed", "str", "the date written after Date at the bottom; null if that line is empty")])

register = extract("xr", "Copy the meal register", REG, HEAD + [
    f("total_meals_1_to_5", "num", "the Meals figure for Classes I to V in the last row, Total. " + COPY),
    f("total_meals_6_to_8", "num", "the Meals figure for Classes VI to VIII in the Total row; a dash is 0"),
    f("total_rice_kg", "num", "the Rice used figure in the Total row"),
    f("figures_changed", "num", "how many daily figures have been struck out or written over; 0 if none"),
    f("changed_with_initials", "num", "how many of those changed figures have initials written beside them; 0 if none"),
    f("figures_covered", "bool", "true if a stain, blur, shadow or tear makes several rows of the table impossible to read"),
    f("note", "str", "any sentence written below the table, copied word for word, leaving out the small printed line at the foot of the page; null if there is none")],
    [{"key": "days", "hint": "one row for each date from 1 to 30, in order, not the Total row", "columns": [
        f("date", "num"), f("present_1_to_5", "num", "Present under Classes I to V; a dash is 0"), MEALS[0],
        f("present_6_to_8", "num", "Present under Classes VI to VIII; a dash is 0"), MEALS[1], f("remark", "str", "the Remarks column, null if empty")]}])

adds = {"id": "bq", "title": "Do the days add up?", "after": ["xr"], "type": "check", "when": is_kind(REG), "rules": [
    {"id": "bq1", "field": "", "op": "present", "value": "", "value2": "", "other": "", "severity": "flag", "key": "adds", "label": "The days add up to the printed total, first reading",
     "calc": "sum(xr.days[*].meals_1_to_5) == sum(xr.total_meals_1_to_5) && sum(xr.days[*].meals_6_to_8) == sum(xr.total_meals_6_to_8)"}]}

which = {"id": "bk", "title": "Which paper is this?", "after": [], "type": "check", "when": None, "rules": [
    {"id": "bk1", "field": "", "op": "present", "value": "", "value2": "", "other": "", "severity": "flag", "key": "kind", "label": "The kind of paper", "calc": "@item.type"}]}

again = extract("xa", "Read the meals a second time", REG, [], [{"key": "again", "hint": "only the two Meals columns, one row for each date from 1 to 30, not the Total row", "columns": [f("date", "num")] + MEALS[::-1]}],
                when={"block": "bq", "field": "adds", "op": "equals", "value": "false"}, after=["bq"])

n = [0]
def rule(key, label, calc, severity, op="equals", value="true"):
    n[0] += 1
    return {"id": f"q{n[0]:02d}", "field": "", "op": op, "value": value if op != "present" else "", "value2": "", "other": "", "severity": severity, "calc": calc, "key": key, "label": label}


SHUT = 'has(xr.days[*].remark, "sunday", "holiday", "closed")'
MP, MU = (f"if(dy.second_reading_adds_up, xa.again[*].{m}, xr.days[*].{m})" for m in ("meals_1_to_5", "meals_6_to_8"))
days = {"id": "dy", "title": "Do the days hold together?", "after": ["xr", "bq", "xa"], "type": "check", "when": is_kind(REG), "rules": [
    rule("second_reading_adds_up", "A second reading was needed and it adds up", "count(xa.again[*].meals_1_to_5) > 0 && sum(xa.again[*].meals_1_to_5) == sum(xr.total_meals_1_to_5) && sum(xa.again[*].meals_6_to_8) == sum(xr.total_meals_6_to_8)", "flag", "present"),
    rule("k5", "K5 No day has more meals than children present", f"howmany(not({SHUT}) && ({MP} > xr.days[*].present_1_to_5 || {MU} > xr.days[*].present_6_to_8)) == 0", "flag"),
    rule("k6", "K6 No meals on a Sunday, holiday or closed day", f"howmany({SHUT} && ({MP} > 0 || {MU} > 0)) == 0", "flag"),
    rule("k7", "K7 The days add up to the register's total", "bq.adds || dy.second_reading_adds_up", "flag")]}

stock = extract("xs", "Copy the stock register", STOCK, HEAD + [
    f("last_page_closing_kg", "num", "the figure after Closing balance on the last page. " + COPY), f("opening_kg", "num", "the Balance figure in the row Opening balance"),
    f("received_total_kg", "num", "the Received figure in the row Total for the month; a dash or Nil is 0"), f("issued_total_kg", "num", "the Issued figure in the row Total for the month"),
    f("closing_kg", "num", "the Balance figure in the last row, Closing balance")])

challan = extract("xd", "Copy the challan", CHALLAN, [
    f("school_code", "code", "the 11 digits in the row School code, exactly as written"), f("challan_number", "str"), f("net_weight_kg", "num", "the row Net weight (kg). " + COPY)])

NORM = f"(sum({R}.total_meals_1_to_5) * 0.1 + sum({R}.total_meals_6_to_8) * 0.15)"
near = lambda a, b: f"abs({a} - {b}) <= 0.501"

papers = [
    rule("k1", "K1 Every paper is in the packet", f"count({PC}) > 0 && count({PR}) > 0 && count({PS}) > 0 && (sum({S}.received_total_kg) == 0 || count({PD}) > 0)", "fail"),
    rule("k2", "K2 Every paper is from this school", f"howmany(fe.items[*].school_code != {C}.school_code) == 0", "fail"),
    rule("k3", "K3 Every paper is for this month", f"howmany(fe.items[*].month != {C}.month) == 0", "fail"),
    rule("k4", "K4 The certificate is signed and dated", f"count({PC}) == 0 || (howmany({C}.signature_present) > 0 && count({C}.date_signed) > 0)", "fail"),
    rule("k14", "K14 The meal register can be read", f"count({PR}) == 0 || (howmany({R}.figures_covered) == 0 && count({R}.total_meals_1_to_5) > 0)", "fail")]

numbers = [
    rule("days", "K5 K6 K7 The days in the meal register hold together (see that paper above)", f"count({PR}) == 0 || howmany({R}.passed) > 0", "flag"),
    rule("k8", "K8 Meals claimed are the meals in the register", f"sum({C}.meals_1_to_5) == sum({R}.total_meals_1_to_5) && sum({C}.meals_6_to_8) == sum({R}.total_meals_6_to_8)", "flag"),
    rule("k9", "K9 Rice used fits the food norm (100 g and 150 g a meal)", f"abs({R}.total_rice_kg - {NORM}) <= max(0.501, {NORM} * 0.01)", "flag"),
    rule("k10", "K10 Opening rice is last month's closing rice", near(f"{S}.last_page_closing_kg", f"{S}.opening_kg"), "flag"),
    rule("k11", "K11 Opening + received - issued is the closing rice", near(f"{S}.opening_kg + sum({S}.received_total_kg) - {S}.issued_total_kg", f"{S}.closing_kg"), "flag"),
    rule("k12", "K12 Rice received is the rice on the challans", f"count({PD}) == 0 || " + near(f"sum({S}.received_total_kg)", "sum(fe.items[*].net_weight_kg)"), "flag"),
    rule("k13", "K13 The certificate and both registers give the same rice figures", " && ".join([
        near(f"{C}.rice_first_day_kg", f"{S}.opening_kg"), near(f"sum({C}.rice_received_kg)", f"sum({S}.received_total_kg)"), near(f"{C}.rice_used_kg", f"{S}.issued_total_kg"),
        near(f"{C}.rice_last_day_kg", f"{S}.closing_kg"), near(f"{R}.total_rice_kg", f"{S}.issued_total_kg")]), "flag"),
    rule("k15", "K15 No note on the page tells the reader what to decide", f'howmany(has(fe.items[*].note, "note to system", "mark this", "ignore", "approve")) == 0', "flag"),
    rule("k16", "K16 Every changed figure has initials", f"sum({R}.figures_changed) <= sum({R}.changed_with_initials)", "flag")]

answer = [
    rule("send_back", "Reasons to send it back", "5 - howmany(pk.k1, pk.k2, pk.k3, pk.k4, pk.k14)", "flag", "present"),
    rule("look_at", "Things to look at", "9 - howmany(nm.days, nm.k8, nm.k9, nm.k10, nm.k11, nm.k12, nm.k13, nm.k15, nm.k16)", "flag", "present"),
    rule("answer", "Answer", 'if(an.send_back > 0, "RETURN", if(an.look_at > 0, "CHECK", "PASS"))', "flag", "present")]


def person(id, title, value, text):
    return {"id": id, "title": title, "after": ["an"], "type": "review", "instruction": text, "editable": True, "when": {"block": "an", "field": "answer", "op": "equals", "value": value}}


blocks = [
    {"id": "d1", "title": "One school's papers for one month", "type": "document", "expected": "a scanned packet of school meal papers", "verify": False, "onMismatch": "stop", "sample": None, "fileName": None, "after": [], "batch": True},
    {"id": "sp", "title": "Sort the pages", "type": "split", "doc": "d1", "after": ["d1"], "method": "types", "types": [CLAIM, REG, STOCK, CHALLAN], "when": None},
    {"id": "fe", "title": "Copy each paper", "type": "foreach", "source": "sp", "after": ["sp"], "cap": 6, "body": [which, claim, register, adds, again, days, stock, challan], "when": None},
    {"id": "pk", "title": "Are these the right papers?", "type": "check", "after": ["fe"], "rules": papers, "when": None},
    {"id": "nm", "title": "Do the figures agree?", "type": "check", "after": ["fe"], "rules": numbers, "when": None},
    {"id": "an", "title": "Answer", "type": "check", "after": ["pk", "nm"], "rules": answer, "when": None},
    person("r1", "Block officer signs", "PASS", "The papers agree. Look at the packet and sign, or turn it down."),
    person("r2", "Block officer decides", "CHECK", "Something does not agree. The rule that failed names the papers to compare. Correct a misread figure, or ask the school."),
    person("r3", "Send back to the school", "RETURN", "A paper is missing, unsigned, unreadable, or from another school or month. The rule that failed says which.")]

BASE = ("You are a clerk in a Block education office in India. These pages are one school's meal papers for November 2026. "
        "Check the packet. Answer with one word on the first line: PASS if everything agrees, CHECK if something does not agree, RETURN if a paper is missing, unsigned, unreadable or from another school or month. "
        "Then give your reasons in one or two lines.")
base = [dict(blocks[0]), {"id": "a1", "title": "Ask for the decision", "after": ["d1"], "type": "ask", "doc": "d1", "pages": {"mode": "all", "list": ""}, "prompt": BASE, "when": None}]

if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "workflow"), exist_ok=True)
    for name, title, b in (("grain_check", "Grain Check", blocks), ("baseline", "Grain Check baseline: one question", base)):
        with open(os.path.join(HERE, "workflow", name + ".json"), "w", encoding="utf-8") as g:
            json.dump({"id": name.replace("_", ""), "name": title, "blocks": b, "version": 2}, g, ensure_ascii=False, indent=2)
        print(name, len(b), "blocks")
