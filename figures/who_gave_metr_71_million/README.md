# METR raised about $71 million in six months. One grant on the public record fits, $350,000

![71 pale squares, one for each million dollars, with a third of one square in color for the $350,000 from the Packard Foundation, and METR's own sentence on the $71 million below them](CARD.png)

METR tests the most powerful AI models and says whether they are getting out of hand. On December 22, 2026 a co-founder of Anthropic wrote that "state or federal laws should mandate embedded evaluation at every frontier AI developer", in a post about METR's two months inside Anthropic. This page asks who pays for METR.

On August 14, 2026 METR wrote: "In the last 6 months, METR raised commitments of around $71 million." It did not say from whom, or how much each gave.

| What the public record has for 2026 | Amount | Share of $71 million |
| --- | ---: | ---: |
| One grant of the Packard Foundation, which fits the six months | $350,000 | 0.5% |
| With a recommendation of the Survival and Flourishing Fund, money of Jaan Tallinn, which may belong to it | $1,125,000 | 1.6% |
| With the fund's whole pledge to match other people's gifts, which may belong to it | $2,551,000 | 3.6% |

**So in the widest count, more than 96 of every 100 dollars have no public source.**

METR does name supporters. Its About page has 17 of them, from The Audacious Project to "individuals from Jane Street", and no amount beside any. [All 17](tables/supporters_metr_names.tsv).

- **The tables:** [what is on record for 2026](tables/on_record_for_2026.tsv), [the three counts](tables/three_counts.tsv), [earlier money, which is not part of the $71 million](tables/earlier_money.tsv), [the words quoted here](tables/words.tsv).
- **The search behind it:** [the record of September 16, 2026](../../README.md), 11,583 saved files with thousands of different documents: tax returns, grant lists and archived pages. Claude, an AI model, read the pages of METR, Packard and the fund again on December 22, 2026. All addresses are in [sources.tsv](sources.tsv).
- **What it does not show:** that anything is wrong with the money, or that METR refused to say. See [LIMITS.md](LIMITS.md).

## What METR takes from AI companies

No money, by its own word: "We have not accepted funding from these companies, and we do not accept donations made by or at the direction of their staff." For the report of December 22 it says: "METR did not request or receive compensation for this assessment."

It does take free use of their models: "frontier AI companies currently provide a significant amount of free tokens for our evaluations, research, and engineering." Tokens are the units in which use of a model is sold.

Anthropic's co-founder puts a size on it. One of the two reviews "used our own models so heavily that, by METR's estimate, this would have cost about $100 million at public API prices (the actual cost to us was substantially less)". That is a list price and not a payment.

## Two supporters who are also close to Anthropic

- **Jaan Tallinn** led Anthropic's Series A, its first large funding round, in 2021, by Anthropic's own release. The recommendation of 2026 names Tallinn as the source of the money.
- **Jane Street**, the trading firm, is named as an investor in Anthropic's releases, the latest on its Series H. METR thanks "individuals from Jane Street" and not the firm. The page does not say who or how many they are.

## Check it

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. The sources are short, each number stands on one page.

## Who read it

The pages were read by Claude, an AI model. The search of September was run by programs and by several AI models, and its rules stand in the [front page of this repository](../../README.md).

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. `page/CUT.png` is a cut from METR's funding update of August 14, 2026, https://metr.org/blog/2026-08-14-funding-update/ . It shows two whole lines, as an ordinary browser 360 points wide showed the page on December 22, 2026, nothing set anew. The color under the words is ours. The hash of the page and the place of the cut are in `page/CUT.json`. The part of a square in color is $350,000 of one million, true to scale, from `tables/three_counts.tsv`.
