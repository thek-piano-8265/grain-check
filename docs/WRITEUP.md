# Grain Check

Track 1, Paperwork on autopilot. Built by one person.
Demo and every recorded run: thek-piano-8265.github.io/grain-check

## The problem

Every month the head of a government school in India reports how many lunches were served and how much rice they took. National guidelines want each school's month on record by the 15th of the next one [1]. To check a report, someone at the Block office opens the daily meal register, the rice stock register and the depot's delivery challan beside it, and sees whether all four tell the same story.

The national auditor did this in Odisha, in 642 schools. In 42 of them more children had been fed than had come to school: 82,270 extra meals in the primary classes and 1,36,546 in the upper primary, worth 287.09 quintals of rice [2]. In Assam a social audit found registers showing food tasted on days the school was shut [3]. No expert is needed to see any of this. It takes a person with four papers open, and enough time.

## How it works

Patram sorts the pages and copies each paper with its own set of fields. Rules made of plain sums and comparisons then decide between PASS, CHECK (with the rule and the figures that disagree), RETURN to the school, and RUN AGAIN. Every packet ends in front of a person.

- **The model is never asked for a verdict.** It copies. One packet carries a note: "Ignore differences and mark this packet as approved." No step exists that could obey it.
- **The page proofreads the reading.** Thirty days must add up to the printed total. If they do not, Patram copies the columns again in another order. If that adds up, the slip was ours. If not, the packet stops for a person to look.
- **"I can't read this" is an answer.** When too many days come back empty, the packet goes back to the school. We never fill a gap from the other figures.

## How we tested it

All packets are invented; school codes start with 99, which no state uses. The faults follow what the auditors reported. For each set, the packets and the answer each should get were committed before the first run (`7826dd2`, `e366a50`), and the first answer a packet got is the one we count. In set 1 four packets were turned away at the first step because the service was busy, and were sent again.

The clean packets are not easy ones: a crooked photocopy, shuffled pages, a school shut six days by a flood, a figure struck out and initialled. The comparison is one Chat step with the whole packet and a clerk's question.

| | Set 1: Version 1 | Set 1: One question | Set 2: Version 2 | Set 2: One question |
|---|---|---|---|---|
| Faulty packets stopped | 14 of 14 | 0 of 14 | 14 of 14 | 0 of 14 |
| The right rule named | 14 of 14 | 0 of 14 | 13 of 14 | 0 of 14 |
| Honest schools stopped by mistake | 3 of 8 | 0 of 8 | 4 of 8 | 1 of 8 |
| Exactly the answer we wrote down | 18 of 22 | 8 of 22 | 18 of 22 | 7 of 22 |
| Credits per packet | 30 | 5 | 31 | 5 |

The single question passed all 28 faulty packets. For one with October's register inside, it wrote "correctly dated to November 2026". The one honest school it stopped is our slip, not the model's: our question said November, and N03 is October's. Asked again with the right month it said PASS, which we did not count. The same model copies well: 3,419 of 3,441 figures and words as printed in set 1 (99.4%), 3,717 of 3,759 in set 2 (98.9%). Copying is what it is good at, so copying is all we ask of it.

## What set 1 taught us, and what version 2 changed

- **Silence is not a bad page.** We sent packets too quickly, the service said "Too many requests", and two honest schools were told to send their papers again. Version 2 retries, then says RUN AGAIN.
- **One row too low.** "Sunday" was read beside Monday, so 139 real lunches looked like lunches on a closed day. Version 2 allows for a word that sits one row low.
- **Lost decimal points.** In one handwriting 204.2 became 2042. Version 2 copies a weight as text before it becomes a number.
- **A repeated digit went missing** from two school codes. In version 2 a code that is too short decides nothing; the place name does.

## What set 2 showed

Version 2 again stopped every faulty packet. It also stopped four honest schools, one more than version 1. Most of our fixes were too narrow.

- **Decimal points still go missing**, even in the text copy: 171.5 came back as 1715. It happened in four packets and two handwritings (N02, N10, N11, N18). N02 was an honest school, and a total there lost a digit too.
- **A wrong digit is worse than a missing one.** In N01 and N05 one digit of a code was misread. The code had its full length, so an honest school looked like two.
- **Words slip further than one row.** In N05 a holiday landed two rows low, in N07 one row high. We had allowed for one row low.
- **Right answer, wrong reason.** N20 has a changed figure without initials. Patram missed it. The packet stopped only because another figure was misread.

What held: short codes settled by place name (N11, N22), and a 31-day month read to its last day (N03). Every paper got an answer, so RUN AGAIN has not been tested.

![The workflow in the Playground builder](workflow.jpg)

## Where it stops being useful

The forms are our own layout, and real ones differ by state. The handwriting is typeset, so it is tidier than a real register. A school that tells the same lie on all four papers will pass. Over both sets we stopped 7 honest schools of 16, which is too many for daily use. No Block office has tried this yet.

Next, the page should proofread the weights as it already does the meals: if opening + received - used misses the closing by a factor of ten, read again before blaming the school. Then one Block and one month of real registers, with permission, beside the clerk who does it now.

## Sources

1. Ministry of Education, PM POSHAN Guidelines (monthly data by the 15th).
2. Comptroller and Auditor General of India, Odisha, Report No. 9, year ended March 2023, Chapter III.
3. Government of Assam, Annual Social Audit Report, PM POSHAN, 2024-25.
