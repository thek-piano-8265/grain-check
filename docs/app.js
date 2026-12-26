// Shows recorded runs from data.js. Nothing is worked out about a school here that is not in the recording.
const $ = (id) => document.getElementById(id);
const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids.filter((k) => k != null)); return e; };
const sets = window.SETS.map((s) => ({ ...s, ran: s.rows.filter((r) => r.answer) })).filter((s) => s.ran.length);
const all = sets.flatMap((s) => s.ran);
const share = (a, b) => `${a} of ${b}`;
const word = (a) => el("span", { className: "word " + a.split(" ")[0], textContent: a });
const label = (k) => k.replaceAll("_", " ").replace("1 to 5", "I to V").replace("6 to 8", "VI to VIII").replace(/ kg$/, " (kg)");
const show = (v) => (v === true ? "yes" : v === false ? "no" : v === null || v === undefined || v === "" ? "empty" : String(v));

// The score table. One column per method and set.
const columns = sets.flatMap((s) => {
  const make = (name, answer, right) => {
    const got = s.ran.filter((r) => answer(r)), bad = got.filter((r) => r.expected !== "PASS"), clean = got.filter((r) => r.expected === "PASS");
    return got.length && { name, set: s, cells: [
      share(bad.filter((r) => answer(r) !== "PASS").length, bad.length), right ? share(bad.filter((r) => r.erules.every((k) => r.rules.some((x) => x.id === k))).length, bad.length) : "none given",
      share(clean.filter((r) => answer(r) !== "PASS").length, clean.length), share(got.filter((r) => answer(r) === r.expected).length, got.length),
      right ? Math.round(got.reduce((a, r) => a + r.credits, 0) / got.length) : 5] };
  };
  return [make(`Grain Check, ${s.version}`, (r) => r.answer, true), make("One question", (r) => r.basesays, false)].filter(Boolean);
});
const lines = ["Faulty packets stopped", "Stopped for the right reason", "Clean packets stopped by mistake", "Exactly the answer we wrote down", "Credits a packet"];
$("score").append(
  el("thead", {}, el("tr", {}, el("td"), ...columns.map((c) => el("th", { scope: "col" }, c.name, el("br"), `packets ${c.set.ran[0].id} to ${c.set.ran.at(-1).id}`)))),
  el("tbody", {}, ...lines.map((t, i) => el("tr", {}, el("th", { scope: "row", textContent: t }), ...columns.map((c) => el("td", { textContent: c.cells[i] }))))));
$("scorenote").textContent = "\u201cOne question\u201d gives Patram the whole packet and asks what a clerk would be asked. Four pages were more than one question could take, so its pages were put side by side, two to a sheet. It stopped one clean packet, N03, because our question said November and that packet is October\u2019s. Asked again with the right month it said PASS. We kept the first answer in the count.";

// A set that is written down but not run yet is named, never counted.
for (const s of window.SETS.filter((s) => !s.rows.some((r) => r.answer))) {
  $("waiting").hidden = false;
  $("waiting").textContent = `The workflow file above is ${s.version}, changed after these runs. Its own ${s.rows.length} new packets (${s.rows[0].id} to ${s.rows.at(-1).id}) and their expected answers are in the repository, but our Playground credits ran out before we could run them. We do not know yet whether the changes hold.`;
}

// Every misread figure.
const wrong = all.flatMap((r) => [...r.wrong.map((w) => [r.id, w]), ...(r.blurred ? r.blurred.wrong.map((w) => [r.id, { paper: "Meal register, blurred on purpose", ...w }]) : [])]);
const right = all.reduce((a, r) => a + r.counted[0], 0), total = all.reduce((a, r) => a + r.counted[1], 0);
const silent = all.filter((r) => r.read.some((p) => p.silent)), blur = all.filter((r) => r.blurred);
$("readnote").textContent = `${right.toLocaleString("en")} of ${total.toLocaleString("en")} figures and words came back as printed, ${(100 * right / total).toFixed(2)}%.`
  + (silent.length ? ` Not counted: papers that got no answer, because the service said \u201cToo many requests\u201d (${silent.map((r) => r.id).join(", ")}).` : "")
  + (blur.length ? ` Also apart: registers blurred on purpose. There Patram gave nothing for ${blur.reduce((a, r) => a + r.blurred.null, 0)} of ${blur.reduce((a, r) => a + r.blurred.cells, 0)} figures and got ${blur.reduce((a, r) => a + r.blurred.wrong.length, 0)} wrong.` : "");
$("misread").append(el("thead", {}, el("tr", {}, ...["Packet", "Paper", "Field", "Printed", "Read"].map((t) => el("th", { scope: "col", textContent: t })))),
  el("tbody", {}, ...wrong.map(([id, w]) => el("tr", {}, el("td", {}, el("a", { href: "#" + id, textContent: id })), el("td", { textContent: w.paper }), el("td", { textContent: label(w.field) }), el("td", { textContent: show(w.printed) }), el("td", { className: "bad", textContent: show(w.read) })))));

