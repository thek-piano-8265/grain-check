# Grain Check

A BharatGen Playground workflow that reads a school's monthly lunch papers and tells a Block officer whether they agree.

- `cases/` 22 packets, 88 pages. Every school, code, name and number is invented.
- `expected.csv` what each packet should give, written before any run.
- `truth/` what is printed on each page, field by field.
- `rules.py` the sixteen checks as code. `python rules.py` proves each faulty packet trips its own rule and no clean packet trips any.
- `schemas.json`, `docs/WORKFLOW.md` the Extract schemas and the block order.
- `score.py` scores `results/runs.csv`.
- `make_cases.py` rebuilds the packets.

Handwriting fonts: Handlee, Patrick Hand, Gochi Hand, Kalam, Architects Daughter, Caveat. Hindi: Tiro Devanagari Hindi. All under the SIL Open Font License, copies in `fonts/`.
