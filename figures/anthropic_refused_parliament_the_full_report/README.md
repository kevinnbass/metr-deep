# Anthropic refused twice to show a committee of the British Parliament what it cut out of an outside report on its AI

![A row of days from November 27 to December 16, 2026. A committee of the British Parliament asks on November 27, on December 4 and on December 16. Anthropic says no on December 4 and on December 11 and publishes its paper on the law that it wants on December 15. Below, cut from the letters and the paper: December 4, "We accept that this makes it hard for others to verify METR's work." December 11, "Unfortunately, we are not able to provide it." December 15, "As AI models grow more powerful, the public should not have to take developers at their word that these systems are safe." And in the same paper: "Developers should also be able to redact sensitive information, but not to hide unfavorable findings."](CARD.png)

On November 5, 2026 METR, a nonprofit, published [a report](https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/) on how much AI speeds up Anthropic's own research. Anthropic had taken a large part of the evidence out. A committee of the House of Commons asked for it, first openly and then in confidence. Anthropic said no both times. Four days after the second no it published [a paper](https://www.anthropic.com/news/policy-principles-embedded-evaluators) on the laws that it wants, and the first sentence is:

> As AI models grow more powerful, the public should not have to take developers at their word that these systems are safe.

| Day | What happened |
| --- | --- |
| October 13, 2026 | Anthropic's head of policy for Europe, the Middle East and Africa answers questions before [the same committee](https://committees.parliament.uk/oralevidence/18134/html/) |
| November 5, 2026 | METR's report comes out with redactions |
| November 27, 2026 | The committee asks for the full report, or for what was taken out |
| December 4, 2026 | Anthropic: "we are not able to provide the Committee with the unredacted report or with the omitted information" |
| December 4, 2026 | The committee asks again, "on a confidential basis" |
| December 11, 2026 | Anthropic: "Unfortunately, we are not able to provide it." |
| December 15, 2026 | Anthropic publishes its paper on outside testers |
| December 16, 2026 | The committee asks for a private reading room and calls Anthropic for February 2, 2027 |

The committee wanted an answer to the last letter by December 22, 2026. On December 23, 2026 at 6 AM Central time it had published none.

