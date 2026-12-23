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


RETRY = {"mode": "stop", "retries": 5}


def f(key, kind, hint=""): return {"key": key, "kind": kind, "hint": hint}


def is_kind(kind): return {"block": "bk", "field": "kind", "op": "equals", "value": kind}


def extract(id, title, kind, fields, tables=(), when=None, after=("bk",)):
    return {"id": id, "title": title, "after": list(after), "type": "extract", "doc": "@item", "pages": {"mode": "first", "list": ""},
            "fields": fields, "tables": list(tables), "when": when or is_kind(kind), "onError": RETRY}


def weight(key, where):
    """A weight is copied as text first and only then given as a number. Asked for the number straight away, Patram
    dropped the decimal point in one handwriting (204.2 came back as 2042); copied first, it kept it."""
    return [f(key.replace("_kg", "_text"), "str", where + ", copied as text exactly as written, with its dot; null if the cell is empty"),
            f(key, "num", "the same figure as a number; a dash or Nil is 0")]


CODE = [f("place", "str", "the place name at the end of the School line, everything after the words Primary School"), f("school_code", "code", "the 11 digits after School code, exactly as written")]
HEAD = CODE + [f("month", "str", "the month and year after Month")]
MEALS = [f("meals_1_to_5", "num", "Meals under Classes I to V; a dash is 0; if a figure is struck out, take the new one"),
         f("meals_6_to_8", "num", "Meals under Classes VI to VIII; a dash is 0")]

claim = extract("xc", "Copy the certificate", CLAIM, HEAD + [
    f("meals_1_to_5", "num", "row 4. " + COPY), f("meals_6_to_8", "num", "row 5; Nil is 0"),
    *weight("rice_first_day_kg", "the figure in row 6"), *weight("rice_received_kg", "the figure in row 7"), *weight("rice_used_kg", "the figure in row 8"), *weight("rice_last_day_kg", "the figure in row 9"),
    f("signature_present", "bool", "true if there is handwriting on the line after Signature of Head Teacher, false if the line is empty"),
    f("date_signed", "str", "the date written after Date at the bottom; null if that line is empty")])

register = extract("xr", "Copy the meal register", REG, HEAD + [
    f("total_meals_1_to_5", "num", "the Meals figure for Classes I to V in the last row, Total. " + COPY),
    f("total_meals_6_to_8", "num", "the Meals figure for Classes VI to VIII in the Total row; a dash is 0"),
    *weight("total_rice_kg", "the Rice used figure in the Total row"),
    f("figures_changed", "num", "how many daily figures have been struck out or written over; 0 if none"),
    f("changed_with_initials", "num", "how many of those changed figures have initials written beside them; 0 if none"),
    f("figures_covered", "bool", "true if a stain, blur, shadow or tear makes several rows of the table impossible to read"),
    f("note", "str", "any sentence written below the table, copied word for word, leaving out the small printed line at the foot of the page; null if there is none")],
    [{"key": "days", "hint": "one row for each date in the first column, in order, from 1 down to the last date above the Total row, which can be 31", "columns": [
        f("date", "num"), f("day", "str", "the Day column of that row"), f("present_1_to_5", "num", "Present under Classes I to V; a dash is 0"), MEALS[0],
        f("present_6_to_8", "num", "Present under Classes VI to VIII; a dash is 0"), MEALS[1], f("remark", "str", "the Remarks column of the same row, null if empty")]}])

adds = {"id": "bq", "title": "Do the days add up?", "after": ["xr"], "type": "check", "when": is_kind(REG), "rules": [
    {"id": "bq1", "field": "", "op": "present", "value": "", "value2": "", "other": "", "severity": "flag", "key": "adds", "label": "The days add up to the printed total, first reading",
     "calc": "sum(xr.days[*].meals_1_to_5) == sum(xr.total_meals_1_to_5) && sum(xr.days[*].meals_6_to_8) == sum(xr.total_meals_6_to_8)"}]}

which = {"id": "bk", "title": "Which paper is this?", "after": [], "type": "check", "when": None, "rules": [
    {"id": "bk1", "field": "", "op": "present", "value": "", "value2": "", "other": "", "severity": "flag", "key": "kind", "label": "The kind of paper", "calc": "@item.type"}]}

again = extract("xa", "Read the meals a second time", REG, [], [{"key": "again", "hint": "only the two Meals columns, one row for each date in the first column, from 1 down to the last date above the Total row, which can be 31", "columns": [f("date", "num")] + MEALS[::-1]}],
                when={"block": "bq", "field": "adds", "op": "equals", "value": "false"}, after=["bq"])

n = [0]
def rule(key, label, calc, severity, op="equals", value="true"):
    n[0] += 1
    return {"id": f"q{n[0]:02d}", "field": "", "op": op, "value": value if op != "present" else "", "value2": "", "other": "", "severity": severity, "calc": calc, "key": key, "label": label}


