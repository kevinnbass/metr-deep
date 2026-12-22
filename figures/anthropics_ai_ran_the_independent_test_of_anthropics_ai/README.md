# Anthropic's AI ran the independent test of Anthropic's AI

![Five rows. The AI that was tested, the AI that ran the experiments, the laptops and the desks, and the right to redact parts of the report are Anthropic's. The first word of the title is Independent. Below them the row of METR's checklist that says so](CARD.png)

On December 22, 2026 METR, a group that tests the most powerful AI models, published an "[Independent Assessment of Plausible Worst-Case Misalignment in Anthropic Models](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/)". Its team had worked inside Anthropic from September 28 to December 11. This page asks who did the work, in METR's own words.

| The thing | Whose | Where the report says it |
| --- | --- | --- |
| The AI that was tested | Anthropic's | the title |
| The AI that ran the experiments | Anthropic's | "[implemented all of our experiments](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#aef-1-checklist)" |
| The laptops and the desks | Anthropic's | "[Anthropic laptops and desks](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#setup-and-access)" |
| The right to redact parts of it | Anthropic's | "[Anthropic had the right to redact](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#the-nature-and-impact-of-redactions-in-this-report)" |
| The first word of the title | Independent | the title |

**The checklist says it in one row.** The report ends on a checklist for outside testers. Row 3.3 recommends that "The evaluator ran the evaluations themselves via direct system access." METR's answer is "Partially", with this note: "Anthropic's agent ensembles entirely mediated our access to data and infrastructure and implemented all of our experiments." Agent ensembles are teams of AI agents built on Anthropic's models.

- **The code:** "no METR researcher wrote or read any code". METR adds that this is "a common workflow among Anthropic researchers".
- **The reading:** about a thousand of these teams sent METR "over 100 million words". "We carefully read only an extremely small fraction of this information". Of the transcripts that looked worst, people read a few hundred for at least a few minutes each.
- **What the AI left out:** the teams "initially filtered over 90% of RL data from our search", the data from training. METR "had to go back and forth" until most of the available data was in, and in the end 15 to 20 percent stayed out.
- **The check inside METR:** the senior person who reviewed the work "was not able to understand the full provenance of most statistics or look at most underlying data", though the rest met METR's usual quality.
- **The example that is missing:** "We skipped the first example in our random order because our agent ensembles initially refused to let us read it in full".
- **The changes:** "We made very substantial changes in response to Anthropic's feedback." That feedback was "mostly focused on ways we might be overstating or overestimating the level of risk, rather than ways we might underestimate it".
- **The requirement that was not met:** row 4.6 requires that "The system provider did not have authority to redact results to conceal concerning findings." In the column on whether that was fulfilled METR writes **No**. Its note says that Anthropic could require removals "but not solely because it is unfavorable to Anthropic".
- **The day:** Anthropic used its right to have the report held until December 22, and gave as the reason that this was "due to the release of Opus 5.6".

**What METR did itself:** it chose the questions and the methods, wrote the report and answers for it. It was not paid, it says all of the above openly, and it stands by its conclusions. See [LIMITS.md](LIMITS.md).

- **The tables:** [the five rows](tables/rows.tsv) and [every passage word for word, with its section](tables/words.tsv).
- **The sources:** [sources.tsv](sources.tsv).
- **What it does not show:** that Anthropic wrote the report, paid for it or changed a finding against METR's will. See [LIMITS.md](LIMITS.md).
- **More on METR here:** [who gave METR $71 million](../who_gave_metr_71_million/).

## Why it matters

The same day a co-founder of Anthropic wrote that "[state or federal laws should mandate embedded evaluation at every frontier AI developer](https://x.com/Sam_McCandlish/status/2135454597938553079)". This report is what such an evaluation looks like today.

## Check it

```sh
python3 -IB build/count.py --check
python3 -IB build/count.py --page SAVED_PAGE.html
```

The first line checks the tables against this page. The second looks up every passage in a saved copy of METR's report. The last line of both is `count: PASS`.

## Who read it

The report was searched by a program and by Claude, an AI model made by Anthropic. Every passage on this page was found again in the saved report by the program. Claude did not read all of the report's appendices line by line.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. `page/CUT.png` is a cut from row 3.3 of the checklist at the end of METR's report, https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/ . It shows the row from its second column on, as an ordinary browser 578 points wide showed the page on December 22, 2026, nothing set anew. The number of the row and its last sentence, which points to two other sections, are left out. The color under the words is ours. The hash of the page and the place of the cut are in `page/CUT.json`. The five rows come from `tables/rows.tsv`.