- **The five letters, whole:** [below](#the-five-letters-whole), and as [a table](tables/letters.tsv). [The six days](tables/the_days.tsv) in the picture.
- **Every passage quoted, word for word:** [quotations.tsv](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What it does not show:** [LIMITS.md](LIMITS.md).

## The two refusals

December 4: "We accept that this makes it hard for others to verify METR's work. This is a trade-off, and one that we continue to assess."

December 11: "As set out in our letter of 4 December, the redacted material could accelerate other AI developers. This is a safety concern as well as a commercial one." In the same letter Anthropic offers a private briefing "on the published report, and on why the redacted information is especially sensitive".

## What Anthropic's paper says about taking things out

The [paper](https://www.anthropic.com/news/policy-principles-embedded-evaluators) of December 15 wants outside testers, called IVOs, inside the big AI companies: "We believe embedded evaluation should be required across the industry, and we urge policymakers to pass such laws in 2027." On what they may publish, principle 5 says:

> IVOs should be able to publish their key findings on both internal and released models without the developer's editorial control, even when those findings are unfavorable.

And further down:

> Developers should also be able to redact sensitive information, but not to hide unfavorable findings. There should be clearly defined grounds for redaction, such as public safety, intellectual property, legal obligations, and privacy, and developers should aim to keep redactions to a minimum. Reports should say in general terms what was redacted and why, and IVOs should be able to raise objections to redactions they disagree with.
>
> Governments may need more detail than a public report can include. If so, they could be allowed to review a less redacted version, but only once strong legal and security protections are in place. A leak could help attackers break into or misuse developers' systems, or help authoritarian regimes or developers not covered by these laws move toward uncontrolled recursive self-improvement.

The law that it asks for would bind Anthropic, too.

## What METR says about the redactions

The report has no black bars. Its web page has a mark in square brackets in six places, among them "[redacted]" and "[this graph was redacted by Anthropic]". For the rest METR writes: "We share a table of important evidence we were and were not able to discuss given the redactions in our process section below. All redactions that were important for our conclusions are covered by our descriptions in that table or other in-line descriptions in the report below." From the summary of the redactions at the top:

> As part of this assessment, Anthropic had rights to redact any non-public information in this post. [...] While we were able to freely share our highest-level conclusions about risk, Anthropic redacted a majority of the evidence we found most informative for these conclusions. Anthropic described the redactions as "aimed at removing confidential information that could accelerate other AI developers." [...] Much of the redacted evidence we viewed had multiple plausible interpretations, and both METR and Anthropic researchers have significant uncertainty about how to synthesize the evidence into a holistic picture. This makes it hard for the public to judge this evidence themselves, reconcile it with evidence from other sources, and come to their own conclusions (i.e. this report does not achieve 'transparency about evidence'). As a consequence, the public has to rely on METR's judgment much more than would be ideal, given the weight of the questions answered here.

And in the form that METR filled out on its own independence:

| The form | Answer | METR's note |
| --- | --- | --- |
| 4.1 Requirement: The evaluator shared sufficient methodological details to allow for independent review of the results. | No | This was not possible due to redaction requirements. |
| 4.4 Recommendation: The system provider did not misrepresent the evaluation's findings. | Yes | As of the extended deadline (November 3). |
| 4.6 Requirement: The system provider did not have authority to redact results to conceal concerning findings. | No | Anthropic had unilateral redaction rights. |

METR's [next report](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/) on Anthropic came out on December 22, 2026, and it is on another subject: "Between Sep 28, 2026 and Dec 11, 2026, a team of researchers from METR was embedded at Anthropic to investigate misalignment in Anthropic models." In that one, METR writes, "Except as explicitly noted in this report, Anthropic redacted no additional information that was material to our conclusions".

## What Anthropic told the same committee in October

On October 13, 2026 the committee heard four AI companies. The chair asked: "Can you assure the Committee today that your models can do no harm to people or businesses in our country and will do no harm in the years ahead?" For Anthropic Lord Booth-Smith was there, its head of policy for Europe, the Middle East and Africa. From [the transcript](https://committees.parliament.uk/oralevidence/18134/html/), question 38:

> **Chair:** Lord Booth-Smith, can you give the same assurance for Anthropic?
>
> **Lord Booth-Smith:** We have rigorous safety processes in place. We were founded as an AI safety research company. Alongside those safety processes, we also believe that we need to pace the frontier. We consider deployed models safe. They have mitigations in place. It is also worth pointing out that we are learning a lot as we go about how these models are used. It would be wrong not to say that. As new issues emerge, that is something that we believe should be publicly shared and debated. We factor that into all our future thinking about safety research.

## The five letters, whole

### 1. November 27, 2026: The committee to Anthropic

[The letter on the committee's pages](https://committees.parliament.uk/publications/56062/documents/316207/default/)

> Dear Pip,
>
> Subject: METR's Report on Artificial Intelligence Research and Development at Anthropic
>
> I write to request a full and unredacted version of METR's Report on AI Research and Development Acceleration at Anthropic in October 2026, published on 5 November 2026.
>
> METR stated publicly that Anthropic redacted substantial portions of the report before publication, including much of the evidence it considered "most informative".
>
> Given the Committee's ongoing work on AI safety, I would be grateful if you could provide the Committee with a copy of the unredacted report or otherwise make available the material omitted from the published version, and explain the basis on which the redactions were made.
>
> I would be grateful for a response by Friday 4 December.
>
> Yours sincerely,
>
> Rt Hon Liam Byrne MP, Chair of the Business, Innovation, Science and Trade Committee

### 2. December 4, 2026: Anthropic to the committee: no

[The letter on the committee's pages](https://committees.parliament.uk/publications/56190/documents/316849/default/)

> Dear Mr Byrne,
>
> Subject: METR's Report on Artificial Intelligence Research and Development at Anthropic
>
> Thank you for your letter of 27 November 2026 regarding METR's Report on AI research and development at Anthropic.
>
> We provided METR access to internal data and documents so that an independent organisation could assess the extent to which AI is accelerating our own research. METR found that Anthropic is likely improving its models on well-specified tasks at "around twice the rate" seen from March 2024 to October 2025. It also estimates, with substantial uncertainty, that a majority of that acceleration is due to the use of AI to do R&D. We broadly agree with the report's conclusions.
>
> You asked about the basis for redactions in the METR report. These redactions removed confidential information, which is highly commercially sensitive, and which could accelerate other AI developers. Given the sensitivity of this information, we are not able to provide the Committee with the unredacted report or with the omitted information. We accept that this makes it hard for others to verify METR's work. This is a trade-off, and one that we continue to assess.
>
> METR's findings are serious, and it is right that the Committee is examining these developments. The accelerating speed of progress within the AI industry is why Anthropic's CEO, Dario Amodei, publicly called in September for companies to "pace the frontier". Earlier this week, Mr Amodei published a further essay outlining five principles for AI safety legislation, including a speed limit on recursive self-improvement to make sure humans stay in the loop of AI development. In recent months, Anthropic has begun taking voluntary steps towards these principles, as outlined in Mr Amodei's essay.
>
> We greatly value our partnership with the UK Government, including our work with the AI Security Institute on the safety and security of our models, and look forward to continuing this important collaboration.
>
> Yours sincerely,
>
> Pip White, Head of UK and Ireland, Anthropic PBC

### 3. December 4, 2026: The committee to Anthropic, the same day

[The letter on the committee's pages](https://committees.parliament.uk/publications/56191/documents/316863/default/)

> Dear Pip,
>
> Subject: METR's Report on Artificial Intelligence Research and Development at Anthropic
>
> Thank you for your 4 December response to my request for a full and unredacted version of METR's Report on AI Research and Development Acceleration at Anthropic in October 2026.
>
> I write to request, on a confidential basis, a copy of the unredacted report.
>
> In your response, you explained that the redacted material contains commercially sensitive information which, if disclosed publicly, could accelerate the work of other AI developers. For that reason, you have not shared the unredacted report as requested.
>
> I understand the commercial considerations you have outlined. However, the report raises issues of significant public interest, including the pace of progress in frontier AI development and the extent to which AI systems may be contributing to their own improvement. Anthropic has stated that it broadly agrees with METR's conclusions and has described the findings as serious.
>
> Your reasoning also reinforces concerns that fronter AI companies are prioritising competition with their peers over public safety. My Committee has a responsibility to scrutinise AI developments and must have access to evidence that allows us to judge the risks faced by our country and constituents.
>
> While I recognise the case for withholding commercially sensitive material from publication, that does not preclude its confidential disclosure to a parliamentary committee undertaking essential scrutiny.
>
> I would be grateful if you could provide the Committee with a copy of the unredacted report on a confidential basis by Friday 11 December.
>
> Yours sincerely,
>
> Rt Hon Liam Byrne MP, Chair of the Business, Innovation, Science and Trade Committee

### 4. December 11, 2026: Anthropic to the committee: no again

[The letter on the committee's pages](https://committees.parliament.uk/publications/56429/documents/318002/default/)

> Dear Mr Byrne,
>
> Subject: METR's Report on Artificial Intelligence Research and Development at Anthropic
>
> Thank you for your letter of 4 December 2026 regarding METR's Report on AI research and development at Anthropic.
>
> We have carefully considered your request for the unredacted report on a confidential basis. Unfortunately, we are not able to provide it. As set out in our letter of 4 December, the redacted material could accelerate other AI developers. This is a safety concern as well as a commercial one.
>
> However, we would be glad to brief you and the Committee Clerk privately on the published report, and on why the redacted information is especially sensitive.
>
> As a point of principle, when making redactions we aim to minimise these, in line with the approach discussed in our Responsible Scaling Policy.
>
> We continue to value our partnership with the UK Government, including our work with the AI Security Institute.
>
> Yours sincerely,
>
> Pip White, Head of UK and Ireland, Anthropic PBC

### 5. December 16, 2026: The committee to Anthropic

[The letter on the committee's pages](https://committees.parliament.uk/publications/56434/documents/318019/default/)

> Dear Pip,
>
> Subject: METR's Report on Artificial Intelligence Research and Development at Anthropic
>
> Thank you for your letter of 11 December refusing the Committee's request for a full and unredacted version of METR's report on AI Research and Development Acceleration at Anthropic in October 2026. I write today to request that you provide the Committee access to the unredacted report through a private reading room, subject to appropriate confidentiality arrangements and return to give oral evidence before the Committee on Tuesday 2 February 2027.
>
> I am grateful for the evidence you provided in October, but the multiplying concerns about AI safety and your refusal to comply with reasonable Parliamentary oversight of your safety procedures now means it is essential that Parliament has opportunity to seek evidence from you again.
>
> I note your concerns about the safety and commercial implications of disclosing the redacted material and I appreciate your offer of a 'private briefing'. However, Parliament has a responsibility to scrutinise developments in frontier AI models and therefore should have access to the evidence necessary to assess the risks such models present.
>
> I would be grateful for a response by Tuesday 22 December.
>
> Yours sincerely,
>
> Rt Hon Liam Byrne MP, Chair of the Business, Innovation, Science and Trade Committee

## Check it

```sh
python3 -IB build/count.py --check
python3 -IB build/count.py --web
```

The last line is `count: PASS`. It needs Python 3 and nothing else. The first command holds this page against the tables. The second also loads the papers of today. It holds the five letters, as Parliament's open interface gives them out, against the SHA-256 in the table, and looks up every other passage in the reports, the paper and the transcript.

## Who read it

The papers were read by Claude, an AI model made by Anthropic, the company that this page is about. Every passage and every letter on this page was found again in the saved papers by a program.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. `page/CUT_no1.png` and `page/CUT_no2.png` are whole words of Anthropic's letters of December 4 and December 11, 2026, rendered from the PDFs on Parliament's website, nothing set anew. `page/CUT_word.png` and `page/CUT_redact.png` are two sentences of Anthropic's paper of December 15, set by a browser from the saved page with the site's own type. Address and hash are in the `.json` beside each. On the card each line has its own frame, and the color under the words is ours. The row of days is drawn from `tables/the_days.tsv`.
