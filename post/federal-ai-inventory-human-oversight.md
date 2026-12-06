Federal rules for government AI keep returning to one safeguard: a human. OMB's current policy, memo M-25-21, says agencies "must ensure human oversight, intervention, and accountability" for high-impact AI, and that people affected by AI-enabled decisions get a timely human review and a chance to appeal. Every year, agencies also publish an inventory of the AI they use, and for their riskiest systems they report whether those safeguards are in place.

That makes the inventory a test of a simple question: **if you only had what agencies publish, could you tell whether the human oversight is real?**

I coded every high-risk use in the last two federal inventories to find out. The short answer is no. Most entries say nothing checkable about who reviews the AI's output, whether that person can overrule it, or how anyone would know if they don't. The 2025 form asks less than the 2024 form did, and for many of the same systems agencies wrote less about oversight in 2025 than the year before.

**What I looked at**

OMB consolidates agency inventories and publishes them on GitHub. I used two files:

- **2024** (under M-24-10): 2,133 use cases, of which 351 were marked rights-impacting, safety-impacting, or both.
- **2025** (under M-25-21): 3,611 use cases, of which 445 were marked high-impact. Of those, 250 were deployed or in a pilot, 140 were still in development, and 55 had been retired.

I focus on uses that were actually in operation: 269 in 2024 and 250 in 2025. Development-stage systems aren't required to report the safeguards yet.

For each use I recorded the agency's multiple-choice answers on the required practices, and coded everything the agency wrote in its own words with an adapted version of the rubric from my [human oversight scorecard](/oversight/human-in-the-loop). It has seven measures, each scored 0 to 2:

1. **Who reviews.** Is a human named, and is their role or training stated?
2. **Can they overrule the AI.** Is the output only advisory, and does the text say the person makes the final call?
3. **Does each case get reviewed.** Or only some?
4. **Is the review tracked.** Override rates, agreement rates, time spent per case.
5. **Testing across groups.** Has performance been tested for different groups of people, with someone independent looking?
6. **Appeal.** Can the affected person contest the outcome?
7. **Independent check.** Does anyone outside the team that built it review it?