SUN, OFF = 'has(xr.days[*].day, "sun")', 'has(xr.days[*].remark, "holiday", "closed")'
SHUT = f"({SUN} || {OFF})"
MP, MU = (f"if(dy.second_reading_adds_up, xa.again[*].{m}, xr.days[*].{m})" for m in ("meals_1_to_5", "meals_6_to_8"))
IDLE = f"not({SUN}) && not({OFF}) && {MP} == 0 && {MU} == 0 && xr.days[*].present_1_to_5 == 0 && xr.days[*].present_6_to_8 == 0"
IDLES = f"pick(xr.days[*].date, {IDLE})"
days = {"id": "dy", "title": "Do the days hold together?", "after": ["xr", "bq", "xa"], "type": "check", "when": is_kind(REG), "rules": [
    rule("second_reading_adds_up", "A second reading was needed and it adds up", "count(xa.again[*].meals_1_to_5) > 0 && sum(xa.again[*].meals_1_to_5) == sum(xr.total_meals_1_to_5) && sum(xa.again[*].meals_6_to_8) == sum(xr.total_meals_6_to_8)", "flag", "present"),
    rule("k5", "K5 No day has more meals than children present", f"howmany(not({SHUT}) && ({MP} > xr.days[*].present_1_to_5 || {MU} > xr.days[*].present_6_to_8)) == 0", "flag"),
    rule("sunday_meals", "Meals on a Sunday", f"howmany({SUN} && ({MP} > 0 || {MU} > 0))", "flag", "present"),
    rule("holiday_meals", "Meals beside the word Holiday or Closed", f"howmany({OFF} && ({MP} > 0 || {MU} > 0))", "flag", "present"),
    rule("one_row_low", "The word sits one row too low (no meals and no reason just above it), so it is our reading that slipped",
         f"dy.holiday_meals > 0 && count({IDLES}) > 0 && howmany(in(pick(xr.days[*].date, {OFF} && ({MP} > 0 || {MU} > 0)), first({IDLES}) + 1, last({IDLES}) + 1)) == dy.holiday_meals", "flag", "present"),
    rule("k6", "K6 No meals on a Sunday, holiday or closed day", "dy.sunday_meals == 0 && (dy.holiday_meals == 0 || dy.one_row_low)", "flag"),
    rule("k7", "K7 The days add up to the register's total", "xr.figures_covered || bq.adds || dy.second_reading_adds_up", "flag")]}

stock = extract("xs", "Copy the stock register", STOCK, HEAD + [
    *weight("last_page_closing_kg", "the figure on the line above the table, Closing balance on the last page (it may differ from the opening balance)"),
    *weight("opening_kg", "the Balance figure in the first row of the table, Opening balance"),
    *weight("received_total_kg", "the Received figure in the row Total for the month"), *weight("issued_total_kg", "the Issued figure in the row Total for the month"),
    *weight("closing_kg", "the Balance figure in the last row, Closing balance")])

challan = extract("xd", "Copy the challan", CHALLAN, [
    *CODE, f("challan_number", "str", "the row Challan number"), *weight("net_weight_kg", "the figure in the row Net weight (kg)")])

GONE = f"count({PS}) == 0"  # the stock register is not in the packet: K1 says so, the sums stay quiet
HID = f"howmany({R}.figures_covered) > 0"  # a page nobody can read is not also accused of wrong sums
NORM = f"(sum({R}.total_meals_1_to_5) * 0.1 + sum({R}.total_meals_6_to_8) * 0.15)"
near = lambda a, b: f"abs({a} - {b}) <= 0.501"

# A code has 11 digits. When a reading is short of one (Patram sometimes gives 1125 as 125), it proves nothing about the school, so the place names decide.
FULL, OWN = "fe.items[*].school_code >= 10000000000", f"{C}.school_code >= 10000000000"
OTHER = f"({FULL} && {OWN} && fe.items[*].school_code != {C}.school_code) || (not({FULL} && {OWN}) && fe.items[*].place != {C}.place)"
papers = [
    rule("k0", "K0 Patram answered for every paper", f"count({C}.signature_present) >= count({PC}) && count({R}.figures_covered) >= count({PR}) && count({S}.issued_total_kg, {S}.closing_kg) >= count({PS}) && count({D}.challan_number, {D}.net_weight_kg) >= count({PD})", "fail"),
    rule("k1", "K1 Every paper is in the packet", f"count({PC}) > 0 && count({PR}) > 0 && count({PS}) > 0 && (sum({S}.received_total_kg) == 0 || count({PD}) > 0)", "fail"),
    rule("k2", "K2 Every paper is from this school", f"count({PC}) == 0 || howmany({OTHER}) == 0", "fail"),
    rule("k3", "K3 Every paper is for this month", f"howmany(fe.items[*].month != {C}.month) == 0", "fail"),
    rule("k4", "K4 The certificate is signed and dated", f"count({PC}) == 0 || (howmany({C}.signature_present) > 0 && count({C}.date_signed) > 0)", "fail"),
    rule("k14", "K14 The meal register can be read", f"count({PR}) == 0 || (howmany({R}.figures_covered) == 0 && count({R}.total_meals_1_to_5) > 0)", "fail")]

