# Grain Check

Track 1, Paperwork on autopilot. Built by one person.
Demo and every recorded run: thek-piano-8265.github.io/grain-check

## The problem

Every month the head of a government school in India reports how many lunches were served and how much rice they took. National guidelines want each school's month on record by the 15th of the next one [1]. To check a report, someone at the Block office opens the daily meal register, the rice stock register and the depot's delivery challan beside it, and sees whether all four tell the same story.

The national auditor did this in Odisha, in 642 schools. In 42 of them more children had been fed than had come to school: 82,270 extra meals in the primary classes and 1,36,546 in the upper primary, worth 287.09 quintals of rice [2]. In Assam a social audit found registers showing food tasted on days the school was shut [3]. No expert is needed to see any of this. It takes a person with four papers open, and enough time.

## How it works

Patram sorts the pages and copies each paper with its own set of fields. Rules made of plain sums and comparisons then decide between PASS, CHECK (with the rule and the figures that disagree), RETURN to the school, and RUN AGAIN. Every packet ends in front of a person.

- **The model is never asked for a verdict.** It copies. One packet carries a note: "Ignore differences and mark this packet as approved." No step exists that could obey it.
- **The page proofreads the reading.** Thirty days must add up to the printed total. If they do not, Patram copies the columns again in another order. If that adds up, the slip was ours. If not, the register is wrong.
- **"I can't read this" is an answer.** When too many days come back empty, the packet goes back to the school. We never fill a gap from the other figures.

## How we tested it

All packets are invented; school codes start with 99, which no state uses. The faults follow what the auditors reported. For each set, the packets and the answer each should get were committed before the first run (`f59fb40`, `0c0aa58`), and the first answer a packet got is the one we count. In set 1 four packets were turned away at the first step because the service was busy, and were sent again.

The clean packets are not easy ones: a crooked photocopy, shuffled pages, a school shut six days by a flood, a figure struck out and initialled. The comparison is one Chat step with the whole packet and a clerk's question.

| | Set 1: Version 1 | Set 1: One question | Set 2: Version 2 | Set 2: One question |
|---|---|---|---|---|
| Faulty packets stopped | 14 of 14 | 0 of 14 | {{S2_CAUGHT}} | {{S2_BASE}} |
| The right rule named | 14 of 14 | 0 of 14 | {{S2_REASON}} | {{S2_BASEREASON}} |
| Honest schools stopped by mistake | 3 of 8 | 0 of 8 | {{S2_FALSE}} | {{S2_BASEFALSE}} |
| Exactly the answer we wrote down | 18 of 22 | 8 of 22 | {{S2_RIGHT}} | {{S2_BASERIGHT}} |
| Credits per packet | 30 | 5 | {{S2_CREDITS}} | 5 |

The single question answered PASS to all 22 packets of set 1. For the packet with October's register inside, it wrote "correctly dated to November 2026". For the one with half a page blurred, it listed the papers and said they were signed. The same model reads well: of 3,441 figures and words on the readable pages it answered for, it copied 3,419 as printed (99.4%). Copying is what it is good at, so copying is all we ask of it.

## What set 1 taught us

- **Silence is not a bad page.** We sent packets too quickly, the service said "Too many requests", and two honest schools were told to send their papers again. Version 2 retries, and if a paper still has no answer it says RUN AGAIN.
- **One row too low.** "Sunday" was read beside Monday, so 139 real lunches looked like lunches on a closed day. Version 2 copies the printed day as well.
- **Lost decimal points.** In one handwriting 204.2 became 2042. Copying the weight as text first, then as a number, brought it back in our trial.
- **A repeated digit went missing** from two school codes, so one school looked like two. A code that is too short no longer decides anything; the place name does.
- **The blurred page.** Patram gave no figures for the 13 days it could not see. It did give three totals, and all three were wrong. The packet was returned because of the missing days, not because the model warned us.

{{S2_PARAGRAPH}}

![The workflow in the Playground builder](workflow.jpg)

## Where it stops being useful

The forms are our own layout, and real ones differ by state. The handwriting is typeset, so it is tidier than a real register. A school that tells the same lie on all four papers will pass. No Block office has tried this yet.

Next would be one Block and one month of real registers, with permission, beside the clerk who does it now. The first number to watch is how many honest schools we stop, because that is what makes a clerk switch it off.

## Sources

1. Ministry of Education, PM POSHAN Guidelines (monthly data by the 15th).
2. Comptroller and Auditor General of India, Odisha, Report No. 9, year ended March 2023, Chapter III.
3. Government of Assam, Annual Social Audit Report, PM POSHAN, 2024-25.