// Packet list.
for (const s of sets) {
  $("list").append(el("h3", { textContent: `Set ${s.set}, ${s.version}` }));
  for (const r of s.ran) $("list").append(el("button", { type: "button", id: "b-" + r.id, onclick: () => (location.hash = r.id) }, el("span", { textContent: r.id }), word(r.answer)));
}

const HOLDS = { K1: null, K2: null, K4: "Certificate", K5: "Meal register", K6: "Meal register", K7: "Meal register", K8: "Meal register", K9: "Meal register", K10: "Stock register", K11: "Stock register", K12: "Challan", K13: "Stock register", K14: "Meal register", K15: "Meal register", K16: "Meal register", K3: null };
function reading(r, i) {
  const p = r.read[i]; if (!p) return [];
  const kids = [el("h4", { textContent: `What Patram read on this page` })];
  if (p.silent) return [...kids, el("p", { textContent: "Nothing. The service said \u201cToo many requests. Please slow down.\u201d" })];
  const bad = new Map(r.wrong.filter((w) => w.paper === p.paper).map((w) => [w.field, w.printed]));
  const cell = (k, v) => (bad.has(k) ? el("td", { className: "bad", textContent: `${show(v)} (printed: ${show(bad.get(k))})` }) : el("td", { textContent: k.endsWith("remark") && !v ? "" : show(v) }));
  kids.push(el("table", {}, el("tbody", {}, ...Object.entries(p.fields).map(([k, v]) => el("tr", {}, el("th", { scope: "row", textContent: label(k) }), cell(k, v))))));
  if (p.days.length) {
    const upper = p.days.some((d) => d.present_6_to_8 || d.meals_6_to_8), cols = ["present_1_to_5", "meals_1_to_5", ...(upper ? ["present_6_to_8", "meals_6_to_8"] : []), "remark"];
    const hits = new Set(r.rules.filter((x) => x.id === "K5" || x.id === "K6").flatMap((x) => [...x.figures.matchAll(/day (\d+)/g)].map((m) => +m[1])));
    kids.push(el("h4", { textContent: "Day by day" }), el("table", {}, el("thead", {}, el("tr", {}, ...["Day", ...cols.map((c) => label(c))].map((t) => el("th", { scope: "col", textContent: t[0].toUpperCase() + t.slice(1) })))),
      el("tbody", {}, ...p.days.map((d) => el("tr", { className: hits.has(d.date) ? "hit" : "" }, el("th", { scope: "row", textContent: d.date }), ...cols.map((c) => cell(`day ${d.date} ${c}`, d[c])))))));
  }
  return kids;
}

function open_() {
  const [id, page] = location.hash.slice(1).split("/"), r = all.find((x) => x.id === id) || all.find((x) => x.id === "P01") || all[0];
  let i = page ? +page - 1 : Math.max(0, r.pages.indexOf(HOLDS[r.rules.find((x) => r.erules.includes(x.id))?.id ?? r.rules[0]?.id]));
  if (!(i >= 0 && i < r.pages.length)) i = 0;
  document.querySelectorAll("#list button").forEach((b) => (b.id === "b-" + r.id ? b.setAttribute("aria-current", "true") : b.removeAttribute("aria-current")));
  const b = $("b-" + r.id); $("list").scrollTop = Math.max(0, b.offsetTop - $("list").offsetTop - 200);
  $("tabs").replaceChildren(...r.pages.map((t, n) => el("button", { type: "button", textContent: `${n + 1}. ${t}`, ariaPressed: String(n === i), onclick: () => (location.hash = `${r.id}/${n + 1}`) })));
  $("page").src = `pages/${r.id}_${i + 1}.jpg`; $("page").alt = `${r.pages[i]}, page ${i + 1} of packet ${r.id}`; $("zoom").href = $("page").src;
  $("case").replaceChildren(
    el("h3", { textContent: `${r.id}. ${r.why}` }),
    el("dl", { className: "says" }, ...[["We expected", r.expected], ["Grain Check said", r.answer], ["One question said", r.basesays || "not run"]].map(([t, a]) => el("div", {}, el("dt", { textContent: t }), el("dd", {}, word(a))))),
    r.rules.length ? el("h4", { textContent: "Why it stopped" }) : null,
    r.rules.length ? el("ul", { className: "reasons" }, ...r.rules.map((x) => el("li", {}, el("b", { textContent: x.name }), el("span", { className: "figs", textContent: x.figures }), r.erules.includes(x.id) ? null : el("span", { className: "aside", textContent: " We did not expect this one." })))) : null,
    ...reading(r, i),
    r.base ? el("h4", { textContent: "What one question got back" }) : null, r.base ? el("p", { className: "quote", textContent: r.base }) : null,
    el("p", { className: "small" }, `${r.credits} credits, ${r.seconds} seconds. `, el("a", { href: `https://github.com/thek-piano-8265/grain-check/raw/main/${r.pdf}`, textContent: "The packet as a PDF" })));
}
addEventListener("hashchange", open_); open_();
