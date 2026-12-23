# The head of METR in October 2023: "if I personally ran the world I would not be open-sourcing or scaling up current systems"

![The head of METR in a comment on the Alignment Forum, October 27, 2023, cut from the page and as wide as the card: "Given this, if I personally ran the world I would not be open-sourcing or scaling up current systems." Under it, set in type, the head of METR on X, May 22, 2026: "IMO, any 'reasonable' civilization would clearly be taking things much more slowly and carefully with AI." Then the person who led the writing of METR's new report on Anthropic, on X, December 22, 2026: "Risk assessors are subject to their own selection effects, too — you probably don't get into this line of work if you think risk is really small." At the bottom the first step of Dario Amodei's plan to pace AI, September 2026, cut from the page: "Each frontier AI company commits to giving ongoing, employee-like access to a team of embedded third-party evaluators (such as METR),"](CARD.png)

METR is a nonprofit that tests the most powerful AI models, Anthropic's among them. This page has what its founder and CEO wrote about scaling up and slowing down AI in 2023 and 2026, what has changed since, what the person who led the writing of METR's newest report on Anthropic said in December 2026, and what part such testers have in Dario Amodei's plan to pace AI.

These are the personal opinions of two people. METR's test reports do not call for a pause.

- **The tables:** [every passage quoted, word for word](tables/quotations.tsv), [the 40 pages of METR that were searched](tables/metr_pages_searched.tsv), [every sentence on pausing or slowing down in them](tables/every_sentence_on_pausing_or_slowing.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What it does not show:** [LIMITS.md](LIMITS.md).

## October 2023

[A comment on the Alignment Forum](https://www.alignmentforum.org/posts/dxgEaDrEBkkE96CXr/thoughts-on-responsible-scaling-policies-and-regulation?commentId=HMAL8nK47hD6XBTCw), October 27, 2023, under a post by Paul Christiano on safety policies of AI companies:

> I think it's true that it's defensible for an individual company/country, but I also think it's not sensible for the world to be doing this overall. It seems possible to me that key capabilities limitations of current LLM agents could be overcome with the right scaffolding and finetuning. (maybe ~1/1000). Given this, if I personally ran the world I would not be open-sourcing or scaling up current systems.

It begins: "I basically agree with almost all of Paul's points here." METR, which was called ARC Evals then, links to this comment in [its own article](https://metr.org/blog/2023-09-26-rsp/) on such policies, in footnote 3: "Views on regulation and scaling pauses vary within ARC Evals, but see some of Paul Christiano's views here and Beth Barnes's here."

It was the time of GPT-4. In March 2023 METR had written about [its tests of that system](https://metr.org/blog/2023-03-18-update-on-recent-evals/): "We think that, for systems more capable than Claude and GPT-4, we are now at the point where we need to check carefully that new models do not have sufficient capabilities to replicate autonomously or cause catastrophic harm"

The article of September 2023 is about companies that promise to stop when their AI gets too dangerous: "by committing to gate scaling on concrete evaluations and empirical observations, then (if the evaluations are sufficiently accurate!) we should expect to halt AI development in cases where we do see dangerous capabilities, and continue it in cases where worries about dangerous capabilities have not yet emerged." And: "An RSP might commit to an indefinite pause in such circumstances, until sufficient progress is made on protective measures."

## May 2026

[A thread on X](https://x.com/BethMayBarnes/status/2057865010546975201), May 22, 2026:

> We are likely on track to develop AI systems capable of causing human extinction/permanent disempowerment, quite possibly within the next few years
>
> IMO, any "reasonable" civilization would clearly be taking things much more slowly and carefully with AI. The benefits of getting upsides of advanced AI a little faster are small compared to the risks of getting it irrecoverably wrong, and we could lower these risks by going slower

The thread begins with "Here I'll give some personal opinions on how we should feel about the state of AI risk".

## December 2026

The person who led the writing of METR's report on the alignment of Anthropic's models, [on X](https://x.com/ajeya_cotra/status/2135506377087070252), December 22, 2026, at 4:43:03 PM Central time, on both sides:

> Companies have a local incentive to put the burden of proof on claims that current risks are high. This doesn't have to be nefarious; there are also selection effects that mean researchers at companies are likely to be relatively more optimistic about risks.
>
> Risk assessors are subject to their own selection effects, too — you probably don't get into this line of work if you think risk is really small. I ultimately think the healthiest option is to bring in many more voices.

And in the next post, three seconds later:

> If we cannot agree on feasible alignment standards, and the industry continues not to be able to make viable control claims, we'd likely need to aggressively pace the frontier.

## What METR's head has changed since 2023

On open models, on [the 80,000 Hours Podcast](https://80000hours.org/podcast/episodes/beth-barnes-ai-safety-evals/), June 2, 2025: "This is something I've changed my mind on a fair amount."

And on rules for AI companies, in the same talk: "I do think in general I prefer things that are like, "You have to do this mitigation," rather than just like, "Slow down.""

## Where such testers stand in Anthropic's plan

Dario Amodei, the head of Anthropic, published "We Must Pace the Frontier" in [September 2026](https://darioamodei.com/post/we-must-pace-the-frontier). It is

> a three-step plan with the goal of pacing the frontier: building AI at a balanced rate that aims to ensure its safety while still achieving its benefits and grappling with important geopolitical dilemmas. To be clear, pacing does not mean halting model training or technical progress, but ensuring companies take adequate time to align and safeguard their models, and for third party evaluators to confirm this.

The first of the three steps:

> Each frontier AI company commits to giving ongoing, employee-like access to a team of embedded third-party evaluators (such as METR), whose role is to verify adherence to safety practices and commitments, report incidents, and help assess the alignment of not just completed AI models but training pipelines and processes. This is the key step for verifiability of any pacing commitments

And [Anthropic on December 15, 2026](https://www.anthropic.com/news/policy-principles-embedded-evaluators): "We also plan to share more on how embedded evaluation fits into pacing frontier AI development, as part of our Frontier Safety Roadmap." "We hope these principles can help policymakers pass strong embedded evaluation laws in 2027."

## Check it

```sh
python3 -IB build/count.py --check
python3 -IB build/count.py --web
```

The last line is `count: PASS`. It needs Python 3 and nothing else. The first command holds this page against the tables. The second also loads METR's article, the podcast's transcript and Amodei's essay and looks up the passages in them. The posts on X and the comment have to be opened by hand.

## Who read it

The pages were read by Claude, an AI model made by Anthropic. Every passage on this page was found again in the saved pages by a program.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. `page/CUT_ran.png` is a sentence of the comment of October 27, 2023, `page/CUT_step.png` is the beginning of the first step of Amodei's plan, each set by a browser from the saved page with the site's own type, address and hash are in the `.json` beside each. On the card each part of a line has its own frame, so that the letters can be larger. The first step goes on after the comma, the card shows it up to there. The two posts of 2026 are set in our type, from `tables/quotations.tsv`. The color under the words is ours.
