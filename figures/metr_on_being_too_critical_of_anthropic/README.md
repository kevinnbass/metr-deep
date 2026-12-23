# Anthropic says that an outside tester's "pay and access should never depend on its findings". METR, which tests Anthropic, wrote in three reports that being too critical could cost it access

![Passages cut from the pages of Anthropic and METR. Anthropic, December 15, 2026, on outside testers: "An IVO's pay and access should never depend on its findings". METR, November 5, 2026: "if we are too critical of Anthropic for access limitations or making particular redactions, this might make other companies or Anthropic itself less willing to work with us in the future." Three marks, one for each of its three reports with this sentence: November 5, December 22 and December 22. Number one in METR's own ranking of what may have affected the report of November 5: "Considering impact on negotiations with other companies and possibility of Anthropic retracting access."](CARD.png)

METR is a nonprofit that tests the most powerful AI models. Its staff worked at Anthropic from August to December 2026 and wrote three reports. In the part on what may have influenced the work each of them has the same sentence:

> These assessments with companies are voluntary and we considered how this output would affect our future ability to do these assessments — for example, if we are too critical of Anthropic for access limitations or making particular redactions, this might make other companies or Anthropic itself less willing to work with us in the future.

**METR tells this itself, takes no pay from Anthropic, only free use of its models for the work, and stands by its findings.** The sentence is about criticism of what METR was not shown or had to black out. It is not about its findings on the models. Nothing here says that METR changed a finding.

- **The tables:** [the three reports](tables/reports.tsv), [every passage quoted, word for word](tables/quotations.tsv), [the 31 other posts of METR that were searched](tables/other_posts_searched.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What it does not show:** [LIMITS.md](LIMITS.md).

## What Anthropic wrote, and what METR wrote

| Day | Who | The words |
| --- | --- | --- |
| November 5, 2026 | METR, on Anthropic ([its report](https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/)) | "if we are too critical of Anthropic for access limitations or making particular redactions, this might make other companies or Anthropic itself less willing to work with us in the future" |
| December 15, 2026 | Anthropic, on testers of AI companies. IVO stands for independent verification organization ([its policy page](https://www.anthropic.com/news/policy-principles-embedded-evaluators)) | "If developers choose and pay their own IVOs, they may shop for lenient ones, and IVOs may be incentivized to soften their findings to win future work." And further down: "An IVO's pay and access should never depend on its findings, and both sides should disclose any financial ties, including support like free model credits." |
| December 22, 2026 | METR, on Anthropic ([first](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/) and [second](https://metr.org/blog/2026-12-22-anthropic-control-assessment/) report) | the sentence of November 5, twice |

METR wrote its sentence before Anthropic's page came out, and not as an answer to it. Anthropic's first sentence is about testers who are chosen and paid by the company. METR is chosen by Anthropic and is not paid. The second sentence is about access, too.

## The three reports

| Published | Subject | Work at Anthropic | Where the sentence stands |
| --- | --- | --- | --- |
| November 5, 2026 | [AI R&D acceleration](https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/) | August 12 to October 29, 2026 | Process transparency disclosures |
| December 22, 2026 | [Worst-case misalignment of the models](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/) | September 28 to December 11, 2026 | Appendix H, Process Disclosures |
| December 22, 2026 | [Control and monitoring of AI agents](https://metr.org/blog/2026-12-22-anthropic-control-assessment/) | October 8 to December 11, 2026 | Disclosures |

The sentence is the same in all three, letter for letter. It does not stand in the 31 other posts on METR's site from June 2025 to December 22, 2026 that were searched. The three are the reports that METR wrote on its work at Anthropic from August to December 2026. The 31 are not METR's whole blog.

## What METR ranks first

METR's rules require it to name "any other factors that may have affected our outputs". The report of November 5 has a list of them: "In order of impact, from highest to lowest:"

1. "Considering impact on negotiations with other companies and possibility of Anthropic retracting access." The sentence above belongs to this point.
2. "We made significant clarity edits, particularly to the Risk Report Review, in response to feedback." And: "In some cases we felt this feedback toward METR staff was overly forceful, but Anthropic was receptive to our feedback on this point and we hope to develop more detailed processes and guidelines for this in the future. We do not think the final assessment or the Risk Report Review is significantly distorted by this."

And what it does about the first point:

- "We want to avoid disincentivizing companies from sharing relevant evidence with us that they then redact the details of, so we try to focus discussion of limitations from redactions on cases where they impacted our ability to communicate our most core conclusions and uncertainties."
- "We avoid more detailed process descriptions that would disincentivize companies from doing exploratory collaborations or would make them feel that they need to have everything locked down and avoid changing their mind or discovering new information while working with us."

## What Anthropic held back in that project

- **The evidence.** "Anthropic redacted a majority of the evidence we found most informative for these conclusions." And: "As a consequence, the public has to rely on METR's judgment much more than would be ideal, given the weight of the questions answered here." ([METR](https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/))
- **A part of the job.** "The contracted scope of this project originally included a verification of Anthropic's compute allocation, especially the allocation between capabilities and safety. However, Anthropic changed the scope of this project midway to exclude compute verification and instead just focus on AI R&D acceleration. This component was canceled before METR came to any substantive conclusions on compute usage at Anthropic. Anthropic stated this was due to wanting to keep the engagement focused on risk assessment for the time being, and that it would revisit compute allocation verification later on." ([METR](https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/))

**In December.** Both reports of December 22 say: "Except as explicitly noted in this report, Anthropic redacted no additional information that was material to our conclusions" ([first](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/), [second](https://metr.org/blog/2026-12-22-anthropic-control-assessment/)). The person who led the writing of the first one wrote on X: "We had near-employee access, we chose our scope, and very little was redacted." ([post](https://x.com/ajeya_cotra/status/2135506377087070252))

## What speaks for METR

- **It says all of this openly.** "To mitigate informal pressures, we generally aim to share enough of the relevant evidence for the public to arrive at its own conclusions" ([METR](https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/)).
- **No pay.** "No fees are paid in either direction. Tokens and credits provided to METR assessors are free, and each party covers its own costs." ([November](https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/)) "METR did not request or receive compensation for this assessment." ([December](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/))
- **It has criticized Anthropic in public.** In November METR wrote of Anthropic's own risk report: "we believe the public report overall understates the level of acceleration that was occurring" ([METR](https://metr.org/blog/2026-11-05-rd-section-anthropic-risk-report-august-2026-review/)).
- **It decides on its methods and conclusions.** "METR retains sole discretion over methodology and conclusions." ([METR](https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/)) And in December, on the changes after Anthropic's feedback: "we stand by our substantive claims and conclusions" ([METR](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/)).
- **Its rules became stricter.** "At the start of the project, one participating team member was in discussions with Anthropic about a possible role. They received an offer and declined it." METR writes that "we required that all of their work incorporated into the assessment was thoroughly checked" by a colleague without a conflict. "Going forward, our updated COI policy, applied to risk assessments starting after October 9, 2026, would simply require recusal in such a situation." ([METR](https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/), [the policy](https://metr.org/coi-policy.pdf))

## What Anthropic wants to make law

"We believe embedded evaluation should be required across the industry, and we urge policymakers to pass such laws in 2027." On who should choose the testers: "Ideally, IVOs should be funded and selected independently of the developers they assess, for instance, through a pooled fund and a neutral process for assigning them. However, this may not be possible everywhere in the short run, and it may be necessary for developers to choose and pay their IVOs directly so that evaluations are not delayed." On companies that want to end the work with a tester: "To prevent retaliation, they could be required to explain their reasons to the government, have a replacement in place before the outgoing IVO leaves, and provide reasonable severance." ([Anthropic](https://www.anthropic.com/news/policy-principles-embedded-evaluators))

A law of this kind could take away METR's reason to worry, if a neutral body chooses. As long as the company chooses, its tester still needs to be chosen again.

## Who told part of it

Sulat wrote on November 29, 2026 that by METR's own words "being too critical of Anthropic's redactions could make companies less willing to give METR access in future, which shaped how much process detail it published" ([Sulat](https://news.sulat.com/2026/11/29/commons-anthropic-metr-report/)). Before all three reports, on September 16, 2026, the writer SE Gyges argued: "METR is not capable of being a meaningful check on Anthropic." ([LessWrong](https://www.lesswrong.com/posts/eeJB8x2pK8injCuBN/is-metr-a-meaningful-check-on-anthropic)). Anthropic's own warning beside METR's sentence was not found anywhere. X was not searched.

## Check it

```sh
python3 -IB build/count.py --check
python3 -IB build/count.py --web
```

The last line is `count: PASS`. It needs Python 3 and nothing else. The first command holds the tables against this page. The second also loads the pages of METR and Anthropic and looks up every passage in them.

## Who read it

The pages were read by Claude, an AI model made by Anthropic. Every passage on this page was found again in the saved pages by a program.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. `page/CUT_rule.png` is a sentence of Anthropic's page, `page/CUT_metr.png` and `page/CUT_rank.png` are two passages of METR's report of November 5, 2026, each set by a browser from the saved page with the site's own type, address and hash are in the `.json` beside each. On the card each part of a line has its own frame, so that the letters can be larger, and both passages of METR stand at one scale. Anthropic's sentence goes on after the comma, with the financial ties. The card shows it up to there. The color under the words is ours. The three marks are the three rows of `tables/reports.tsv`.