Each use gets two scores: one that counts only what the agency described in its own words, and one that also credits checkbox answers like "appeal process established." The gap between them shows how much of the oversight is asserted rather than explained. The full codebook, code and data are in the [GitHub repository](https://github.com/yalama01/federal-ai-oversight).

**Finding 1: For about half of the high-impact AI in use, nothing is reported at all**

![Status of the required practices for high-risk AI uses in operation, 2024 and 2025](/blog/federal-ai-oversight/fig1_practice_status.png)

In the 2025 inventory, 122 of the 250 high-impact uses in operation have no answer for any of the eight required practices. 101 of them are at the Department of Veterans Affairs, which reports more high-impact AI than any other agency (215 uses, 94 of them deployed). According to OMB's own sourcing notes, VA's public inventory spreadsheet doesn't include the high-impact practice columns at all. VA may well have reported this to OMB directly. The point is that the public can't see it.

2024 looks even emptier, for different reasons. 114 of the 269 uses in operation had a one-year extension, so agencies weren't required to fill in the practice fields. All 115 of DOJ's uses in operation have no extension status and no practice answers in the consolidated file. Only 44 of the 269 answered any practice question.

**Finding 2: Where agencies did answer, most said "in progress"**

Of the 128 high-impact uses in operation that answered in 2025:

- **16** say an appeal process is established. 78 say it is in progress, 30 say not applicable, and 4 say law or operations preclude an appeal.
- **8** answer "Yes" to all eight practices: 6 at DHS and 2 at SSA.
- **37** report an independent review. 31 of those were done by the agency's Chief AI Officer, the official responsible for the agency's AI program. 5 were by another office not involved in development, and 1 by an oversight board.

This needs context. M-25-21 gave agencies until April 3, 2026 to put the practices in place or stop using the system. The 2025 inventories were posted around January 2026, a few months before that deadline. "In progress" was a legitimate answer at the time, and this data can't say whether those systems met the deadline. The 2026 inventory should answer that.

![Appeal process status for 2025 high-impact uses in operation, by agency](/blog/federal-ai-oversight/fig2_appeal_by_agency.png)

The pattern differs by agency. DOJ marked all eight practices "in progress" for 73 uses. DHS marked appeal "not applicable" for 21 of its 39 uses in operation, including several facial recognition systems used in investigations and at the border.

**Finding 3: The answers are often copied word for word**

Copy-pasted answers don't tell you anything about the specific system. Some examples:

- In 2025, DOJ gave the same one-sentence "potential impacts" answer for 73 different high-impact uses, from license plate readers to facial recognition: *"Consistent with Executive Orders and OMB guidance, the case owner relied on DOJ AI governance practices to evaluate impacts and risks."*
- 127 uses in operation answered the 2025 "potential impacts" question. Those answers contain only 43 distinct texts.
- In 2024, VA described 58 of its rights- or safety-impacting medical devices with the same two lines: an "FDA-cleared medical device to assist clinicians," plus a link to the FDA clearance.

The 2024 form had one question that went straight at human oversight: can the AI make a decision with a significant impact on rights or safety without direct human involvement? The answer meaning "no" was worded *"Some individual decisions or actions require direct human oversight."* Of the 38 uses in operation that answered, 37 chose it. Taken literally, the answer only promises that some decisions get a human.

**Finding 4: On the rubric, almost nothing is measurable**

![Average rubric score per measure, described vs claimed](/blog/federal-ai-oversight/fig3_rubric_scores.png)

Counting only what agencies wrote in their own words, 518 of the 519 uses in operation come out **"on paper"**. That means the text gives an outsider no way to check per-case review, review metrics, or testing across groups. None is "measurable." The highest total any use reached is 5 out of 14.

The individual measures show where the gaps are:

- **43%** of uses mention a human who reviews or receives the output at all. Only 2 name the role *and* say how that person is trained or qualified.
- **15** uses (3%) say the person can overrule the AI or makes the final decision. Most others describe the output as a "lead," a "recommendation," or an "aid," which implies human judgment but doesn't say who has the last word.
- **12** uses (2%) say that every output gets human review, for example *"All nonmatches are reviewed by human examiner"* (ICE's biometric check-in app, 2024).
- **4** uses describe tracking anything about the review itself, such as how often reviewers disagree with the system.
- **3** uses mention an appeal in the agency's own words, and **3** mention an independent reviewer.

Adding the checkbox answers moves 65 uses up to "partly measurable," mostly at DHS, VA (2024) and SSA. The checkbox measures are where the two scores split furthest. Appeal, independent check, tracking and testing average close to zero in the agencies' own words and noticeably higher once checkboxes count. In other words, agencies more often tick that a safeguard exists than describe it.

The best-described entries show what a useful answer looks like. VA's 2024 entry for STORM, an opioid overdose and suicide risk model, explains that flagged patients go to an interdisciplinary clinical team, that the team’s recommendations are documented in the medical record, and that the program’s effect on mortality was evaluated. Its 2024 entry for Quantra, a mammography tool, says interpreting radiologists "retain the ability to 'accept' or 'reject'" its output. Those few sentences cover who reviews, whether they can overrule, and how it was tested.

**Finding 5: Oversight descriptions got shorter between 2024 and 2025**

I matched uses that appear in both years by agency and name. For the 125 matched uses in operation both years, the average described score fell from 1.38 to 0.97. The score fell for 47 uses and rose for 13. VA's 2025 entries are longer than its 2024 ones overall, but the extra text describes what the system does, not how people check it. VA's entry for REACH VET, its suicide risk prediction model, fell from 4 to 1. STORM fell from 5 to 2.

Part of this follows from the forms. The 2025 form dropped the 2024 questions about direct human involvement and the free-text explanations for why no appeal or opt-out is offered. All of its oversight questions are multiple choice. The only free-text risk question asks about "potential impacts."

I also traced the 88 uses that had a 2024 extension to their 2025 entries. 24 had been retired and 6 were back in development. Of the 88, 4 report an established appeal process in 2025, 5 say appeal is not applicable, and 79 report nothing.

**What would make the inventory useful for oversight**

None of this shows that oversight is absent. A VA radiologist may well review every flagged scan. What it shows is that the public record doesn't let anyone check. A few changes to the inventory form would fix most of that, and none needs new law:

1. **Ask who reviews and what they can do.** Ask for the role of the reviewer and whether they can reject or change the AI's output for an individual case, not just whether "human oversight" exists.
2. **Ask whether every case is reviewed.** "Some individual decisions require human oversight" should not be the only alternative to full automation.
3. **Ask for one number.** For high-impact uses in operation, report the share of outputs a human reviewed and how often reviewers overrode the system.
4. **Require a reason for "not applicable" on appeals,** as the 2024 form did for "no".
5. **Have OMB check that the high-impact columns are present** before an inventory counts as submitted, so that no agency's public version omits them.

**Limits**

- **Self-reports.** The inventory is what agencies say about themselves. I code the description of oversight, not oversight itself.
- **Automated coding.** I coded the free text with keyword rules applied sentence by sentence, then checked them against my own blind hand coding of a separate random sample of 50 uses. Agreement on "who reviews" was κ = 0.62 and on "can overrule" κ = 0.50. The rules scored slightly lower than hand coding on average (1.16 vs 1.48 out of 14), so treat the rule scores as a lower bound. The grade ("on paper") was the same for all 50. A second human coder is the next step, and the hand-coded sample is in the repository for anyone who wants to try.
- **Timing.** The 2025 snapshot predates the M-25-21 compliance deadline. The comparison with 2024 also mixes two different risk definitions: "rights- or safety-impacting" under M-24-10, and "high-impact" under M-25-21.
- **Consolidated data.** I used OMB's consolidated files, not each agency's own spreadsheet. Where an agency's column is missing from the consolidated file (VA 2025, DOJ 2024 practices), I report it as not reported, not as absent.

The [notebook, data and codebook](https://github.com/yalama01/federal-ai-oversight) reproduce every number here. If you work on these inventories, inside or outside government, and see something I got wrong, I'd like to hear about it.

*Data: OMB, [2024 Federal AI Use Case Inventory](https://github.com/ombegov/2024-Federal-AI-Use-Case-Inventory) and [2025 Federal Agency AI Use Case Inventory](https://github.com/ombegov/2025-Federal-Agency-AI-Use-Case-Inventory). Policy: [OMB M-25-21](https://www.whitehouse.gov/wp-content/uploads/2025/02/M-25-21-Accelerating-Federal-Use-of-AI-through-Innovation-Governance-and-Public-Trust.pdf). Earlier analyses of the inventories' completeness: [CDT on the 2024 inventories](https://cdt.org/insights/exploring-the-2024-federal-ai-inventories-key-improvements-trends-and-continued-inconsistencies/), [Brookings](https://www.brookings.edu/articles/assessing-the-state-of-ai-adoption-across-the-federal-government/), [Brennan Center on DHS](https://www.brennancenter.org/our-work/analysis-opinion/dhss-ai-inventory-reveals-limits-federal-ai-transparency-law).*
