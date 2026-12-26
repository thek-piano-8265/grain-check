# Grain Check

A BharatGen Playground workflow that reads a school's monthly lunch papers with Patram and tells a Block officer whether they agree.

**See every recorded run:** https://thek-piano-8265.github.io/grain-check/

- `workflow/grain_check.json` the workflow. Import it in the Playground builder, drop a packet from `cases/` on the first block, press Run it.
- `cases/`, `expected.csv` set 1: 22 packets and the answer each should get, committed before the first run.
- `cases2/`, `expected2.csv` set 2: 22 new packets for version 2, also committed before they were run.
- `truth/`, `truth2/` what is printed on each page, field by field.
- `results/` first runs only. `raw/` is what the Playground gave back, untouched. `credits.csv` is the credit counter before and after.
- `docs/WORKFLOW.md` the blocks, the rules, and what version 2 changed and why.

Set 1 ran on version 1, `workflow/grain_check_v1.json`. Set 2 ran on version 2, `workflow/grain_check.json`, on 26 December 2026, one packet at a time.

| | Set 1, version 1 | Set 2, version 2 | One question, both sets |
|---|---|---|---|
| Faulty packets stopped | 14 of 14 | 14 of 14 | 0 of 28 |
| Honest schools stopped by mistake | 3 of 8 | 4 of 8 | 1 of 16 |
| Exactly the answer written down | 18 of 22 | 18 of 22 | 15 of 44 |

Version 2 did not stop fewer honest schools. `docs/WORKFLOW.md` says which fixes held and which did not.

Two-page write-up: `docs/grain_check_writeup.pdf`.

```
python rules.py        every faulty packet trips its own rule, no clean packet trips any
python score.py        the results table
python reading.py      every figure Patram returned, against what is printed
python make_site.py    rebuild the page
```

Every school, code, name and number is invented. School codes start with 99, which no state uses.

Code and packets: MIT. Handwriting fonts: Handlee, Patrick Hand, Gochi Hand, Kalam, Architects Daughter, Caveat, Indie Flower, Neucha. Hindi: Tiro Devanagari Hindi. All SIL Open Font License, copies in `fonts/`.