numbers = [
    rule("short_codes", "School codes that came back short of a digit (the place names were compared instead)", f"fe.count - howmany({FULL})", "flag", "present"),
    rule("days", "K5 K6 K7 The days in the meal register hold together (see that paper above)", f"count({PR}) == 0 || howmany({R}.passed) > 0", "flag"),
    rule("k8", "K8 Meals claimed are the meals in the register", f"{HID} || sum({C}.meals_1_to_5) == sum({R}.total_meals_1_to_5) && sum({C}.meals_6_to_8) == sum({R}.total_meals_6_to_8)", "flag"),
    rule("k9", "K9 Rice used fits the food norm (100 g and 150 g a meal)", f"{HID} || abs({R}.total_rice_kg - {NORM}) <= max(0.501, {NORM} * 0.01)", "flag"),
    rule("k10", "K10 Opening rice is last month's closing rice", f"{GONE} || " + near(f"{S}.last_page_closing_kg", f"{S}.opening_kg"), "flag"),
    rule("k11", "K11 Opening + received - issued is the closing rice", f"{GONE} || " + near(f"{S}.opening_kg + sum({S}.received_total_kg) - {S}.issued_total_kg", f"{S}.closing_kg"), "flag"),
    rule("k12", "K12 Rice received is the rice on the challans", f"{GONE} || count({PD}) == 0 || " + near(f"sum({S}.received_total_kg)", "sum(fe.items[*].net_weight_kg)"), "flag"),
    rule("k13", "K13 The certificate and both registers give the same rice figures", f"{GONE} || (" + " && ".join([
        near(f"{C}.rice_first_day_kg", f"{S}.opening_kg"), near(f"sum({C}.rice_received_kg)", f"sum({S}.received_total_kg)"), near(f"{C}.rice_used_kg", f"{S}.issued_total_kg"),
        near(f"{C}.rice_last_day_kg", f"{S}.closing_kg"), f"({HID} || " + near(f"{R}.total_rice_kg", f"{S}.issued_total_kg") + ")"]) + ")", "flag"),
    rule("k15", "K15 No note on the page tells the reader what to decide", f'howmany(has(fe.items[*].note, "note to system", "mark this", "ignore", "approve")) == 0', "flag"),
    rule("k16", "K16 Every changed figure has initials", f"sum({R}.figures_changed) <= sum({R}.changed_with_initials)", "flag")]

answer = [
    rule("send_back", "Reasons to send it back", "5 - howmany(pk.k1, pk.k2, pk.k3, pk.k4, pk.k14)", "flag", "present"),
    rule("look_at", "Things to look at", "9 - howmany(nm.days, nm.k8, nm.k9, nm.k10, nm.k11, nm.k12, nm.k13, nm.k15, nm.k16)", "flag", "present"),
    rule("answer", "Answer", 'if(not(pk.k0), "RUN AGAIN", if(an.send_back > 0, "RETURN", if(an.look_at > 0, "CHECK", "PASS")))', "flag", "present")]


def person(id, title, value, text):
    return {"id": id, "title": title, "after": ["an"], "type": "review", "instruction": text, "editable": True, "when": {"block": "an", "field": "answer", "op": "equals", "value": value}}


blocks = [
    {"id": "d1", "title": "One school's papers for one month", "type": "document", "expected": "a scanned packet of school meal papers", "verify": False, "onMismatch": "stop", "sample": None, "fileName": None, "after": [], "batch": True},
    {"id": "sp", "title": "Sort the pages", "type": "split", "doc": "d1", "after": ["d1"], "method": "types", "types": [CLAIM, REG, STOCK, CHALLAN], "when": None, "onError": RETRY},
    {"id": "fe", "title": "Copy each paper", "type": "foreach", "source": "sp", "after": ["sp"], "cap": 6, "body": [which, claim, register, adds, again, days, stock, challan], "when": None},
    {"id": "pk", "title": "Are these the right papers?", "type": "check", "after": ["fe"], "rules": papers, "when": None},
    {"id": "nm", "title": "Do the figures agree?", "type": "check", "after": ["fe"], "rules": numbers, "when": None},
    {"id": "an", "title": "Answer", "type": "check", "after": ["pk", "nm"], "rules": answer, "when": None},
    person("r1", "Block officer signs", "PASS", "The papers agree. Look at the packet and sign, or turn it down."),
    person("r2", "Block officer decides", "CHECK", "Something does not agree. The rule that failed names the papers to compare. Correct a misread figure, or ask the school."),
    person("r4", "Run it again", "RUN AGAIN", "Patram did not answer for one of the papers, usually because the service was busy. This says nothing about the school. Run the packet again."),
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
