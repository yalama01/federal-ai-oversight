# Inventory codebook: "Human in the Loop, on Paper" applied to federal AI use case inventories

Version 1, December 2026. Adapted from the provision-level codebook (`scorecard/codebook.md`, v1 draft) used for the oversight scorecard.

## Unit of analysis

One AI use case as reported in OMB's consolidated federal AI use case inventory:

- **2024**: uses marked rights-impacting, safety-impacting, or both under M-24-10 (351 uses).
- **2025**: uses marked "High-impact" under M-25-21 (445 uses).

The main analysis covers uses **in operation**: 2024 stages "Operation and Maintenance" and "Implementation and Assessment"; 2025 stages "Deployed" and "Pilot" (269 and 250 uses). Pre-deployment and retired uses are kept in the data but are not required to report the minimum practices.

## Two scores per measure

Each measure is scored 0 to 2 twice.

- **`*_described`** uses only what the agency wrote in its own words: the free-text fields (purpose, benefits, outputs, potential impacts or key risks, and in 2024 the explanation fields for human involvement, disparity testing, no appeal, and opt-out).
- **`*_claimed`** also credits the agency's multiple-choice answers (for example "Appeal process established" or "Yes, by the CAIO").

The gap between the two is the point of the exercise: how much of the oversight an agency reports is a checkbox, and how much is described well enough that an outsider could check it.

## Measures (0 to 2 each, 14 total)

| # | Column | 0 | 1 | 2 |
|---|---|---|---|---|
| 1 | `who` | No human reviewer mentioned | A human reviews or receives the output; no role, or a role without training or qualification | Named role reviews the output, plus stated training or qualification (or, for `claimed`, the 2025 training practice marked "established") |
| 2 | `override` | Nothing on human authority | Output described as advisory (a lead, recommendation, aid, flag for review), or a system-level fail-safe; for `claimed`, the 2024 answer "some individual decisions require direct human oversight" or a 2025 fail-safe marked "Yes" | Text says a human makes the final decision, or can accept, reject, change or override the output |
| 3 | `case` | No per-case review | Text says each, every or all outputs (or all non-matches, flags, drafts) are reviewed by a person | Per-case review plus a record that it happened |
| 4 | `metrics` | None | Performance tracking described (accuracy, error rates, drift, false positives, being monitored or tested); for `claimed`, monitoring marked established | Metrics on the review itself: override rates, agreement rates, review time, share of outputs reviewed or rejected |
| 5 | `audits` | None | Testing or evaluation results described; for `claimed`, testing or impact assessment marked "Yes" | Testing across demographic groups, plus an independent reviewer |
| 6 | `recourse` | None | Text mentions appeal, contest, redress, correction, opt-out or a human alternative; for `claimed`, notice or opt-out marked "Yes" | For `claimed` only: appeal process marked established. The free text never spells out an unqualified right to appeal, so `described` cannot reach 2 in practice |
| 7 | `checks` | None | Text mentions an independent review, third-party test, oversight board or inspector general; for `claimed`, independent review by the CAIO | For `claimed` only: independent review by an oversight board or another office not involved in development |

## Grades

Same thresholds as the provision codebook:

- `m3_5` = case + metrics + audits (0 to 6).
- **On paper** if m3_5 is 0 or 1, or total is 0 to 4.
- **Measurable** if total is 10 or more and m3_5 is 4 or more.
- **Partly measurable** otherwise.

## Coding rules

1. Free text is coded with sentence-level keyword rules (`src/code_rubric.py`). A measure is credited only when the cue words appear in the same sentence (for example a human role and a review verb).
2. Sentences that say AI *reduces*, *replaces* or *automates* manual review are not credited as human review.
3. A risk that is only named ("risks include false positives") is not credited as tracking.
4. "In progress", blank and waived answers score 0. "Not applicable" scores 0.
5. Boilerplate: a potential-impacts answer repeated word for word on three or more uses from the same agency and year is flagged (`impacts_boilerplate`).
6. Multiple-choice answers are mapped to a common vocabulary (Yes, In progress, No, Not applicable, Waived, Blank) in `src/prepare.py`. A few 2025 rows put monitoring answers in the training column; those are kept and flagged (`training_field_mismatch`).

## Validation

The rules were developed on a random sample of 40 in-use uses (`validation_sample_rules.csv`). They were then checked against blind hand coding of a separate random sample of 50 (`validation_hand_codes.csv`, coded from the text before the rule scores were looked at). Results are in `validation_agreement.csv` and in the notebook. The rules score slightly lower than hand coding (mean total 1.16 vs 1.48), so the rule-based scores are best read as a lower bound. Grades agreed on all 50.

A second human coder for the same 50 uses, to report inter-rater agreement between people, is the main open task.

## Limits

- The inventories are self-reports. This codes what agencies say, not what they do.
- 2024 DOJ entries in the consolidated file have no extension or practice answers at all, and VA's 2025 public inventory has no high-impact practice columns. Those uses score 0 on every `claimed` measure because nothing was published, not because nothing exists.
- The 2025 inventory was posted (December 2025 to January 2026) before the M-25-21 compliance deadline of April 3, 2026. "In progress" was a legitimate answer at the time.
