# How Grain Check works

One packet in, one answer out. A person acts on every one of them.

| Answer | Meaning | Who acts |
|---|---|---|
| PASS | The papers agree. | The Block officer looks and signs. |
| CHECK | Something does not agree. The rule that failed names the papers to compare. | The Block officer decides. |
| RETURN | A paper is missing, unsigned, unreadable, or from another school or month. | The school sends it again. |
| RUN AGAIN | Patram did not answer for one of the papers. This says nothing about the school. | The clerk runs it again. |

## Blocks

1. **One school's papers for one month.** A PDF with its pages in any order.
2. **Sort the pages** (Split, 5 credits). Certificate, meal register, stock register, challan.
3. **Copy each paper** (Repeat, 5 credits a paper). Each kind has its own Extract block with its own fields. Every daily row of the meal register is copied.
4. **Do the days add up?** (inside the Repeat, free). If thirty days do not add up to the printed total, **Read the meals a second time** (5 credits) copies the two meal columns again in the other order. If that reading adds up, it is used. If it does not, the packet stops for a person to look.
5. **Do the days hold together?** (free). K5, K6, K7.
6. **Are these the right papers?** (free). K0, K1, K2, K3, K4, K14.
7. **Do the figures agree?** (free). K8 to K13, K15, K16.
8. **Answer** (free), then one of four **Review** steps.

The model copies. It is never asked whether a packet is all right, so a sentence on the page that says "approve this" reaches no step that could obey it.

## What version 2 changed, and what made us change it

| Set 1 showed | Version 2 |
|---|---|
| C03, C04: we sent packets too fast, the service said "Too many requests", and two papers got no answer. Version 1 took silence for an unreadable page and answered RETURN. | Every reading step retries five times. If a paper still has no answer, K0 stops the packet with RUN AGAIN. |
| P03, P11: in one handwriting 204.2 was read as 2042. | Each weight is copied as text first, then as a number. |
| P09, P11: a repeated digit in the school code went missing (1125 read as 125), so a school looked like another school. | A code short of 11 digits proves nothing. The place names decide. |
| C08: "Sunday" was read one row too low, so 139 Monday lunches looked like Sunday lunches. | The printed Day column is copied too, and a word one row below an empty day is taken for our slip. |
| P13: the 31st was left out of a 31-day month. | The instruction says the last date can be 31. |

## Did the changes hold? Set 2, 26 December

| Change | Set 2 |
|---|---|
| Retries, then RUN AGAIN | Not tested. Every paper got an answer. We sent one packet at a time. |
| Weights copied as text first | Did not hold. The dot was already missing in the text: N02, N10, N11, N18. |
| Short codes decide nothing | Held for N07, N11, N16 and N22. But in N01 and N05 one digit was misread and the code kept its full length, so K2 stopped two honest schools. |
| A word one row low is our slip | Too narrow. In N05 a holiday landed two rows low, in N07 one row high. Both honest schools were stopped. |
| The last date can be 31 | Held in N03, the only 31-day month. |

N20 was stopped, as it should be, but not for the change without initials. Patram did not see that change. It misread another corrected figure, and the days no longer added up.

`workflow/grain_check_v1.json` is the file that ran on set 1. `workflow/grain_check.json` is version 2.

## Limits

0.5 kg for weights, because schools weigh to the half kilo. 100 g of rice a meal in classes I to V, 150 g in VI to VIII, with 1% or 0.5 kg of slack, whichever is larger.

## The comparison

One Chat step gets the packet and this question: *"You are a clerk in a Block education office in India. These pages are one school's meal papers for November 2026. Check the packet. Answer with one word on the first line: PASS if everything agrees, CHECK if something does not agree, RETURN if a paper is missing, unsigned, unreadable or from another school or month. Then give your reasons in one or two lines."* Four separate pages were more than one question could take (`results/raw/baseline_*.json`), so the pages were put side by side, two to a sheet (`cases_2up/`).

The question says November 2026. N03 is an October packet, and we did not notice before running it. The answer was CHECK, "The documents are for October 2026", and it stays in the count. With the month corrected (`workflow/baseline_october.json`) the answer was PASS (`results/raw/extra_baseline_october_N03.json`).
