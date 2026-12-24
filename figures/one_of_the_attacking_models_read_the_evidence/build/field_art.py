"""Cards that are one picture. "fields": two shares, each as one hundred little pages. "trapdoor": a walk of dated steps, a person on the last one taken, and the open step in the accent, over a cut from a page if there is one.
"switches": rows of one form, each a number, a measure, the names on it and a cut from its text.
"halves": two halves of one text, each a section, what it does in large words and marked cuts from its page. Or two papers, each with a label of its own from the table and at its own scale.
"pairs": two papers with their days, and row by row the words of the first over the words of the second.
"pages": a count as little pages, one a thing counted, over a second smaller count in the same pages, a cut and what it leaves out.
"votes": two votes, each summed from its rows, very large with what it did and its day, over a cut.
"lines": two counts by year on one scale from zero, each with its name and last number at its end, one earlier year marked.
"clients": a person, the names from the table one a line, a cut from a filing and a last line in the accent.
"squares": a hundred squares for a hundred dollars, one share filled from the first square on, a small second one at the edge beside its words.
"bars": two sums from the table, each over its bar, both bars from one line.
"months": years as rows of twelve squares, one a month, filled, in the accent or open as the table says, under a large line.
"score": a sum and a part of it, over a second large line whose number stands in the words of the cut.
"columns": the twelve months of a budget year as columns, one of them in the accent, with the line of an even share.
"millions": one square for each million of the sum that the cut names, the known part of it in the accent at the edge beside its share, and what is said of the rest.
"few": a large number of grants over a very small one, both from their tables, the few as rows with month, firm and sum, over a cut.
"ledger": rows of one form, a thing and in large words whose it is, all the same but the last one, which stands under a heavier line, over a cut.
"seats": twelve members as figures in a row, two in the accent and one in ink as their own bios say, their names under them, over two cuts at one scale and one sentence.
"purse": two sums side by side, each over whom it is for, both from dated rows of the table, over a cut and what the articles leave out.
"blacked": two sums as two bars on one scale, the part whose partner is redacted in black like a redacted line, over a cut.
"days": one day of the year in ten years as ten equal squares, all filled, each with its year, over one line.
"papers": passages cut from papers, one block under the other, each under large words that stand in its cut or under a small label.
"heard": a word in the record's own print, as often as it stands there, over an empty frame for the word that nobody said.
"answers": two answers of one person with day and minute, over one bar in two parts.
"trail": one gift followed through two accounts, three bars on one scale, all other money used up first.
"list": every candidate as a row, the dollars of the ads as bars on one scale, for or against in word and color.
"flow": who gave to a nonprofit and where its own gifts went, all bands on one scale, the givers' bands ending at its edge.
"frames": pictures out of films, whole, in one or two columns, with each ad's own line on who paid.
"sixty": a cut from one day, a square for every day until the cut of another day, some of the days named.
"pot": everything one super PAC was given as one bar by giver, the share that is the story over it, and under it one day, the thin rest drawn large, or what it gave on.
"promise": a sentence somebody said, one promise of a paper as it was and as it is now, both cut from the page, what the speaker wrote on the change between them, over one sum as a bar with the same shares at an earlier price in it.
"climb": what was spent for somebody and against somebody, added up day by day, two lines on one scale, a few days marked.
"fortunes": a sentence somebody said, the funders named right after it, each under it with the company its fortune comes from in large letters and who of them bought into another company, over one bar for the gifts of a year.
"newyear": the cash of one day and what was given in the weeks after it, two bars on one scale at the two ends of a line of days, one other day marked on the line.
"answer": a question, the answer cut from the page with its first words large, and under it lines of a bill, each beside the number of its page.
"states": two or three states side by side, in each what one company gave to the two parties, all bars on one scale from one line, the empty ones with their $0, each state with who runs it.
"access": two papers one above the other, each with who wrote it and when, cut from its own page, a mark for each report that has the sentence, and the first place of a ranking out of the second paper at the scale of that paper.
"dozen": a list as numbered squares in one row, filled by where each thing stands now, a sentence of the list's writer cut from the page, and a few things of the list, each with its square, the words of the page and where it stands now.
"form": a number with what it counts, over a form that a body filled out about itself, each question and each answer cut from the paper, and under it what the head of the same body wrote about it.
"world": one sentence cut from a page, as wide as the card, two later sentences set in type, each whole and with who and when, and a passage of another page that names the same body.
"newhouse": one square for every new member of two parties, filled by the day of the first gift, over a line cut from a filed report.
"roll": every row of a table as a name under its state, with district and dollars, in columns, a small square in the color of the day of the first gift.
"twice": the same robot twice, with the loot and with a magnifying glass, a sentence, a piece of a page and what it leaves open.
"pipe": stations on one pipe with a number at each, over a cut from the page where it ends.
Every count, date and word of a step comes from the tables."""
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from io import BytesIO
import json
import math
import re
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _fonts
from claim import curl, need, rows
from claim_art import TINT, marked

SIZE, MARGIN = 3000, 130
SPAN = SIZE - 2 * MARGIN
PALE = "#d9d3c5"
SIDE = {"for": "#31736b", "against": "#141413"}
BAR = {"accent": STYLE["accent"], "ink": STYLE["ink"]}
WORD = {"accent": "emphasis", "ink": "ink"}
GIFT, GIFT_PALE, OTHER, OTHER_PALE = "#275a82", "#dfe7ee", "#cfc9ba", "#efece3"
PARTY = {"Democrats": "#275a82", "Republicans": "#b04130"}
FUNDING = "Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21."
STANDS = {"bill": "#141413", "law": "#31736b", "none": ""}                                      # in the chip bill, in a law, in neither
FILED, FILED_BOX, LAB_BOX = "#a3c2bc", "#dfe9e5", "#f6cebaff"[:7]
POT = {"nonprofit": "#3b4a5e", "sister": "#8d9bab", "lab": "#dd9474", "others": "#cfc9ba"}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
WIDTHS = {5: (455, 520, 520, 560, 685)}


def spec(settings, tables, pictures):
    c, p = settings["card"], settings["picture"]
    need(bool(pictures) == ("cut" in c or p["kind"] == "twice" or bool(p["kind"] == "newhouse" and p["print"]["cuts"]) or p["kind"] in ("switches", "halves", "pairs", "seats", "papers", "heard", "frames", "sixty", "promise", "answer", "access", "dozen", "form", "world")), "this card has no cut" if pictures else "the cut is missing")
    table = rows(tables[p["table"]])
    out = dict(kind=p["kind"], title=[curl(x) for x in c["title"]], under=curl(c.get("under", "")), foot=[curl(x) for x in c["foot"]])
    if p["kind"] == "fields":
        out["sides"] = []
        for s in p["sides"]:
            [r] = [r for r in table if all(r[k] == v for k, v in s["where"].items())]
            part, whole = int(r[p["part"]]), int(r[p["whole"]])
            need(0 < part < whole, "a share between nothing and everything")
            out["sides"].append(dict(name=curl(s["name"]), n=int((Decimal(100 * part) / whole).quantize(Decimal(1), ROUND_HALF_UP)), part=part, whole=whole, said=f"{part:,} of {whole:,} {p['things']}", tone=s["tone"]))
        need(len(out["sides"]) == 2, "two fields")
    elif p["kind"] == "trapdoor":
        out["steps"] = [dict(when=curl(r["said"]), number=r["number"], words=curl(f'"{r["words"]}"' if r["quoted"] == "yes" else r["words"]), who=curl(r["who"]), taken=r["taken"] == "yes") for r in table if r["on_the_card"] == "yes"]
        need([s["taken"] for s in out["steps"]] == [True] * (len(out["steps"]) - 1) + [False] and len(out["steps"]) in WIDTHS, "every step taken but the last one")
        days = [r["date"] for r in table if r["on_the_card"] == "yes"]
        need(days == sorted(days), "the steps stand by date")
    elif p["kind"] == "switches":
        people, out["rows"] = rows(tables[p["people"]]), []
        need([r["measure"] for r in p["rows"]] == [r["measure"] for r in table], "every measure of the table, in its order")
        for r, line in zip(p["rows"], table):
            names, cuts = [x["member"] for x in people if x["measure"] == r["measure"]], []
            need(len(names) == len(set(names)) == int(line[p["count"]]) > 0, "another number of names than the table says")
            for q in r["cuts"]:
                info = json.loads(pictures[q["cut"] + ".json"])
                need(q["says"] in re.sub(r"- \d+ ", "", info["words"]), "the cut does not say so")                # a word broken at the end of a numbered line
                cuts.append(dict(cut=q["cut"], page=info["page"], marks=info["marks"], pieces=info.get("rows", []), says=curl(q["says"])))
            name, kind = r["measure"].split(", ", 1)
            pages = [str(q["page"]) for q in cuts]
            out["rows"].append(dict(number=len(names), name=curl(name), kind=curl(f"{kind}, page{'s' * (len(pages) > 1)} {' and '.join(pages)}"), names=names, over=curl(line[p["over"]]), cuts=cuts))
    elif p["kind"] == "pairs":
        quoted = rows(tables[p["quoted"]])
        need([r["what"] for r in p["rows"]] == [r["what"] for r in table] == [r["what"] for r in quoted], "every row of the table, in its order")
        out.update(high=p["high"], days=[dict(day=curl(x["day"]), who=curl(x["who"])) for x in p["days"]], between=curl(p["between"]), rows=[])
        for r, line, q in zip(p["rows"], table, quoted):
            two = []
            for n, column in ((r["first"], p["first"]), (r["second"], p["second"])):
                if not n:
                    need(not q[column] and line["if_none"], "words in the table and no cut of them")
                    two.append(dict(cut="", says=curl(line["if_none"])))
                    continue
                info = json.loads(pictures[n + ".json"])
                need(info["marked_words"] in q[column], "the cut is not from the words of the table")
                two.append(dict(cut=n, marks=info["marks"], pieces=info.get("rows", []), says=curl(info["marked_words"])))
            out["rows"].append(dict(word=curl(line["large_word"]), two=two))
    elif p["kind"] == "pages":
        out.update(high=p["high"], row=p["row"], after=[curl(x) for x in p["after"]], groups=[])
        for g in p["groups"]:
            [r] = [r for r in table if all(r[k] == v for k, v in g["where"].items())]
            part, whole = int(r[p["part"]]), int(r[p["whole"]])
            need(0 < part < whole, "a share between nothing and everything")
            out["groups"].append(dict(part=part, whole=whole, name=curl(g.get("name", "")), said=[curl(x) for x in g.get("said", [])]))
        need(len(out["groups"]) == 2 and bool(out["groups"][0]["said"]) and bool(out["groups"][1]["name"]), "two counts, the second with its name")
        need(out["groups"][1]["whole"] <= p["row"], "the second count stands in one row")
        need("cut" in c, "this card shows what the page says")
    elif p["kind"] == "lines":
        years = [int(r[p["by"]]) for r in table]
        need(years == list(range(years[0], years[0] + len(years))) and p["mark"] in years[1:-1], "every year once, in order, and the marked one between the first and the last")
        out.update(high=p["high"], years=years, mark=p["mark"], grid=p["grid"], lines=[dict(name=curl(q["name"]), tone=q["tone"], values=[int(r[q["column"]]) for r in table]) for q in p["lines"]])
        need(len(out["lines"]) == 2 and all(v >= 0 for q in out["lines"] for v in q["values"]), "two counts")
    elif p["kind"] == "clients":
        names = [curl(r[p["names"]]) for r in table]
        need(2 <= len(names) == len(set(names)) <= 5 and all(names), "two to five names, each once")
        need("cut" in c and len(p["also"]) == 2 and 1 <= len(p["turn"]) <= 2, "this card has a cut, two lines on the person and the line over the cut")
        out.update(high=p["high"], names=names, also=[curl(x) for x in p["also"]], turn=[curl(x) for x in p["turn"]])
    elif p["kind"] == "squares":
        [whole] = [int(r[p["sum"]]) for r in table if all(r[k] == v for k, v in p["whole"].items())]
        out.update(high=p["high"], row=p["row"], shares=[])
        for s in p["shares"]:
            [r] = [r for r in table if all(r[k] == v for k, v in s["where"].items())]
            exact = Decimal(100 * int(r[p["sum"]])) / whole
            need(exact.quantize(Decimal(".01"), ROUND_HALF_UP) == Decimal(r[p["printed"]]), "the table prints another share than its sums give")
            drawn = (exact / Decimal(s["step"])).quantize(Decimal(1), ROUND_HALF_UP) * Decimal(s["step"])                # to whole squares, or to half of one
            need(drawn > 0 and abs(drawn - exact) <= Decimal(s["step"]) / 2, "a share that no square shows")
            out["shares"].append(dict(drawn=str(drawn), exact=str(exact.quantize(Decimal(".01"), ROUND_HALF_UP)), said=[curl(x) for x in s["said"]], name=curl(s["name"])))
        a, b = (Decimal(s["drawn"]) for s in out["shares"])
        need(a == int(a) and a < 100 and b == Decimal(".5"), "whole squares first, then half a square")
        need(p["shares"][0]["said"] == [f"${int(a)}"], "the first share says another number than it draws")
    elif p["kind"] == "bars":
        out.update(high=p["high"], bars=[])
        for q in p["bars"]:
            [r] = [r for r in table if all(r[k] == v for k, v in q["where"].items())]
            usd = int(r[p["sum"]])
            unit, step, word = (10**9, ".1", "billion") if usd >= 10**9 else (10**6, "1", "million")
            out["bars"].append(dict(usd=usd, name=curl(q["name"]), number=f"${(Decimal(usd) / unit).quantize(Decimal(step), ROUND_HALF_UP)} {word}", tone=q["tone"]))
        need(len(out["bars"]) == 2 and out["bars"][0]["usd"] > out["bars"][1]["usd"] > 0, "two bars, the longer one first")
    elif p["kind"] == "months":
        months, tones = [r["month"] for r in table], {p["filled"]: "ink", p["accent"]: "accent", p["open"]: "pale"}
        first = int(months[0][:4])
        need(len(months) % 12 == 0 and months == [f"{first + i // 12}-{i % 12 + 1:02d}" for i in range(len(months))], "every month of every year once, in order")
        out.update(high=p["high"], first=first, big=curl(p["big"]), tones=[tones[r[p["state"]]] for r in table], total=f"{sum(int(r[p['sum']]) for r in table):,}", beside=[curl(x) for x in p["beside"]])
        runs = "".join({"ink": "i", "accent": "a", "pale": "p"}[x] for x in out["tones"])
        need(re.fullmatch("i+a+p*", runs) is not None, "filled months, then the accent, then open ones")
        need(out["big"].endswith(str(first + runs.index("a") // 12)) and runs.index("a") // 12 == runs.rindex("a") // 12, "the large line names another year than the table")
        need(out["beside"][0].startswith(out["total"] + " "), "another sum than the table gives")
    elif p["kind"] == "score":
        def held(q):
            [r] = [r for r in table if all(r[k] == v for k, v in q["where"].items())]
            return int(r[p["sum"]])
        usd, part = held(p["whole"]), held(p["part"])
        need(usd >= 10**9 > part >= 10**6, "a sum in billions and a part of it in millions")
        years = rows(tables[p["years"]])
        need(sum(int(r[p["sum"]]) for r in years) == usd and p["whole"]["said"][-1].endswith(f"fiscal {years[0]['fiscal_year']} to {years[-1]['fiscal_year']}"), "the years on the card are not the years of the sum")
        words = json.loads(pictures["CUT.json"])["words"]
        n = re.search(r"(\d+)(?:st|nd|rd|th) consecutive year", words)
        need(n is not None and p["row"]["big"].split()[0] == n[1], "the second line has another number than the page")
        out.update(high=p["high"], number=f"${(Decimal(usd) / 10**9).quantize(Decimal(1), ROUND_HALF_UP)} billion", said=[curl(x) for x in p["whole"]["said"]], part=f"${(Decimal(part) / 10**6).quantize(Decimal(1), ROUND_HALF_UP)} million {curl(p['part']['said'])}", row=curl(p["row"]["big"]), row_said=curl(p["row"]["said"]))
    elif p["kind"] == "columns":
        months = [r for r in table if r[p["by"]] in MONTHS]
        need([r[p["by"]] for r in months] == MONTHS[9:] + MONTHS[:9], "every month once, in the order of the budget year")
        shares = [Decimal(r[p["share"]]) for r in months]
        k = [r[p["by"]] for r in months].index(p["accent"])
        need(shares[k] == max(shares) and shares.count(shares[k]) == 1 and 100 / shares[k] <= p["one_of"], "the month in the accent is not the highest, or lower than the title says")
        last = rows(tables[p["years"]])[-p["last"]:]
        most = sum(r[p["most"]] == p["accent"] for r in last)
        need(c.get("under", "").startswith(f"In {most} of ") and f" last {len(last)} years" in c["under"], "the line under the title says another number of years than the table")
        out.update(high=p["high"], names=[r[p["by"]][:3] for r in months], shares=[str(s) for s in shares], accent=k, number=f"{shares[k].quantize(Decimal(1), ROUND_HALF_UP)}%", even=curl(p["even"]))
    elif p["kind"] == "millions":
        [r] = [r for r in table if all(r[k] == v for k, v in p["where"].items())]
        part = int(r["dollars"])
        n = re.search(r"\$(\d+) million", json.loads(pictures["CUT.json"])["marked_words"])
        need(n is not None and f"${n[1]} million" in " ".join(c["title"]), "the title names another sum than the page")
        whole = int(n[1]) * 10**6
        share = lambda q: (Decimal(100 * int(q["dollars"])) / whole).quantize(Decimal(".1"), ROUND_HALF_UP)
        need(0 < part < 10**6 and all(Decimal(q[f"percent_of_{n[1]}_million"]) == share(q) for q in table), "the table prints another share than its sums give, or the part is no part of one square")
        need(f"{max(share(q) for q in table)}%" in " ".join(c["foot"]) and p["known"].startswith(f"${part:,}, "), "the card names another share or sum than the table")
        fits = [q for q in rows(tables[p["parts"]]) if q["fits_the_six_months"] == "yes"]
        need(sum(int(q["amount_in_dollars"]) for q in fits) == part and len(fits) == 1, "the part is not the one grant that fits")
        names = rows(tables[p["names"]])
        need(f" {len(names)} supporters" in p["rest"] and all(q["amount_on_that_page"] == "none" for q in names), "another number of supporters, or one with an amount")
        out.update(high=p["high"], squares=int(n[1]), part=part, share=f"{share(r)}%", known=curl(p["known"]), rest=curl(p["rest"]), one=curl(p["one"]))
    elif p["kind"] == "ledger":
        whose = [r[p["right"]] for r in table]
        need(4 <= len(table) <= 6 and len(set(whose[:-1])) == 1 and whose[-1] != whose[0], "the rows above the last one do not all say the same, or the last one does")
        need(all(r[p["words"]] for r in table), "a row without the words it rests on")
        out.update(high=p["high"], rows=[[curl(r[p["left"]]), curl(r[p["right"]])] for r in table])
    elif p["kind"] == "papers":
        flat, out["blocks"] = lambda x: re.sub(r"(?<=[a-z])- (?=[a-z])", "", " ".join(curl(x).replace("\u200b", "").split())), []       # a word broken at the end of a line is one word
        said = [flat(r[p["words"]]) for r in table]
        own = {n: [flat(r[p["words"]]) for r in rows(tables[t]) if r["id"] == i] for n, (t, i) in p.get("row_of", {}).items()}       # a cut may name the one row that it is from
        for b in p["blocks"]:
            cuts = []
            for n in b["cuts"]:
                info = json.loads(pictures[n + ".json"])
                shown = flat(" ".join(info.get("row_words") or [info["words"]]))
                need(any(shown in x or x in shown for x in said) if n not in own else len(own[n]) == 1 and shown in own[n][0], "the cut is not from the words of the table")
                cuts.append(dict(cut=n, marks=info["marks"], ground=info.get("ground"), pieces=info.get("rows", []), **({"air": info["air"]} if info.get("air") else {}), beside=info.get("beside", []), says=shown, source=curl(b.get("from", {}).get(n, "")), who=curl(b.get("who", {}).get(n, ""))))
            big = curl(b.get("big", ""))
            need((bool(big) != bool(b.get("label"))) != bool(b.get("bare")) and not (b.get("bare") and (big or b.get("label"))) and (not big or any(big.strip("“”") in q["says"] for q in cuts)), "large words that no cut below them has")
            then = [curl(x) for x in b.get("then", [])]                                # words between this paper and the next one: a quotation among them stands in the table
            need(all(any(x.strip("“”") in w for w in said) for x in then if x[0] == "“"), "a quotation that the table does not have")
            need(all(0 < i < len(q["pieces"]) for q in cuts for i in q["beside"]) and set(b.get("beside", [])) <= set(b["cuts"][1:]), "nothing stands before it in its row")
            gifts = []
            if b.get("gifts"):                                                         # what each giver had given instead of cuts, with the day, both from the table
                q = b["gifts"]
                gifts = [[f"${Decimal(r[q['usd']]):,}", curl(r[q["when"]].removesuffix(", " + r[q["day"]][-10:-6]))] for r in rows(tables[q["table"]]) if r[q["by"]] == q["is"]]
                need(not cuts and 2 <= len(gifts) <= 5 and re.search(rf"\ball {('two', 'three', 'four', 'five')[len(gifts) - 2]}\b", b["label"]), "the label counts other givers than the table")
                those = [r for r in rows(tables[q["table"]]) if r[q["by"]] == q["is"]]
                if q.get("since"):                                                     # the day of the mail in its own row, and the weeks of the label up to the last gift
                    [mail] = [r for r in rows(tables[q["since"][0]]) if r["id"] == q["since"][1]]
                    month, day_, year = re.search(r"([A-Z][a-z]+) (\d{1,2}), (\d{4})", mail[q["since"][2]]).groups()
                    first = date(int(year), [f"{date(2000, i, 1):%B}" for i in range(1, 13)].index(month) + 1, int(day_))
                    days = max(date.fromisoformat(r[q["day"]][-10:]) for r in those) - first
                    count = re.search(r"Within (two|three|four|five) weeks", b["label"])
                    need(count is not None and 0 < days.days <= 7 * (("two", "three", "four", "five").index(count[1]) + 2) < days.days + 7, "the label has other weeks than the days of the table")
                if q.get("called"):                                                    # who gave, in the words of the card: what each one was stands in the table of people
                    people = {r["name"]: r["what"] for r in rows(tables[q["people"]])}
                    need([r[q["who"]] for r in those] == list(q["called"]) and all(says.split()[-1] in people[n].split() if n in people else says == n.split()[-1] + " himself" for n, says in q["called"].items()), "a giver whom the table calls something else")
                    gifts = [[usd, curl(says)] for (usd, _), says in zip(gifts, q["called"].values())]
            total = ""
            if b.get("gifts", {}).get("dated"):                                        # one day for all of them
                q = b["gifts"]
                [day_] = {r[q["when"]] for r in those}
                total = curl(q["dated"].format(day=day_))
            under = ""
            if b.get("part"):                                                          # a share of one table's sum, under the label, in words that the numbers bear out
                q = b["part"]
                usd = {r[q["by"]]: Decimal(r[q["usd"]]) for r in rows(tables[q["table"]])}
                need(q["words"].startswith("Two of every three ") and abs(usd[q["of"]] / usd[q["all"]] - Decimal(2) / 3) < Decimal(".02"), "the share is not two of three")
                under = curl(q["words"])
            if b.get("gifts", {}).get("total"):                                        # what the same givers, and one other person, had given in the end: added up from all rows of the table
                q, every = b["gifts"], rows(tables[b["gifts"]["table"]])
                one = [r for r in every if r[q["who"]] == q["other"]]
                rest, last = [r for r in every if r not in one], max(date.fromisoformat(r[q["day"]][-10:]) for r in every)
                names = {r[q["who"]] for r in every if r[q["by"]] == q["is"]}
                need(one and {r[q["who"]] for r in rest} == names and len(names) == len(gifts), "a giver of the end who was not among the first")
                total = curl(q["total"].format(day=f"{last:%B %Y}", all=f"${sum(Decimal(r[q['usd']]) for r in rest):,}", one=f"${sum(Decimal(r[q['usd']]) for r in one):,}"))
            if b.get("apart"):                                                         # two dates in cuts of one form, and the words of the label for the days between them
                a_, z_ = ([int(x) for x in re.findall(r"\d\d", next(q["says"] for q in cuts if q["cut"] == n))] for n in b["apart"]["cuts"])
                need(a_[0] == z_[0] and z_[1] - a_[1] == b["apart"]["days"] == ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"].index(b["apart"]["word"]) + 1 and f"{b['apart']['word']} days after" in b["label"], "the label counts other days than the two dates")
            out["blocks"].append(dict(gifts=gifts, total=total, under=under, big=big, label=curl(b.get("label", "")), size=b.get("size", 84), beside=b.get("beside", []), scale=b["scale"], own=b.get("scales", {}), bare=bool(b.get("bare")), cuts=cuts, then=then))
        if p.get("tally"):                                                             # how often each paper has the words, counted from the table of places
            q = p["tally"]
            places = rows(tables[q["table"]])
            need(all(any(r[q["by"]] == n for r in places) for n in q["of"]), "a paper that the table does not have")
            out["tally"] = dict(numbers=[sum(r[q["by"]] == n and r[q["is"]] == q["words"] for r in places) for n in q["of"]], of=q["of"], said=[curl(x) for x in q["said"]])
            need(out["tally"]["numbers"][0] > out["tally"]["numbers"][1], "the second number is not the smaller one")
        if p.get("years"):                                                             # one bar a year, the last one the highest
            q = p["years"]
            every = [(int(r[q["by"]]), int(r[q["usd"]])) for r in rows(tables[q["table"]])]
            need([y for y, _ in every] == list(range(every[0][0], every[0][0] + len(every))) and all(u > 0 for _, u in every), "every year once, in order, each with a sum")
            before = max(every[:-1], key=lambda x: x[1])
            need(every[-1][1] == max(u for _, u in every) >= 10**9 > before[1], "the last year is not the highest one")
            need(f"${(Decimal(every[-1][1]) / 10**9).quantize(Decimal('.1'), ROUND_HALF_UP)} billion" == q["number"], "the large sum is not the last bar's")
            out["years"] = dict(bars=every, number=curl(q["number"]), said=curl(q["said"]), same=curl(q["same"]), tall=q["tall"], before=[before[0], f"${(Decimal(before[1]) / 10**6).quantize(Decimal(1), ROUND_HALF_UP)} million"])
        if p.get("both_bars"):                                                         # three sums of one table, each by its day: a part, the whole that it is in, and the same sum once more
            q = p["both_bars"]
            usd = {r[q["by"]]: int(r[q["value"]]) for r in rows(tables[q["table"]])}
            part, whole, again = (usd[q[k]] for k in ("part", "whole", "again"))
            need(0 < part < whole == again, "the two bars are not of one length, or the part is not in the whole")
            words = lambda x: f"${x // 10**6} million"
            need(all(x % 10**6 == 0 for x in (part, whole)) and f"Raised: {words(whole)}." == c["title"][0] and c["title"][1].endswith(f": {words(again)}.") and q["names"] == [f"everybody else, {words(whole - part)}", q["names"][1]] and q["names"][1].endswith(", " + words(part)), "the words over a bar or in it are not its sum")
            [r] = [r for r in rows(tables[p["table"]]) if r["id"] == q["spoken"]]          # the sentence in the second bar, whole, and its minute over it
            need(" ".join(q["inside"]).strip('"') == r[p["words"]] and all(z in r[p["words"]] for z in re.findall(r'"([^"]+)"', c["title"][1])) and re.search(r"\d+:\d\d", q["heads"][1])[0] == r[q["minute"]], "another sentence than the table's, or another minute")
            out["both_bars"] = dict(part=part, whole=whole, heads=[curl(x) for x in q["heads"]], names=[curl(x) for x in q["names"]], inside=[curl(x) for x in q["inside"]], said=[curl(x) for x in q["said"]], thick=q["thick"])
        if p.get("two"):                                                               # the rows of a table and its different days, side by side
            q = p["two"]
            every = [r[q["day"]] for r in rows(tables[q["table"]])]
            need(all(re.fullmatch(r"\d{4}-\d\d-\d\d", x) for x in every) and len(set(every)) < len(every), "a row without its day")
            out["two_size"], out["two"] = q.get("size", 330), [dict(before=curl(a), number=f"{n:,}", after=curl(b)) for (a, b), n in zip(q["said"], (len(every), len(set(every))))]
        if p.get("twins"):                                                             # two numbers of one entry with the same digits, the second one without the point of the first
            q = p["twins"]
            info = {n: json.loads(pictures[n + ".json"]) for n in (q["lead"], *q["cuts"])}
            [r] = [r for r in rows(tables[q["table"]]) if all(r[k] == v for k, v in q["where"].items())]
            first, second = ("".join(c for c, *_ in info[n]["letters"]) for n in q["cuts"])
            digits = [re.sub(r"\D", "", x) for x in (first, second)]
            need(digits[0] == digits[1] and first.count(".") == 1 and "." not in second, "the two numbers are not the same digits, or the point is in both")
            need(second == f"${Decimal(r[q['usd']]).quantize(Decimal(1)):,}" and (info[q["lead"]]["words"] + " " + info[q["cuts"][0]]["words"]) in r[q["words"]], "the entry has other words or another sum")
            need(f"${(Decimal(digits[1]) - Decimal(digits[0]) / 100) / 10**9:.2f} billion" in " ".join(c["title"]), "the title has another difference")
            out["twins"] = dict(label=curl(q["label"]), lead=dict(cut=q["lead"], says=curl(info[q["lead"]]["words"]), scale=q["small"]), scale=q["scale"], digits=len(digits[0]),
                                two=[dict(cut=n, says=info[n]["words"], letters=info[n]["letters"], marks=info[n]["marks"], said=[curl(x) for x in s]) for n, s in zip(q["cuts"], q["said"])])
        if p.get("unnamed"):                                                           # two sums of one table that make a third one, and the number of people who have no names
            q = p["unnamed"]
            usd = {r[q["by"]]: Decimal(r[q["value"]]) for r in rows(tables[q["table"]]) if re.fullmatch(r"[\d.]+", r[q["value"]])}
            one, many = usd[q["one"]], usd[q["many"]]
            need(one + many == usd[q["all"]], "the two sums are not the whole")
            count = re.search(r"([\d,]+) people", q["many"])
            need(count is not None and q["names"][1].startswith(count[0]) and int(count[1].replace(",", "")) == q["across"] * q["down"], "another number of people")
            out["unnamed"] = dict(usd=[int(one), int(many)], sums=[f"${(x / 10**6).normalize():f} million" for x in (one, many)], names=[curl(x) for x in q["names"]], said=[[curl(x) for x in y] for y in q["said"]], across=q["across"], down=q["down"], size=q.get("size", 66), head=curl(q["head"]))
            need(all(any(x in w for w in said) for x in re.findall(r"“([^”]+)”", " ".join(" ".join(y) for y in out["unnamed"]["said"]))), "a quotation that the table does not have")
        if p.get("squares"):                                                           # one square for each row of a table, filled where the row says yes
            q = p["squares"]
            every = rows(tables[q["table"]])
            out["squares"] = dict(all=len(every), filled=sum(r[q["by"]] == q["is"] for r in every), said=curl(q["said"]))
            need(0 < out["squares"]["filled"] < len(every) <= 24 and q["said"].startswith(f"{out['squares']['filled']} of the {len(every)} "), "the line counts other rows than the table")
        if p.get("share"):                                                             # a thin bar under the title: the whole text by its words, one part of it strong
            q = p["share"]
            parts = [(int(r[q["words"]]), r[q["by"]] == q["is"]) for r in rows(tables[q["table"]])]
            whole, strong = sum(n for n, _ in parts), sum(n for n, s in parts if s)
            need(sum(s for _, s in parts) == 1 and Decimal("0.24") <= Decimal(strong) / whole <= Decimal("0.26") and "a quarter" in " ".join(c["title"]).lower(), "the strong part is not the quarter of the title")
            out["share"] = dict(whole=whole, part=strong, said=[curl(x) for x in q["said"]])
        if p.get("route"):                                                             # the stops of an order: a sum stands only where a table has it
            q, stops = p["route"], []
            for s in q["stops"]:
                usd = sum(Decimal(r[s["usd"]]) for r in rows(tables[s["table"]]) if all(r[k] == v for k, v in s.get("where", {}).items())) if "table" in s else None
                need(usd is None or usd > 0, "a stop whose sum the table does not have")
                stops.append(dict(place=curl(s["place"]), who=curl(s["who"]), sum="" if usd is None else f"${(usd / 10**6).quantize(Decimal('.1'), ROUND_HALF_UP)} million" if s.get("short") else f"${usd.quantize(Decimal(1), ROUND_HALF_UP):,}"))
            need(len(stops) == 3 and any(q["end"].upper() in x.upper() for x in (r[p["words"]] for r in table)) , "the end of the way stands in no row")
            out["route"] = dict(stops=stops, end=curl(q["said"]))
            need(q["end"].lower().split()[:3] == q["said"].lower().split()[:3], "the large words say another number")
        if p.get("found"):                                                             # a row for each thing asked for, with the place where the other text has it
            q = p["found"]
            every = rows(tables[q["table"]])
            need(len(every) == len(q["rows"]) and all(r[q["how"]].lower() in ("half", "something") for r in every), "another number of things, or a row that does not say how much of it is there")
            out["found"] = dict(said=curl(q["said"]), rows=[dict(what=curl(a), where=curl(b), how=r[q["how"]].lower()) for (a, b), r in zip(q["rows"], every)])
            need(all((r["how"] == "half") == bool(re.match("half|only", r["where"].lower())) and re.findall(r"\d+", r["where"]) == re.findall(r"\d+", x[q["pages"]]) for r, x in zip(out["found"]["rows"], every)), "a row with other pages than the table, or a half that does not say so")
        if p.get("counts"):                                                            # counted rows under the cuts, each number from its own row of a table
            q = p["counts"]
            own_ = {r[q["by"]]: r[q["times"]] for r in rows(tables[q["table"]])}
            need(len(q["rows"]) <= 4 and all(own_.get(k, "").isdigit() for k, _ in q["rows"]), "a count that the table does not have")
            out["counts"] = [[curl(said), int(own_[k])] for k, said in q["rows"]]
        if p.get("sum"):                                                               # one number over the papers, counted from its own table
            q = p["sum"]
            usd = sum(int(r[q["usd"]]) for r in rows(tables[q["table"]]) if r[q["by"]] in q["in"])
            need(q["words"] == f"More than ${usd // 10**9} billion" and usd > 10**9, f"the rows add up to {usd:,}")
            out.update(number=q["words"], usd=usd)
        out.update(high=p["high"], foot_size=c.get("foot_size", 72))
    elif p["kind"] == "days":
        years = [int(r[p["day"]][:4]) for r in table]
        need(len(years) == 10 and years == list(range(years[0], years[0] + 10)) and len({r[p["day"]][4:] for r in table}) == 1, "one day in ten years, one after the other")
        need(all(r[k] == "yes" for r in table for k in p["yes"]), "a day that does not hold")
        out.update(high=p["high"], years=years, line=curl(p["line"]))
        need("all ten" in out["line"], "the line says another number")
    elif p["kind"] == "blacked":
        out.update(high=p["high"], bars=[])
        for q in p["bars"]:
            [r] = [r for r in table if r[p["by"]] == q["year"]]
            whole, part = int(r[p["sum"]]), int(r[p["part"]])
            need(0 < part < whole, "a part between nothing and everything")
            share = (Decimal(100 * part) / whole).quantize(Decimal(1), ROUND_HALF_UP)
            out["bars"].append(dict(usd=whole, black=part, number=f"${(Decimal(whole) / 10**6).quantize(Decimal(1), ROUND_HALF_UP)} million", year=f"fiscal {q['year']}", said=curl(q["said"].replace("{share}", f"{share}%"))))
            need("{share}" in q["said"], "the bar does not say how much of it is black")
        a, b = out["bars"]
        need(int(p["bars"][1]["year"]) == int(p["bars"][0]["year"]) + 1 and b["usd"] > a["usd"], "two years, one after the other, the larger sum second")
    elif p["kind"] == "purse":
        said, out["sums"] = json.loads(pictures["CUT.json"])["words"], []
        for q in p["sums"]:
            [r] = [r for r in table if r[p["by"]] == q["date"]]
            number = f"${int(r[p['sum']]):,}"
            need(number in r[p["what"]] and ("when" not in q or q["when"] == r[p["when"]] and q["when"] in q["said"]), "another sum or date than the table")
            out["sums"].append(dict(name=curl(q["name"]), number=number, said=curl(q["said"])))
        need(len(out["sums"]) == 2 and out["sums"][1]["number"] in said and p["sums"][1]["when"] in said, "the cut has another sum or month")
        articles = rows(tables[p["articles"]])
        need(len({r["article"] for r in articles}) == 2 and all(r[k] == "no" for r in articles for k in p["silent"]) and " two articles " in p["note"][0], "an article that says it, or another number of them")
        out.update(high=p["high"], note=[curl(x) for x in p["note"]])
    elif p["kind"] == "seats":
        groups = [[r for r in table if r[g["column"]] == "yes"] for g in p["groups"]]
        words = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
        need([len(g) for g in groups] == [2, 1] and not set(map(id, groups[0])) & set(map(id, groups[1])) and len(table) == len({r[p["names"]] for r in table}) == 12, "two and one of twelve, each member once")
        need(" ".join(c["title"]).lower().startswith(f"{words[len(groups[0]) - 1]} of the {words[len(table) - 1]} "), "the title counts otherwise than the table")
        need(any(f"other {words[len(table) - 4]} " in x for x in c["foot"]) and all(bool(r[p["words"]]) == any(r in g for g in groups) for r in table), "the foot counts the others otherwise, or words without a seat")
        voted = sum(r[p["voted"]] == "yes" for r in table)
        need(f"All {words[voted - 1]} members at the time voted for it." in p["note"], "another number of votes than the table")
        three = [dict(name=curl(r[p["names"]]), said=curl(g["said"]), tone=g["tone"]) for g, mine in zip(p["groups"], groups) for r in mine]
        out.update(high=p["high"], seats=[three[i // 4] if i % 4 == 0 else None for i in range(len(table))], note=curl(p["note"]), cuts=[])
        for q in p["cuts"]:
            info = json.loads(pictures[q["cut"] + ".json"])
            need(any(info["marked_words"] in r[p["words"]] for g in groups for r in g) and info["marked_words"] in info["words"], "the cut is not from the words of the table")
            out["cuts"].append(dict(cut=q["cut"], caption=curl(q["caption"]), marks=info["marks"], says=curl(info["marked_words"])))
    elif p["kind"] == "few":
        def one(q):
            [r] = [r for r in rows(tables[q["table"]]) if all(r[k] == v for k, v in q["where"].items())]
            return int(r[q["column"]])
        n = one(p["count"])
        need(n == len(table) and {3: "three", 4: "four", 5: "five", 6: "six"}.get(n, "?") in p["then"].lower().split(), "the table has another number of grants than the count or the card")
        need([r["month"] for r in table] == sorted(r["month"] for r in table) and p["total"] > 1000 * n, "the grants stand by their months")
        month = lambda m: f"{['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.'][int(m[5:]) - 1]} {m[:4]}"
        out["foot"] = [curl(x.replace("{n}", f"{one(p['foot'])}")) for x in c["foot"]]
        out.update(high=p["high"], total=f"{p['total']:,}", of=curl(p["of"]), few=str(n), do=curl(p["do"]), then=curl(p["then"]), rows=[dict(when=month(r["month"]), who=curl(f"{r['grantee'].removesuffix(' Inc.')}, {r['city']}"), usd=f"${int(r['usd_committed_on_the_list']):,}") for r in table])
    elif p["kind"] == "votes":
        out.update(high=p["high"], votes=[], small=None)
        for v in p["votes"]:
            mine = [r for r in table if r["chamber"] == v["chamber"]]
            need(len({(r["date"], r["vote"]) for r in mine}) == 1 and len({r["party"] for r in mine}) == len(mine), "one vote of each chamber, every party once")
            day = date.fromisoformat(mine[0]["date"])
            out["votes"].append(dict(number=f"{sum(int(r['yes']) for r in mine)} to {sum(int(r['no']) for r in mine)}", said=curl(v["said"]), day=f"{day:%B} {day.day}, {day.year}", date=mine[0]["date"]))
        need(len(out["votes"]) == 2 and out["votes"][0]["date"] < out["votes"][1]["date"], "two votes by their days")
        need("cut" in c, "this card has a cut")
        if "small" in p:
            info = json.loads(pictures[p["small"]["cut"] + ".json"])
            out["small"] = dict(cut=p["small"]["cut"], label=[curl(x) for x in p["small"]["label"]], marks=info["marks"], says=curl(info["marked_words"]))
    elif p["kind"] == "halves":
        out.update(high=p["high"], beside=p["beside"], halves=[], accent=curl(c.get("accent", "")), apart="label" in p)
        need([h["half"] for h in p["halves"]] == [r["half"] for r in table] and len(table) == 2, "both halves of the table, in their order")
        for h, line in zip(p["halves"], table):
            cuts = []
            for n in h["cuts"]:
                info = json.loads(pictures[n + ".json"])
                said = re.sub(r"(?<=[a-z])- (?=[a-z])", "", " ".join(info.get("row_words") or [info["words"]]))                       # the lines as they read, a broken word joined
                both = [k if k in said else said for k in line["words"].split(" [...] ") if k in said or said in k]          # the passage of the table that the cut shows, or the part of it
                need(len(both) == 1, "the cut is not from the words of the table")
                cuts.append(dict(cut=n, page=info.get("page"), marks=info["marks"], pieces=info.get("rows", []), says=curl(both[0])))
            pages = list(dict.fromkeys(str(q["page"]) for q in cuts))
            out["halves"].append(dict(size=h.get("size", 119), tone=h.get("tone", "ink"), section=curl(line[p["label"]]) if "label" in p else f"Section {line['section'].split('(')[0]}, page{'s' * (len(pages) > 1)} {' and '.join(pages)}", does=curl(line[p["over"]]), more=curl(line[p["more"]]), cuts=cuts))
    elif p["kind"] == "pipe":
        held, under = {r["number"]: r["value"] for r in table}, {r["number"]: r[p["words"]] for r in table}
        out["stations"] = []
        for s in p["stations"]:
            n = Decimal(held[s["number"]])
            text = f"${(n / 10**6).quantize(Decimal('.1'), ROUND_HALF_UP)} million" if s.get("show") == "$ million" else str(n) if s.get("show") == "year" else f"{n:,}"
            out["stations"].append(dict(number=text, name=curl(s["name"]), more=curl(under[s["number"]])))
            need(under[s["number"]], "a station without its words")
        need(4 <= len(out["stations"]) <= 5, "four or five stations")
        need("cut" in c, "the pipe ends in a cut")
    elif p["kind"] == "heard":
        info = json.loads(pictures[p["cut"] + ".json"])
        said, never = p["said"], p["never"]
        need(len(info["rows"]) == len(info["places"]) == len(table) and all(r["page"] == q["page"] and q["word"] in r["line_as_printed"] and said["word"].lower() in q["word"].lower() for r, q in zip(table, info["places"])), "the pieces are not the rows of the table")
        spoken = {r["word"]: [int(r["spoken"]), int(r["handed_in"])] for r in rows(tables[p["counts"]])}
        need(spoken[said["word"]][0] == len(table) and spoken[never["word"]] == [0, 0], "the count of the words says something else")
        need(f"{len(table)} times" in said["head"] and f'"{said["word"]}"' in said["head"] and f'"{never["word"]}"' in never["head"] and not re.search(r"\d", never["head"]), "a head with another number")
        shares = {r["what"]: int(r["shares"]) for r in rows(tables[p["shares"]])}
        own = shares["in the agreement"] - shares["in escrow, not yet released"]             # what stands in escrow is not America's
        sums = [own * Decimal(r["close_in_dollars"]) for r in rows(tables[p["sums"]]) if int(r["shares"]) == own]
        need(len(sums) == 2 and own < shares["in the agreement"], "two closing prices for America's own shares")
        need(p["worth"]["number"] == f"${(sums[0] / 10**9).quantize(Decimal('0.1'), ROUND_HALF_UP)} billion" and p["less"]["number"] == f"−${int(((sums[0] - sums[1]) / 10**8).quantize(Decimal(1), ROUND_HALF_UP)) * 100} million" and p["worth"]["number"] in " ".join(c["title"]), "the sums are not those of the tables")
        out.update(high=p["high"], print=dict(file=p["cut"], pieces=info["rows"], words=[q["word"] for q in info["places"]]), across=p["across"], said=dict(word=said["word"], times=len(table), head=curl(said["head"])), never=dict(word=never["word"], head=curl(never["head"])), over=curl(p["over"]), worth={k: curl(x) for k, x in p["worth"].items()}, less={k: curl(x) for k, x in p["less"].items()})
    elif p["kind"] == "answers":
        out["answers"] = []
        for q in p["answers"]:
            [r] = [r for r in table if r["id"] == q["id"]]
            words, day = " ".join(q["lines"]), date.fromisoformat(r["day"])
            need(words in r["words"] and q["mark"] in words and sum(q["mark"] in x for x in q["lines"]) == 1 and q["head"].startswith(f"{day:%B} {day.day}, {day.year}, minute {r['minute']}") and r["speaker"] == p["speaker"], "another sentence, day or minute than the table's")
            out["answers"].append(dict(head=curl(q["head"]), lines=[curl(x) for x in q["lines"]], mark=curl(q["mark"])))
        days = [next(r["day"] for r in table if r["id"] == q["id"]) for q in p["answers"]]
        need(len(days) == 2 and days[0] < days[1] and all(q["mark"] in " ".join(c["title"]) or q["mark"].split(" which ")[-1] in " ".join(c["title"]) for q in p["answers"]), "the title says something else")
        money = {r["from"]: Decimal(r["together"]) for r in rows(tables[p["money"]]) if r["counted"] == "yes"}
        a, b = (money[q["row"]] for q in p["parts"])
        people = {r["from"] for r in rows(tables[p["people"]]) if r["counted_as"] == p["parts"][1]["row"]}
        need([q["number"] for q in p["parts"]] == [f"${(x / 10**6).quantize(Decimal('0.1'), ROUND_HALF_UP)} million" for x in (a, b)] and a + b > sum(money.values()) * Decimal("0.999") and str(len(people)) in " ".join(p["parts"][1]["said"]), "the two parts are not those of the table, or something larger is left out")
        out.update(high=p["high"], size=p["size"], over=curl(p["over"]), share=float(a / (a + b)), parts=[dict(number=q["number"], said=[curl(x) for x in q["said"]]) for q in p["parts"]], beneath=[curl(x) for x in p["beneath"]])
    elif p["kind"] == "trail":
        v = {r["step"]: Decimal(r["dollars"]) for r in table}
        need(v["A"] + v["B"] - v["C"] - v["D"] == v["E"] and v["G"] - v["F"] - v["A"] - v["I"] == v["J"] and v["J"] * 2 > v["B"], "the steps do not add up, or it is less than half of the gift")
        n = lambda x: f"${x.quantize(Decimal(1), ROUND_HALF_UP):,}"
        out.update(high=p["high"], bars=[[str(v["A"]), str(v["B"])], [str(v["A"] + v["F"]), str(v["C"] - v["A"])], [str(v["G"] - v["J"]), str(v["J"])]], numbers=[n(v["A"]), n(v["B"]), n(v["G"] - v["J"]), n(v["J"]), n(v["G"])], heads=[[curl(x) for x in h] for h in p["heads"]], words={k: [curl(x) for x in w] for k, w in p["words"].items()}, beneath=[curl(x) for x in p["beneath"]])
        said = " ".join(x for h in p["heads"] for x in h)
        need(f"${(v['C'] / 10**6).quantize(Decimal('0.1'))} million" in said and n(v["F"]) in said and f"${v['B'] / 10**6:.0f} million" in c["title"][0], "a head or the title has another sum")
    elif p["kind"] == "list":
        given = [r for r in rows(tables[p["givers"]]) if r["counted_as_given"] == "yes"]
        out.update(high=p["high"], over=curl(p["over"]), blocks=[])
        for b in p["pacs"]:
            mine = sorted((r for r in table if r["pac"] == b["pac"]), key=lambda r: -Decimal(r["dollars"]))
            whole = sum(Decimal(r["dollars"]) for r in mine)
            need(b["sum"] == f"${(whole / 10**6).quantize(Decimal('0.1'), ROUND_HALF_UP)} million" and b["head"].startswith(b["pac"] + ", "), "another sum than the rows")
            got = {r["from"]: Decimal(r["dollars"]) for r in given if r["pac"] == b["pac"]}
            need(b["share"].startswith(f"{(100 * got[p['giver']] / sum(got.values())).quantize(Decimal(1), ROUND_HALF_UP)} percent "), "another share than the gifts")
            need(all(r["for_or_against"] in SIDE and r["in_the_end"] in ("won", "lost") for r in mine), "a row without its side or its end")
            out["blocks"].append(dict(head=curl(b["head"]), sum=b["sum"], share=curl(b["share"]), rows=[dict(name=r["name"], where=r["race"], usd=r["dollars"], side=r["for_or_against"], result=r["in_the_end"]) for r in mine]))
        need(sum(len(b["rows"]) for b in out["blocks"]) == len(table), "a candidate of the table is not on the card")
        every = [Decimal(r["usd"]) for b in out["blocks"] for r in b["rows"]]
        need(c["title"][0].startswith(f"${(sum(every) / 10**6).quantize(Decimal(1), ROUND_HALF_UP)} million ") and c["title"][1].endswith("He lost.") == (max((r for b in out["blocks"] for r in b["rows"]), key=lambda r: Decimal(r["usd"]))["result"] == "lost") and f" {len(every)} " in c["title"][0] and (max(every) * 2 > sum(every)) == ("More than half" in c["title"][1]), "the title says something else than the rows")
    elif p["kind"] == "flow":
        given = [r for r in rows(tables[p["gifts"]]) if r["kind"] == "gift"]
        coms = [k for k, _ in p["names"]]                                                      # a list, so that no file that sorts its keys can change the order
        add = lambda who, among: {k: v for k in among if (v := sum((Decimal(r["dollars"]) for r in given if r["committee"] == k and who(r)), Decimal(0)))}
        from_it, passed = add(lambda r: r["giver"] == p["giver"], coms), add(lambda r: r["giver"] == coms[2], coms[:2])
        persons = [r for r in given if r["who_that_is"] == "person" and r["committee"] in coms[:3]]
        named, people, at_lab = add(lambda r: r in persons, coms[:3]), {r["giver"] for r in persons}, sum(Decimal(r["dollars"]) for r in persons if r["employer"].startswith(p["lab"]))
        need(set(from_it) == set(coms) == {r["committee"] for r in given} and set(passed) == set(coms[:2]) and set(named) == set(coms[:3]), "a committee of the table is not on the card")
        def brief(race):
            for a, b in p["brief"]:
                race = race.replace(a, b)
            return race.removeprefix("House, ") if race.startswith("House") else race.removeprefix("Senate, ") + " Senate"
        need({r["pac"] for r in table} == set(coms[:2]) and {r["for_or_against"] for r in table} <= set(SIDE), "ads of another committee")
        ads = [dict(id=r["cand_id"], committee=r["pac"], name=r["name"], party=r["party"], where=r["race"], short=brief(r["race"]), usd=r["dollars"], side=r["for_or_against"]) for r in sorted(table, key=lambda r: -Decimal(r["dollars"]))]
        out.update(high=p["high"], scale=p["scale"], every=p["every"], front=p["front"], point=[curl(x) for x in p["point"]], announced=p["announced"], said=p["said"], lab=p["lab"], names=dict(p["names"]), giver=p["giver"], from_it={k: str(v) for k, v in from_it.items()}, passed={k: str(v) for k, v in passed.items()}, named={k: str(v) for k, v in named.items()}, people=len(people), at_lab=str(at_lab), ads=ads)
    elif p["kind"] == "frames":
        by, out["columns"], out["rows"] = {r["film"]: r for r in table}, [], []
        need(len(by) == len(table), "one film twice in the table")
        for q in p.get("columns", []):
            money = {r["from"]: Decimal(r["dollars"]) for r in rows(tables[p["money"]]) if r["pac"] == q["pac"] and r["counted_as_given"] == "yes"}
            part = next(v for k, v in money.items() if k.startswith("Public First Action")) / sum(money.values()) * 100
            out["columns"].append([curl(q["pac"]), curl(q["said"]), curl(q["share"].format(part=f"{part.quantize(Decimal(1), ROUND_HALF_UP)}"))])
        for q in p["rows"]:
            films = [by[f["film"]] for f in q["films"]]
            need(len(films) == (len(out["columns"]) or 1) and all(r["paid_for_by"] == c_["pac"] for r, c_ in zip(films, p.get("columns", []))), "a film of another payer in the column")
            need(all(f["cut"] in pictures and (not f.get("paid") or f["paid"] in pictures) for f in q["films"]), "a picture is missing")
            out["rows"].append(dict(head=curl(q.get("head", "")), films=[dict(cut=f["cut"], paid=f.get("paid"), box=f.get("box"), big=curl(p["big"].format(**r)) if p.get("big") else "", label=curl(p["label"].format(**r, state=r["place"].split(",")[0])) if p.get("label") else "", says=curl(r[p["says"]]), payer=curl(r["paid_for_by"])) for f, r in zip(q["films"], films)]))
        out.update(high=p["high"], wide=p["wide"], apart=p.get("apart", 10), space=p.get("space", 44))
    elif p["kind"] == "sixty":
        has, days = {r["id"]: curl(r["words"]) for r in rows(tables[p["said"]])}, [r["day"] for r in table]
        first, last = (date.fromisoformat(p[k]["day"]) for k in ("upper", "lower"))
        out.update(high=p["high"], days=(last - first).days, named=[], over=curl(p["over"].format(days=(last - first).days)), beside=curl(p.get("beside", "")))
        for k in ("upper", "lower"):
            q = p[k]
            info = json.loads(pictures[q["cut"] + ".json"])
            says = " ".join(curl(info["words"]).split()).replace(" .", ".")
            need(q["day"] in days and has[q["row"]].rstrip(".") in says, "the cut does not have the words of its row, or its day is not in the table")
            out[k] = dict(cut=q["cut"], label=curl(q["label"]), marks=info["marks"], wide=q["wide"], says=says)
        for q in p["named"]:
            at = (date.fromisoformat(q["day"]) - first).days
            need(q["day"] in days and 0 <= at < out["days"], "a day that is not in the table or not among the squares")
            need(not q.get("row") or re.search("\u201c(.+)\u201d", curl(" ".join(q["lines"])))[1] in has[q["row"]], "a quotation that its row does not have")
            out["named"].append(dict(at=at, day=curl(q["name"]), lines=[curl(x) for x in q["lines"]]))
        need(f"{out['days']} days later" in " ".join(c["title"]), "the title counts other days")
    elif p["kind"] == "pot":
        of = lambda s: next(k for a, k in (("Public First Action,", "nonprofit"), ("Public First,", "sister"), ("people at Anthropic", "lab"), ("other ", "others")) if s.startswith(a))
        cash, sums = lambda v: f"${Decimal(v).quantize(Decimal(1), ROUND_HALF_UP):,}", {}
        for r in table:
            sums[of(r["who_gave"])] = sums.get(of(r["who_gave"]), 0) + Decimal(r["dollars"])
        whole = sum(sums.values())
        share = (100 * sum(sums[k] for k in p["big"]) / whole).quantize(Decimal(1), ROUND_HALF_UP)
        need(set(sums) == {k for k, _ in p["parts"]}, "a giver is left out")
        out.update(high=p["high"], big=f"{share}%", beside=[curl(x) for x in p["beside"]], parts=[dict(kind=k, words=curl(w), usd=str(sums[k])) for k, w in p["parts"]], whole=str(whole), names=[], story=p["story"], head=curl(p["head"]), air=p.get("air", 0), tiny=curl(p.get("tiny", "")))
        people = rows(tables["people"])
        lab = [r for r in people if r["employer_as_printed"].startswith("Anthropic")]
        count = ["no", "one", "two", "three", "four", "five", "six"]
        if "lab" in sums:
            need(sum(Decimal(r["dollars"]) for r in lab) == sums["lab"] and next(w for k, w in p["parts"] if k == "lab").lower().startswith(count[len(lab)] + " "), "another number of people at Anthropic")
        if p.get("names"):
            out["names"] = [[r["name"], cash(r["dollars"])] for r in sorted(lab, key=lambda r: -Decimal(r["dollars"]))]
        if p["story"] == "day":
            q = next((r for r in rows(tables[p["days"]]) if r["day"] == p["day"]), None)
            need(q is not None and Decimal(q["dollars"]) == Decimal(q["other_dollars"]) and q["employer_as_printed"].startswith("Anthropic"), "two sums that are not the same")
            out["day"] = dict(who=q["giver"], what=curl(p["what"]), sides=[dict(pac=q[k], side=curl(p["sides"][q[k]]), usd=q[d]) for k, d in (("other_pac", "other_dollars"), ("one_pac", "dollars"))])
            for r in rows(tables[p["days"]]):
                need(r is q or r["day"] == p["day"] or cash(r["dollars"]) in p["tiny"] and r["dollars"] == r["other_dollars"], "the small line has another sum")
        elif p["story"] == "rest":
            other = [r for r in rows(tables["gifts"]) if r["who_that_is"] == "another group"]
            out["rest"] = [dict(name=r["name"], what=curl(p["calls"].get(r["name"], r["employer_as_printed"])), usd=r["dollars"], kind="lab" if r in lab else "others") for r in sorted(people, key=lambda r: -Decimal(r["dollars"]))] + [dict(name=curl(p["calls"][r["giver"]][0]), what=curl(p["calls"][r["giver"]][1]), usd=r["dollars"], kind="others") for r in other]
            need(sum(Decimal(r["usd"]) for r in out["rest"]) == whole - sums["nonprofit"] - sums["sister"], "somebody is missing in the rest")
        else:
            went = {}
            for r in rows(tables["where_it_went"]):
                went[r["to"]] = went.get(r["to"], 0) + Decimal(r["dollars"])
            need(set(went) == set(p["sides"]) and sum(went.values()) <= whole, "it gave to somebody else, or more than it had")
            out["out"] = [dict(pac=k, side=curl(p["sides"][k]), usd=str(went[k])) for k in p["sides"]]
    elif p["kind"] == "promise":
        flat = lambda x: " ".join(curl(x).replace("\u200b", "").split())
        said = {r["id"]: r for r in rows(tables["quotations"])}
        need(" ".join(out["title"]).strip("\u201c\u201d") in curl(said[p["said"]]["words"]) and out["title"][0][0] == "\u201c" and out["title"][-1][-1] == "\u201d", "the title is not in what was said")
        policy = {r["version"]: r for r in rows(tables["the_policy"])}
        out.update(high=p["high"], title_size=p["title_size"], foot_size=c.get("foot_size", 72), who=[curl(x) for x in p["who"]], papers=[], hinge=dict(words=curl(p["hinge"]["words"]), who=curl(p["hinge"]["who"])))
        for q in p["papers"]:
            info, r = json.loads(pictures[q["cut"] + ".json"]), policy[q["version"]]
            says, whole = flat(" ".join(info["row_words"])), flat(said[r["quotation"]]["words"])
            need(whole in says and flat(info["marked_words"]) in whole and f"version {q['version']}" in info["document"], "the cut is not that sentence of that version")
            need(q["year"] == r["in_force_from"][:4], "another year")
            out["papers"].append(dict(cut=q["cut"], marks=info["marks"], rows=info["rows"], says=says, year=q["year"], label=[curl(x) for x in q["label"]]))
        need([policy[q["version"]]["in_force_from"] for q in p["papers"]] == sorted(policy[q["version"]]["in_force_from"] for q in p["papers"]) and p["papers"][-1]["version"] == list(policy)[-1], "not the newest version, or the wrong order")
        need(out["hinge"]["words"].strip("\u201c\u201d") in curl(said[p["hinge"]["row"]]["words"]) and said[p["hinge"]["row"]]["who_or_where"] in p["hinge"]["who"], "the words between the papers have no row")
        shares = {r["when"]: r for r in rows(tables["the_shares"])}
        now, then = shares[p["now"]], shares[p["then"]]
        need(now["shares"] == then["shares"] and all(int(r["dollars"]) == int(Decimal(r["shares"]) * Decimal(r["dollars_a_share"])) for r in (now, then)), "not the same shares, or another sum")
        b = lambda v: f"${(Decimal(v) / 1000000000).quantize(Decimal('0.1'), ROUND_HALF_UP)} billion"
        need(p["then"] in p["below"], "the earlier price has another day")
        out.update(now=now["dollars"], then=then["dollars"], sum=b(now["dollars"]), over=curl(p["over"]), beside=[curl(x) for x in p["beside"]], below=curl(p["below"].format(then=b(then["dollars"]))), below_size=p["below_size"])
    elif p["kind"] == "climb":
        said = {r["id"]: curl(r["words"]) for r in rows(tables["quotations"])}
        need(" ".join(out["title"]).strip("\u201c\u201d") == said[p["said"]] and out["title"][0][0] == "\u201c" and out["title"][-1][-1] == "\u201d", "the title is not the one of the article")
        day, m = lambda x: date.fromisoformat(x), lambda v: f"${(Decimal(v) / 1000000).quantize(Decimal('0.1'), ROUND_HALF_UP)}"
        short = lambda d: f"{['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.'][d.month - 1]} {d.day}"
        names, first = p["lines"], day(table[0]["day"])
        need([r["day"] for r in table] == sorted({r["day"] for r in table}) and all(Decimal(a[k]) <= Decimal(b[k]) for a, b in zip(table, table[1:]) for k in names), "a sum that gets smaller, or days out of order")
        at = lambda d: next(r for r in reversed(table) if r["day"] <= d)
        over = next(r["day"] for r in table if Decimal(r[p["ahead"]]) > max(Decimal(r[k]) for k in names if k != p["ahead"]))
        need(over == p["cross"]["day"] and all(Decimal(r[p["ahead"]]) > max(Decimal(r[k]) for k in names if k != p["ahead"]) for r in table if r["day"] >= over), "they cross on another day, or more than once")
        w = p["word"]
        need(curl(w["quote"]).strip("\u201c\u201d") in said[w["row"]] and curl(w["quote"]) in " ".join(curl(x) for x in w["lines"]) and short(day(w["day"])) in w["lines"][0] and short(day(over)) in p["cross"]["lines"][0], "a mark with other words or another day")
        out.update(high=p["high"], title_size=p["title_size"], foot_size=c.get("foot_size", 72), head=curl(p["head"]), days=(day(table[-1]["day"]) - first).days, ends=[short(first), f"{short(day(table[-1]['day']))}: {p['end']}"],
                   months=[[(date(y, k, 1) - first).days, short(date(y, k, 1)).split()[0]] for y in range(first.year, first.year + 2) for k in range(1, 13) if first < date(y, k, 1) < day(table[-1]["day"])],
                   lines=[dict(key=k, tone=q["tone"], words=[curl(x) for x in q["words"]], end=m(table[-1][k]), last=table[-1][k], points=[[(day(r["day"]) - first).days, r[k]] for r in table]) for k, q in names.items()],
                   article=dict(at=(day(p["article"]["day"]) - first).days, line=curl(f"{short(day(p['article']['day']))}, {p['article']['words']}"), sums=[dict(key=k, says=m(at(p["article"]["day"])[k]) + " million", usd=at(p["article"]["day"])[k]) for k in names]),
                   cross=dict(at=(day(over) - first).days, usd=at(over)[p["ahead"]], lines=[curl(x) for x in p["cross"]["lines"]]), word=dict(at=(day(w["day"]) - first).days, lines=[curl(x) for x in w["lines"]]))
        need(short(day(p["article"]["day"])).split()[1] in out["under"] and str(day(p["article"]["day"]).year) in out["under"], "the article has another day")
    elif p["kind"] == "fortunes":
        said = {r["id"]: curl(r["words"]) for r in rows(tables["quotations"])}
        quote, answer = " ".join(out["title"]), said[p["said"]]
        need(quote[0] == "\u201c" and quote[-1] == "\u201d" and quote[1:-1] in answer, "the title is not a sentence of the answer")
        behind = answer.split(quote[1:-1])[1].split(". ")[0 if answer.split(quote[1:-1])[1][:2] != ". " else 1]
        named = [r["as_carson_named_it"] for r in table]
        need(all(n in behind for n in named) and [behind.index(n) for n in named] == sorted(behind.index(n) for n in named), "the next sentence does not name them, or in another order")
        out.update(high=p["high"], title_size=p["title_size"], who=[curl(x) for x in p["who"]], over=curl(p["over"]), rows=[])
        for r, q in zip(table, p["rows"], strict=True):
            yes = r["bought_anthropic_shares"] == "yes"
            buyer = r["who_bought"].split(",")[0]
            need(yes or (r["bought_anthropic_shares"] == "none found" and not r["who_bought"] and not r["year"]), "neither yes nor none found")
            need(r["as_carson_named_it"].split()[0] in q["name"] and (not yes or buyer in q["buyer"]), "another funder or another buyer")
            out["rows"].append(dict(name=curl(q["name"]), company=curl(r["company"]), buyer=curl(q["buyer"]) if yes else "", did="bought into Anthropic" if yes else "", year=f" in {r['year']}" if yes else "", none="" if yes else curl(p["none"])))
        sums = {r["what"]: r["dollars"] for r in rows(tables["the_returns"])}
        part, whole = (int(next(v for k, v in sums.items() if k.startswith(p[x]))) for x in ("part", "whole"))
        need(0 < part < whole and any(p["director"] in k and k.endswith("director") for k in sums), "no share, or the return has no such director")
        m = lambda v: f"${(Decimal(v) / 1000000).quantize(Decimal('0.1'), ROUND_HALF_UP)} million"
        share = (Decimal(100 * part) / whole).quantize(Decimal(1), ROUND_HALF_UP)
        out.update(part=part, whole=whole, inside=m(part), bar=curl(p["bar"].format(whole=m(whole))), below=[curl(x.format(share=share)) for x in p["below"]])
        need(p["director"] in " ".join(out["below"]), "the director is not named")
    elif p["kind"] == "newyear":
        day = lambda r: date.fromisoformat(r["day"])
        [cash] = [r for r in table if r["what"].startswith("cash of")]
        [news] = [r for r in table if r["how_it_is_known"].startswith("announced")]
        gifts = [r for r in table if r["what"].startswith("to ") and day(r) > day(cash)]
        need([day(r) for r in gifts] == sorted(day(r) for r in gifts) and day(cash) < day(news) and all(r["how_it_is_known"] == "filed" for r in [cash, *gifts]), "not in the order of the days, or not from a filing")
        whole = sum(Decimal(r["dollars"]) for r in gifts)
        said = f"${whole / 1000000:.1f} million"
        need(whole == Decimal(said[1:].split()[0]) * 1000000, "the sum is not as round as it is written")
        long_ = lambda d: f"{MONTHS[d.month - 1]} {d.day}"
        short = lambda d: f"{ {1: 'Jan.', 2: 'Feb.', 12: 'Dec.'}[d.month]} {d.day}"
        usd = f"${Decimal(cash['dollars']):,.0f}"
        need(usd in out["title"][0] and long_(day(cash)) in out["title"][0] and said in out["title"][1] and long_(day(gifts[-1])) in out["title"][1], "the title has another sum or another day")
        need(f"${Decimal(news['dollars']) / 1000000:.0f} million" in " ".join(p["news"]) and short(day(news)) in p["news"][0], "the mark has another sum or another day")
        out.update(high=p["high"], foot_size=c.get("foot_size", 72), who=[curl(x) for x in p["who"]], cash=dict(usd=usd, exact=cash["dollars"], day=short(day(cash)), under=curl(p["cash"])), sum=said, whole=str(whole), last=short(day(gifts[-1])), given=curl(p["given"]),
                   days=(day(gifts[-1]) - day(cash)).days, news=dict(at=(day(news) - day(cash)).days, lines=[curl(x) for x in p["news"]]), gifts=[dict(day=short(day(r)), to=curl(r["what"][3:]), usd=r["dollars"]) for r in gifts])
    elif p["kind"] == "answer":
        flat = lambda x: re.sub(r"(?<=[a-z])- (?=[a-z])", "", " ".join(curl(x).replace("\u200b", "").split()))
        said, places = {r["id"]: flat(r["words"]) for r in rows(tables["quotations"])}, rows(tables["the_bill"])

        def cut_(n, **more):
            info = json.loads(pictures[n + ".json"])
            return dict(cut=n, marks=info["marks"], rows=info["rows"], says=flat(" ".join(info["row_words"])), marked=flat(info["marked_words"]), page=str(info.get("page", "")), document=info["document"], **more)
        a = [cut_(n) for n in p["answer"]["cuts"]]
        need(" ".join(q["says"] for q in a) in said[p["answer"]["row"]] and a[-1]["says"][-1] == ".", "the answer has other words than its row, or is not whole")
        for q in a[1:]:
            q["marks"] = []
        out.update(high=p["high"], title_size=p["title_size"], foot_size=c.get("foot_size", 72), who=[curl(x) for x in p["who"]], answer=a, over=curl(p["over"]), rows=[], also=None)
        if p.get("also"):
            out["also"] = dict(cut_(p["also"]["cut"], label=curl(p["also"]["label"])), marks=[])
            need(out["also"]["says"] in said[p["also"]["row"]], "that is not in the row")
        for q in p["rows"]:                                                                                  # a line of the bill beside its page
            r = cut_(q["cut"], label=curl(q["label"]))
            need([x for x in places if x["page"] == r["page"] and r["marked"] in flat(x["words_of_the_bill"])], "the marked words are not that page's place in the table")
            out["rows"].append(r)
        need([int(q["page"]) for q in out["rows"]] == sorted(int(q["page"]) for q in out["rows"]), "the pages stand in their order")
        n = p["next"]
        out["next"] = cut_(n["cut"], year=n["year"], label=curl(n["label"]), source=curl(n["source"]))
        need(out["next"]["says"].rstrip(",") in said[n["row"]] and out["next"]["document"] in n["source"] and "in the new year" in said[n["row"]] and int(n["year"]) == 1 + int(re.search(r"(\d{4})$", out["next"]["document"])[1]), "the next rule has other words, another source or another year")
    elif p["kind"] == "states":
        two = []
        for s in p["states"]:
            mine = [r for r in table if r["state"] == s["state"]]
            need([r["party"] for r in mine] == list(PARTY), "a state has other parties, or another order, in the table")
            given = [int(r["dollars"]) for r in mine]
            need(sorted(given)[0] == 0 < max(given), "a state where both parties, or none, were given something")
            two.append(dict(state=curl(s["state"]), runs=[curl(x) for x in s["runs"]], bars=[dict(party=r["party"], usd=v, number=f"${v:,}") for r, v in zip(mine, given)]))
            need(max(two[-1]["bars"], key=lambda b: b["usd"])["party"] in " ".join(s["runs"]), "the party that was given the money is not the one that runs the state")
        need(2 <= len(two) <= 3 and [r["state"] for r in table[::2]] == [s["state"] for s in p["states"]] and {b["party"] for s in two for b in s["bars"] if b["usd"]} == set(PARTY), "not every state of the table in its order, or one party alone")
        out.update(high=p["high"], title_size=p["title_size"], foot_size=c.get("foot_size", 72), under_low=p["under_low"], sizes=p["sizes"], states=two)
    elif p["kind"] == "access":
        flat = lambda x: " ".join(curl(x).split())
        said, reports = {q["id"]: q for q in rows(tables["quotations"])}, table
        out.update(high=p["high"], title_size=p["title_size"], name_size=p["name_size"], foot_size=c.get("foot_size", 72), under=curl(p["who"]), papers=[], count=dict(said=curl(p["count"]), days=[q["published"].rsplit(",", 1)[0] for q in reports]))
        need(all(q["times_the_sentence"] == "1" for q in reports) and len(reports) == {"three": 3}[re.search(r"in all (\w+)", p["count"])[1]], "another number of reports has the sentence")
        need(len({flat(said[k]["words"]) for k in p["same"]}) == 1 and [said[k]["address"] for k in p["same"]] == [q["address"] for q in reports], "the sentence is not the same in each report")
        for q in p["papers"]:
            info, r = json.loads(pictures[q["cut"] + ".json"]), said[q["row"]]
            says = flat(" ".join(info["row_words"]))
            need(says.rstrip(",") in flat(r["words"]) and info["address"] == r["address"] and all(flat(m).rstrip(",") in says for m in info["marked_words"]), "the cut has other words than its row, or is from another page")
            need(q.get("first") is None or flat(r["words"]).startswith(says[:20]), "the sentence is not cut from its first word")
            out["papers"].append(dict(cut=q["cut"], marks=info["marks"], rows=info["rows"], says=says, address=r["address"], name=q["name"], label=[curl(x) for x in q["label"]], day=info["document"]))
        need(p["same"][0] == p["papers"][1]["row"] and p["papers"][2]["ranked"] in said and said[p["papers"][2]["ranked"]]["address"] == out["papers"][2]["address"] and "highest to lowest" in said[p["papers"][2]["ranked"]]["words"], "the ranking is not in that report")
        need(all(out["papers"][k]["day"].split(", ", 1)[1] in " ".join(out["papers"][k]["label"]) for k in (0, 1)), "a paper with another day")
    elif p["kind"] == "dozen":
        flat, words_of = lambda x: " ".join(curl(x).split()), {q["id"]: q for q in rows(tables["quotations"])}
        def stands(q):                                                                                              # out of the table alone
            yes, w = q["one_of_the_five"] == "yes", q["where_it_stands"]
            need(yes == (("in the chip bill" in w.lower() and "Not in" not in w) or w.startswith("In California's law, ")), "the five are not the ones in the bill or in the law")
            return "none" if not yes else "law" if w.startswith("In California's law, ") else "bill"
        need([q["number"] for q in table] == [str(n) for n in range(1, 13)], "not twelve things, or not in their order")
        kinds = {int(q["number"]): stands(q) for q in table}
        count = {k: sum(v == k for v in kinds.values()) for k in ("bill", "law", "none")}
        need(count["bill"] + count["law"] == 5 and any("12 ideas" in x for x in out["title"]) and any("Five are in a law or a bill" in x for x in out["title"]), "another count than the title's")
        def paper(q, label=""):
            info, row = json.loads(pictures[q["cut"] + ".json"]), words_of[q["row"]]
            says, whole_ = flat(" ".join(info["row_words"])).replace(" ,", ",").replace(" .", "."), flat(row["words"])
            need(says.rstrip(",") in whole_ and row["source_id"] == "S1", "the cut is not in the quotation of the table")
            return dict(cut=q["cut"], marks=info["marks"], rows=info["rows"], says=says.rstrip(","), label=curl(label))
        most = paper(p["most"], p["most"]["label"])
        need("12" in most["label"] and "main text" in most["says"], "the sentence is about another number")
        now = []
        for q in p["rows"]:
            r = table[q["n"] - 1]; w, x = r["where_it_stands"].lower(), " ".join(q["now"]).lower()
            need(q["row"] in ("Q%02d" % q["n"],) and words_of[q["row"]]["place"] == f"idea {q['n']}", "another idea's words")
            need({"bill": "in the chip bill" in x and "abroad" in x and "abroad" in r["what_is_different"], "law": x.startswith("law in california") and w.startswith("in california's law"),
                  "none": x.startswith("passed in california") and "vetoed" in x and w == "in sb 1047, vetoed" and r["what_is_different"].startswith("Passed by both houses in California")}[kinds[q["n"]]], "it does not stand there")
            now.append(dict(n=q["n"], kind=kinds[q["n"]], now=[curl(x) for x in q["now"]], sub=curl(q["sub"]), **paper(q)))
        out.update(high=p["high"], title_size=p["title_size"], foot_size=c.get("foot_size", 72), who=[curl(x) for x in p["who"]], who_size=p.get("who_size", 72), kinds=kinds, count=count, where=curl(p["where"]), keys=[[k, curl(w)] for k, w in p["keys"]], most=most, heads=[curl(x) for x in p["heads"]], now=now)
        need([k for k, w in p["keys"]] == ["bill", "law", "none"] and "in one form or another" in out["where"], "the key is not whole")
        if p.get("left"):
            q = p["left"]; out["left"] = paper(q, q["label"]); need(q["row"] == "Q30" and "weakly" in out["left"]["says"], "without its weakly")
    elif p["kind"] == "form":
        flat, said = lambda x: " ".join(curl(x).split()), {q["id"]: q for q in rows(tables["quotations"])}
        items = {q["item"]: q for q in table if q["report"] == p["report"]}
        need(len(items) == 12, "another form")
        [low_] = re.findall(r"\((at least \d+)\)", items[p["rows"][0]["item"]]["answer"])                           # the number stands in the answer of the form
        need(p["number"].lower() == low_ and flat(said[p["of"]]["words"]) == flat(items[p["rows"][0]["item"]]["answer"]), "another number than the form's")
        what = flat(" ".join(p["what"]))
        [q_] = re.findall("\u201c([^\u201d]+)\u201d", what)
        need(q_ in flat(said[p["of"]]["words"]) and "the AI of Anthropic, Google, Meta and OpenAI" in what and "Anthropic, Google, Meta, and OpenAI" in said[p["who_took_part"]]["words"], "other words, or other companies")
        def piece(cut, whole, first):
            info = json.loads(pictures[cut + ".json"]); says = flat(" ".join(info["row_words"]))
            need(flat(whole).startswith(says) if first else says == flat(whole), "the cut is not that line of the form")
            return dict(cut=cut, marks=info["marks"], rows=info["rows"], says=says, page=info["page"])
        form = [dict(item=q["item"], ask=piece(q["ask"], items[q["item"]]["question"].replace("Requirement: ", ""), False), answer=piece(q["answer"], items[q["item"]]["answer"], False), large=q.get("large", 1)) for q in p["rows"]]
        head = said[p["head"]["row"]]["words"]; words = head[head.index(p["head"]["from"]):]
        [tie_] = re.findall("“([^”]+)”", curl(p["head"]["about"])); need(tie_ in flat(said["Q10"]["words"]) and "footnote" in said["Q10"]["place"] and "footnote" in p["head"]["about"], "what the head wrote about is not said")
        need(head[:head.index(p["head"]["from"])].endswith(". ") and p["head"]["mark"] in words and words.endswith("."), "the sentence is not whole")
        out.update(high=p["high"], title_size=p["title_size"], foot_size=c.get("foot_size", 72), number=p["number"], what=[curl(x) for x in p["what"]], by=curl(p["by"]), heads=[curl(x) for x in p["heads"]], form=form, head=dict(label=curl(p["head"]["label"]), about=curl(p["head"]["about"]), words=flat(words), mark=flat(p["head"]["mark"]), size=p["head"].get("size", 82)))
    elif p["kind"] == "world":
        flat, said = lambda x: " ".join(curl(x).replace(" ),", "),").split()), {q["id"]: q for q in table}
        def paper(q):
            info, row = json.loads(pictures[q["cut"] + ".json"]), said[q["row"]]; says, whole = flat(" ".join(info["row_words"])), flat(row["words"]); at = whole.index(says)
            need((at == 0 or whole[at - 2] in ".)") and (whole[at + len(says) - 1] in ".," ), "the cut does not begin with the first word of its sentence")
            return dict(cut=q["cut"], marks=info["marks"], rows=info["rows"], says=says, address=info["address"], label=curl(q["label"]), about=curl(q.get("about", "")), part=q.get("part", 1))
        voices = []
        for q in p["voices"]:
            whole = said[q["row"]]["words"]; at = whole.index(q["words"])
            need((at == 0 or whole[at - 2] == ".") and q["words"].endswith(".") and q["mark"] in q["words"], "half of a sentence")
            voices.append(dict(label=curl(q["label"]), about=curl(q["about"]), words=flat(q["words"]), mark=flat(q["mark"])))
        out.update(high=p["high"], title_size=p["title_size"], foot_size=c.get("foot_size", 72), day=curl(p["day"]), first=paper(p["first"]), voices=voices, last=paper(p["last"]), size=p.get("size", 82))
    elif p["kind"] == "newhouse":
        a, b = p["groups"]; days = [r[a["first"]] for r in rows(tables[a["table"]])]; none = rows(tables[b["table"]])
        early, late = sum(d < p["election"] for d in days), sum(d == p["day"] for d in days)
        need(early + late == len(days), "a first gift on another day")
        need(all(float(r[b["sum"]]) == 0 for r in none), "a gift to one of the empty squares")
        need(a["big"] == f"{len(days)} of {len(days)}" and b["big"] == f"0 of {len(none)}" and p["parts"][0]["head"].startswith(f"{early} ") and p["parts"][1]["head"].startswith(f"{late} "), "another number than the table")
        cuts = []
        for n in sum(p["print"]["cuts"], []):
            info = json.loads(pictures[n + ".json"]); cuts.append(dict(cut=n, marks=info["marks"], rows=info["rows"], says=curl(" / ".join(info["row_words"])), address=info["address"]))
        out.update(high=p["high"], title_size=p["title_size"], foot_size=c.get("foot_size", 72), early=early, late=late, none=len(none), groups=[dict(name=q["name"], big=q["big"]) for q in p["groups"]],
                   parts=[dict(head=curl(q["head"]), under=[curl(x) for x in q["under"]], color=q["color"]) for q in p["parts"]], empty=curl(p["empty"]), label=curl(p["print"]["label"]), beneath=curl(p["print"]["beneath"]), cuts=cuts, columns=len(p["print"]["cuts"][0]) if cuts else 0)
    elif p["kind"] == "roll":
        by, seen = {}, set()
        for r in table:
            need(r["state"] in p["states"] and r["district"].isdigit(), "a state without a name"); need(r["first_gift"] < p["election"] or r["first_gift"] == p["day"], "a first gift on another day")
            by.setdefault(p["states"][r["state"]], []).append(dict(name=curl(r["name"]), district=str(int(r["district"])), dollars=f"${float(r['net_usd']):,.0f}", late=r["first_gift"] == p["day"])); need((r["state"], r["district"]) not in seen, "a district twice"); seen.add((r["state"], r["district"]))
        need(len(table) == p["many"] and p["key"][0]["words"].startswith(f"{sum(not q['late'] for x in by.values() for q in x)} ") and p["key"][1]["words"].startswith(f"{sum(q['late'] for x in by.values() for q in x)} "), "another number than the table")
        out.update(high=p["high"], title_size=p["title_size"], foot_size=c.get("foot_size", 72), said=[curl(x) for x in p["said"]], states=[dict(state=k, rows=sorted(v, key=lambda q: int(q["district"]))) for k, v in sorted(by.items())], breaks=p["breaks"], key=[dict(words=curl(q["words"]), color=q["color"]) for q in p["key"]])
    elif p["kind"] == "twice":
        said = [curl(r["words"]) for r in table]
        def quoted(words):                                                                                    # every word between quotation marks stands in the table
            for q in re.findall("\u201c([^\u201d]+)\u201d", words): need(any(" ".join(q.replace("|", " ").split()).rstrip(".") in s for s in said), "words that the table doesn't have: " + q)
            return words
        need(sum(p["name"] in s for s in said) > 1, "the name stands in no two passages"); i = json.loads(pictures[p["print"]["cut"] + ".json"])
        for r in p["words"]["none"]: [w] = [q for q in rows(tables[p["words"]["table"]]) if q["word"] == r]; need(w[p["words"]["column"]] == "0", "a word that is there")
        out.update(high=p["high"], title_size=p["title_size"], foot_size=c.get("foot_size", 72), when=curl(p["when"]), name=p["name"], wrote=curl(p["wrote"]), two=[dict(head=curl(q["head"]), does=q["does"], says=[quoted(curl(x)) for x in q["says"]]) for q in p["two"]],
                   quote_head=curl(p["quote_head"]), quote=quoted(curl(" | ".join(p["quote"]))).split(" | "), print=dict(head=curl(p["print"]["head"]), cut=p["print"]["cut"], marks=i["marks"], rows=i["rows"], says=curl(i["words"])), open=curl(p["open"]), open_says=[curl(x) for x in p["open_says"]])
        need([q["does"] for q in out["two"]] == ["loot", "reads"], "first the loot, then the papers")
    else:
        need(False, "unknown picture")
    if "cut" in c:
        info = json.loads(pictures["CUT.json"])
        need(c.get("reads", "") in info["words"] or c.get("reads", "") in " ".join(info.get("row_words", [])), "the cut does not say so")        # the lines as they read, without the numbers beside them
        out["cut"] = dict(caption=curl(c["cut"]), marks=info["marks"], rows=info.get("rows", []), reads=curl(c.get("reads", "")), **({"tall": c["tall"]} if "tall" in c else {}))
    return out


def alt(card):
    out = [" ".join(card["title"]) + (" " + card["under"] if card["under"] else "")] if card["title"] else []
    if card["kind"] == "fields":
        out += [f"{s['name']}: {s['n']} in 100, {s['said']}, drawn as one hundred little pages with {s['n']} in colour." for s in card["sides"]]
    elif card["kind"] == "switches":
        out += [f"{r['number']}: {r['name']}, {r['kind']}. {', '.join(r['names'])}. {r['over']} " + " ".join(f"“{q['says']}”" + "." * (not q["says"].endswith(".")) for q in r["cuts"]) for r in card["rows"]]
    elif card["kind"] == "pairs":
        a, b = card["days"]
        out += [f"{a['day']}, {a['who']}. {card['between']} later, {b['day']}, {b['who']}."] + [f"{r['word']}. {a['day']}: “{r['two'][0]['says']}”. {b['day']}: " + (f"“{r['two'][1]['says']}”." if r["two"][1]["cut"] else r["two"][1]["says"] + ".") for r in card["rows"]]
    elif card["kind"] == "pages":
        a, b = card["groups"]
        out += [f"{a['part']} of {a['whole']} {' '.join(a['said'])}, drawn as {a['whole']} little pages with {a['part']} in colour.", f"{b['name']}: {b['part']} of {b['whole']}, drawn the same way.", card["cut"]["caption"] + ": “" + card["cut"]["reads"] + "”", " ".join(card["after"])]
    elif card["kind"] == "lines":
        say = lambda q: ", ".join(f"{v:,} in {y}" for y, v in zip(card["years"], q["values"]))
        out += [f"Two lines by year on one scale. {q['name']}: {say(q)}." if i == 0 else f"{q['name']}: {say(q)}." for i, q in enumerate(card["lines"])]
    elif card["kind"] == "clients":
        out += [", ".join(card["names"]) + ".", *card["also"], " ".join(card["turn"]), card["cut"]["caption"] + ": “" + card["cut"]["reads"] + "”"]
    elif card["kind"] == "squares":
        a, b = card["shares"]
        out += [f"{' '.join(a['said'])}, {a['name']}. {' '.join(b['said'])}, {b['name']}.", f"One hundred squares, {a['drawn']} of them in the first color and half of one in the second."]
    elif card["kind"] == "bars":
        out += ["; ".join(f"{b['name']}: {b['number']}" for b in card["bars"]) + ", drawn as two bars on one scale."]
    elif card["kind"] == "months":
        n = {k: card["tones"].count(k) for k in ("ink", "accent", "pale")}
        out[-1:] = [f"{out[-1]} {card['big']}."]
        out += [f"{len(card['tones'])} small squares, one a month, twelve in a row, the years {card['first']} to {card['first'] + len(card['tones']) // 12 - 1}: {n['ink']} filled, {n['accent']} in color for {card['big'].removeprefix('the ')}, {n['pale']} open.", " ".join(card["beside"])]
    elif card["kind"] == "score":
        out += [f"{card['number']} {' '.join(card['said'])}. {card['part']}."] + [f"{card['row']}, {card['row_said']}.", card["cut"]["caption"] + ": “" + card["cut"]["reads"] + "”"]
    elif card["kind"] == "columns":
        out += ["Twelve columns: " + ", ".join(f"{MONTHS[(9 + i) % 12]} {s}%" for i, s in enumerate(card["shares"])) + f". A light line at 8.3%, {card['even']}.", card["cut"]["caption"] + ": “" + card["cut"]["reads"] + "”"]
    elif card["kind"] == "millions":
        out += [f"{card['squares']} small squares, {card['one'].replace('one square, ', 'each ')}. {card['part'] / 10**6:.2f} of one square is in color: {card['share']}, {card['known']}.", f"The rest: {card['rest']}.", card["cut"]["caption"] + ": “" + card["cut"]["reads"] + "”"]
    elif card["kind"] == "heard":
        out += [f"{card['said']['head']}: {card['said']['times']} pieces of the record's own print, each with that word. {card['never']['head']}: an empty frame of the same size.", f"{card['over']}: {card['worth']['number']} {card['worth']['said']}, {card['less']['number'].replace('−', 'minus ')} {card['less']['said']}."]
    elif card["kind"] == "answers":
        out += [f"{q['head']}: “{' '.join(q['lines'])}”." for q in card["answers"]] + [f"{card['over']}, one bar in two parts: " + ", ".join(f"{q['number']} {' '.join(q['said'])}" for q in card["parts"]) + ".", " ".join(card["beneath"])]
    elif card["kind"] == "trail":
        a, b, c_, d, e = card["numbers"]
        w = {k: " ".join(x) for k, x in card["words"].items()}
        out += [f"{' '.join(card['heads'][0])}: {a} {w['before']}, {b} {w['gift']}.", f"{' '.join(card['heads'][1])}.", f"{' '.join(card['heads'][2])}: {w['ads']}, {e}. {w['other'].replace('at most', 'at most ' + c_)}, {w['least']} {d} {w['gift']}.", " ".join(card["beneath"])]
    elif card["kind"] == "list":
        for b in card["blocks"]:
            out.append(f"{b['head']}, {b['sum']}. {b['share']}. " + "; ".join(f"{r['name']}, {r['where']}, ${round(Decimal(r['usd'])):,} {r['side']}" + f", in the end {r['result']}" for r in b["rows"]) + ".")
    elif card["kind"] == "flow":
        m = lambda x: f"${(Decimal(x) / 10**6).quantize(Decimal('0.1'), ROUND_HALF_UP)} million"
        out.append(f"Into {card['giver']}, a nonprofit with ${card['announced'] + card['said']} million by its own word: {card['lab']}, ${card['announced']} million, announced. {FUNDING}")
        out.append(f"1,000 people without names, ${card['said']} million, said by the group. Their bands end at its edge.")
        out.append("Out of it, in the reports: " + ", ".join(f"{' '.join(card['names'][k])} {m(v)}" for k, v in card["from_it"].items()) + f". Most of the rest is in no report to the election commission. {' '.join(card['point'])}")
        out.append(f"{card['people']} people with names gave {m(sum(Decimal(x) for x in card['named'].values()))} straight to the super PACs, {m(card['at_lab'])} of it from six people at {card['lab']}. The third PAC got {m(sum(Decimal(d[list(card['names'])[2]]) for d in (card['from_it'], card['named'])))} and passed {m(sum(Decimal(x) for x in card['passed'].values()))} to the two others.")
        if not card["every"]:
            rest = [r for r in card["ads"] if r["id"] != card["front"]]
            out.append(f"Ads for {next(r['name'] for r in card['ads'] if r['id'] == card['front'])}, {m(next(r['usd'] for r in card['ads'] if r['id'] == card['front']))}. Ads on {len(rest)} others, {m(sum(Decimal(r['usd']) for r in rest))}, for {sum(r['side'] == 'for' for r in rest)}, against {sum(r['side'] == 'against' for r in rest)}.")
        out.append("The ads: " + "; ".join(f"{r['name']}, ${round(Decimal(r['usd'])):,} {r['side']}" for r in card["ads"]) + ".")
    elif card["kind"] == "frames":
        out += [f"{a}, {b}, {c_}." for a, b, c_ in card["columns"]]
        out += [(r["head"] + ". " if r["head"] else "") + " ".join(f"{(f['big'] or f['label']).rstrip('.')}: “{f['says']}”." + (f" Under it the ad's own line: “PAID FOR BY {f['payer'].upper()}”." if f["paid"] else "") for f in r["films"]) for r in card["rows"]]
    elif card["kind"] == "sixty":
        out += [f"{card['upper']['label']}: “{card['upper']['says']}”", f"{card['over']}, a square for each. " + (card["beside"] + " " if card["beside"] else "") + " ".join(f"{q['day']}: {' '.join(q['lines'])}." for q in card["named"]), f"{card['lower']['label']}: {card['lower']['says']}"]
    elif card["kind"] == "pot":
        cash = lambda v: f"${Decimal(v).quantize(Decimal(1), ROUND_HALF_UP):,}"
        out += [f"{card['big']} {' '.join(card['beside'])}. One bar for {cash(card['whole'])}: " + "; ".join(f"{q['words']}, {cash(q['usd'])}" for q in card["parts"]) + "."]
        out += [". ".join(" ".join(q) for q in card["names"]) + "."] if card["names"] else []
        if card["story"] == "day":
            out += [f"{card['head']}: {card['day']['who']}, {card['day']['what']}. " + " ".join(f"{cash(q['usd'])} to {q['pac']}, {q['side']}." for q in card["day"]["sides"])]
        elif card["story"] == "rest":
            out += [f"{card['head']}: " + "; ".join(f"{r['name']}, {r['what']}, {cash(r['usd'])}" for r in card["rest"]) + "."]
        else:
            out += [f"{card['head']} " + " ".join(f"{cash(q['usd'])} to {q['pac']}, {q['side']}." for q in card["out"])]
        out += [card["tiny"]] if card["tiny"] else []
    elif card["kind"] == "promise":
        a, b = card["papers"]
        out += [" ".join(card["who"]) + ".", f"{a['year']}, {' '.join(a['label'])}: \u201c{a['says']}\u201d", f"{card['hinge']['words']} {card['hinge']['who']}.", f"{b['year']}, {' '.join(b['label'])}: \u201c{b['says']}\u201d", f"{card['over']} {card['sum']} {' '.join(card['beside'])}. One bar for it, and a small part of the bar in a darker color. {card['below']}."]
    elif card["kind"] == "climb":
        out += [f"{card['head']}, two lines from {card['ends'][0]} to {card['ends'][1]}. " + " ".join(f"{q['end']} {' '.join(q['words'])} at the end." for q in card["lines"]), f"{card['article']['line']} " + " and ".join(f"{q['says']} {r['words'][-1]}" for q, r in zip(card["article"]["sums"], card["lines"])) + ".", " ".join(card["word"]["lines"]) + ". " + " ".join(card["cross"]["lines"]) + "."]
    elif card["kind"] == "fortunes":
        out += [" ".join(card["who"]) + ".", card["over"] + " " + " ".join(f"{r['name']} {r['company']}. " + (f"{r['buyer']} {r['did']}{r['year']}." if r["did"] else r["none"].replace(" / ", " ") + ".") for r in card["rows"]), f"{card['bar']}. {card['inside']} of it is the first part of the bar. " + " ".join(card["below"])]
    elif card["kind"] == "newyear":
        out += [" ".join(card["who"]) + ".", f"Two bars on one scale, {card['days']} days apart. {card['cash']['day']}: {card['cash']['usd']} {card['cash']['under']}, a line so thin that it is hard to see. {card['last']}: {card['sum']} {card['given']}: " + "; ".join(f"{q['day']}, {q['to']}, ${Decimal(q['usd']):,.0f}" for q in card["gifts"]) + ".", "A mark on the line of days: " + " ".join(card["news"]["lines"]) + "."]
    elif card["kind"] == "answer":
        out += [" ".join(card["who"]) + " \u201c" + " ".join(q["says"] for q in card["answer"]) + "\u201d"]
        if card["also"]:
            out.append(card["also"]["label"] + " \u201c" + card["also"]["says"] + "\u201d")
        out += [card["over"] + " " + " ".join(f"Page {q['page']}: {q['label']} \u201c{q['says'].rstrip(';,')}\u201d." for q in card["rows"])]
        out += [f"{card['next']['year']}: {card['next']['label']} \u201c{card['next']['says'].rstrip(',')}\u201d. {card['next']['source']}"]
    elif card["kind"] == "states":
        out += [f"{2 * len(card['states'])} bars on one scale. " + " ".join(f"{s['state']}: " + ", ".join(f"{b['number']} to {b['party']}" for b in s["bars"]) + f". {' '.join(s['runs'])}." for s in card["states"])]
    elif card["kind"] == "access":
        a, b, r = card["papers"]
        out += [f"{q['name']}, {' '.join(q['label'])}: \u201c{q['says'].rstrip(',')}\u201d" for q in (a, b)] + [f"{card['count']['said']} {', '.join(card['count']['days'])}. Three marks.", f"{r['name']} {' '.join(r['label'])}: \u201c{r['says']}\u201d"]
    elif card["kind"] == "dozen":
        out += [" ".join(card["who"]), card["where"] + ": " + "; ".join(f"{w}: number{'s' if card['count'][k] > 1 else ''} {', '.join(str(n) for n, v in card['kinds'].items() if v == k)}" for k, w in card["keys"]) + ".",
                card["most"]["label"] + f" \u201c{card['most']['says']}\u201d", " ".join(f"Number {q['n']}. {card['heads'][0]}: \u201c{q['says']}\u201d {card['heads'][1]}: {' '.join(q['now'])}. {q['sub']}." for q in card["now"])] + ([card["left"]["label"] + f" \u201c{card['left']['says']}\u201d"] if "left" in card else [])
    elif card["kind"] == "form":
        out += [card["number"] + " " + " ".join(card["what"]), card["by"]] + [f"{card['heads'][0]} \u201c{q['ask']['says']}\u201d {card['heads'][1]} \u201c{q['answer']['says']}\u201d" for q in card["form"]] + [card["head"]["label"] + ". " + card["head"]["about"] + f": {card['head']['words']}"]
    elif card["kind"] == "world":
        out += [card["day"] + f": \u201c{card['first']['says']}\u201d"] + [f"{q['label']}. {q['about']}: {q['words']}" for q in card["voices"]] + [f"{card['last']['label']}. {card['last']['about']}: \u201c{card['last']['says']}\u201d"]
    elif card["kind"] == "newhouse":
        out += [f"{card['groups'][0]['name']}: {card['groups'][0]['big']}. " + " ".join(f"{q['head']}, {' '.join(q['under'])}." for q in card["parts"]) + f" {card['groups'][1]['name']}: {card['groups'][1]['big']}, {card['empty']}."] + ([f"{card['label']}. {card['beneath']}: " + "; ".join(q["says"] for q in card["cuts"]) + "."] if card["cuts"] else [])
    elif card["kind"] == "roll":
        out += [" ".join(card["said"])] + [f"{s['state']}: " + "; ".join(f"district {q['district']}, {q['name']}, {q['dollars']}" for q in s["rows"]) + "." for s in card["states"]] + [f"{card['key'][0]['words']} (light squares), {card['key'][1]['words']} (dark squares)."]
    elif card["kind"] == "twice":
        out += [card["when"]] + [f"{'A robot with a mask and a sack' if q['does'] == 'loot' else 'The same robot, still with its mask, holds a magnifying glass over the papers'}. {q['head']}: {card['name']}. " + " ".join(s.lstrip("*") for s in q["says"]) for q in card["two"]]
        out += [card["wrote"], card["quote_head"] + " " + " ".join(card["quote"]), f"{card['print']['head']} \u201c{card['print']['says']}\u201d", " ".join([card["open"], *card["open_says"]])]
    elif card["kind"] == "ledger":
        out += [f"{a}: {b}." for a, b in card["rows"]] + [card["cut"]["caption"] + ": “" + card["cut"]["reads"] + "”"]
    elif card["kind"] == "papers":
        if card.get("number"):
            out.insert(0, card["number"])
        out += [(b["big"] or b["label"]) + ("" if b["bare"] else " " if (b["big"] or b["label"]).endswith((".", ":")) else ": ") + (b["under"] + " " if b["under"] else "") + "; ".join(f"{usd}, {day}" if not re.search(r"\d$", day) else f"{usd} on {day}" if day[:3] != "by " else f"{usd} {day}" for usd, day in b["gifts"]) + ("." if b["gifts"] else "") + (" " + b["total"] if b["total"] else "") + " ".join((q["who"] + ": " if q["who"] else "") + f"“{q['says']}”" + (f" ({q['source']})" if q["source"] else "") for q in b["cuts"]) + "".join(" " + x for x in b["then"]) for b in card["blocks"]]
        if card.get("years"):
            q = card["years"]
            out.insert(1, f"{len(q['bars'])} bars on one scale, one a year from {q['bars'][0][0]} to {q['bars'][-1][0]}. {q['said']}: {q['number']}. {q['same']}: " + ", ".join(f"{y} ${u / 10**6:.0f} million" for y, u in q["bars"][:-1]) + ".")
        if card.get("both_bars"):
            q = card["both_bars"]
            out.insert(1, f"Two bars of one length. {q['heads'][0]}: {q['names'][0]}. {q['names'][1]}, in color. {' '.join(q['said'])} {q['heads'][1]}: {' '.join(q['inside'])} One full bar.")
        if card.get("two"):
            out.insert(1, ", ".join(f"{q['before']} {q['number']} {q['after']}" for q in card["two"]) + ".")
        if card.get("twins"):
            q = card["twins"]
            out.append(f"{q['label']}: “{q['lead']['says']}”. " + ". ".join(f"{' '.join(s['said'])}: “{s['says']}”" for s in q["two"]) + f". The same {q['digits']} digits, each joined with its twin by a line. The point of the first number has no twin and falls between them.")
        if card.get("unnamed"):
            q = card["unnamed"]
            out += [q["head"] + ":"] + [f"{n}: {s}. {' '.join(w)}" for n, s, w in zip(q["names"], q["sums"], q["said"])] + [f"One full block for {q['names'][0]} and {q['names'][1].split()[0]} empty squares for the {q['names'][1].split()[1].strip(',')}, on one scale of dollars."]
        if card.get("squares"):
            out.append(f"{card['squares']['said']}: {card['squares']['all']} squares, {card['squares']['filled']} of them filled.")
        if card.get("share"):
            out.insert(1, f"A bar of the whole bill by its words, {100 * card['share']['part'] / card['share']['whole']:.0f}% of it in color: {card['share']['said'][0]}. The rest: {card['share']['said'][1]}.")
        if card.get("route"):
            out.insert(1, "The way of the order: " + ", then ".join(f"{s['place']}, {s['who']}" + (f", {s['sum']}" if s["sum"] else "") for s in card["route"]["stops"]) + f", and at the end {card['route']['end']}.")
        if card.get("found"):
            out.append(card["found"]["said"] + ": " + "; ".join(f"{i}, {r['what']}: {r['where']}" for i, r in enumerate(card["found"]["rows"], 1)) + ".")
        if card.get("counts"):
            out += [f"{a}: {n}." for a, n in card["counts"]]
        if card.get("tally"):
            out.append(" ".join(card["tally"]["said"]) + ": " + ", ".join(f"{n} in {w}" for n, w in zip(card["tally"]["numbers"], card["tally"]["of"])) + ".")
    elif card["kind"] == "days":
        out += [f"Ten equal squares, all filled, with the years {card['years'][0]} to {card['years'][-1]}.", card["line"]]
    elif card["kind"] == "blacked":
        out += [f"{b['number']} in {b['year']}, {b['said']}." for b in card["bars"]] + ["Two bars on one scale, the redacted part of each in black.", card["cut"]["caption"] + ": “" + card["cut"]["reads"] + "”"]
    elif card["kind"] == "purse":
        out += [f"{q['name']}: {q['number']}, {q['said']}." for q in card["sums"]] + [card["cut"]["caption"] + ": “" + card["cut"]["reads"] + "”", " ".join(card["note"])]
    elif card["kind"] == "seats":
        out += [f"{len(card['seats'])} figures in a row, two of them in the accent color, one black, the others pale. " + " ".join(f"{s['name']}, {s['said']}." for s in card["seats"] if s)] + [f"{q['caption']}: “{q['says']}”" for q in card["cuts"]] + [card["note"]]
    elif card["kind"] == "few":
        out += [f"{card['total']} {card['of']}. {card['few']} {card['do']} {card['then']}", *(f"{r['when']}, {r['who']}, {r['usd']}." for r in card["rows"]), card["cut"]["caption"] + ": “" + card["cut"]["reads"] + "”"]
    elif card["kind"] == "votes":
        out += [f"{v['number']}. {v['said']}, {v['day']}." for v in card["votes"]] + [card["cut"]["caption"] + ": “" + card["cut"]["reads"] + "”"] + ([" ".join(card["small"]["label"]) + ": “" + card["small"]["says"] + "”"] if card["small"] else [])
    elif card["kind"] == "halves":
        out += [f"{h['section']}: {h['does']}{', ' + h['more'] if h['more'] else ''}. " + " ".join((f"Page {q['page']}: " if not card["apart"] else "") + f"“{q['says']}”" for q in h["cuts"]) for h in card["halves"]] + ([card["accent"]] if card["accent"] else [])
    elif card["kind"] == "pipe":
        out += ["A pipe with " + str(len(card["stations"])) + " stations: " + ". ".join(f"{s['name']}: {s['number']}, {s['more']}" for s in card["stations"]) + ".", card["cut"]["caption"]]
    else:
        say = lambda s: ": ".join((s["when"], " ".join(x for x in (s["number"], s["words"]) if x))) + (f" ({s['who']})" if s["who"] else "")
        out += ["A walk of steps. " + ". ".join(say(s) for s in card["steps"][:-1]) + ". A person stands on the last of them.", "In front of the person a trapdoor hangs open. " + say(card["steps"][-1]) + "."]
        if "cut" in card:
            out += [card["cut"]["caption"] + ": “" + card["cut"]["reads"] + "”"]
    return "\n".join([*out, *card["foot"]]) + "\n"


def sheet(pen, x, y, w, color):
    """A little page with a folded corner and three lines of text."""
    h, c = w * 1.3, w * .28
    pen.polygon([(x, y), (x + w - c, y), (x + w, y + c), (x + w, y + h), (x, y + h)], fill=color)
    for i in range(3):
        top = y + h * (.42 + i * .17)
        pen.rectangle((x + w * .2, top, x + w * (.8 if i < 2 else .58), top + w * .055), fill=STYLE["paper"])


def person(pen, x, floor, h, color=STYLE["ink"]):
    r, w = h * .13, h * .17
    pen.ellipse((x - r, floor - h, x + r, floor - h + 2 * r), fill=color)
    pen.rounded_rectangle((x - w, floor - h * .70, x + w, floor - h * .30), radius=w * .8, fill=color)
    for s in (-1, 1):
        pen.rounded_rectangle((x + s * w * .52 - w * .42, floor - h * .42, x + s * w * .52 + w * .42, floor), radius=w * .3, fill=color)
    return [round(x - w), round(floor - h), round(x + w), floor]


def cut_of(cut, data):
    """The marked cut, whole or in its pieces, all pieces at one scale: the page's pixels and the box of each on the card, counted from the first one's corner."""
    if not cut["rows"]:
        im = marked(data, cut["marks"], SPAN - 8, cut.get("tall", 500))
        return [(im, [0, 0, im.width + 7, im.height + 7])]
    whole, out, y, side, air, gap = marked(data, cut["marks"], *Image.open(BytesIO(data)).size), [], 0, 34, 20, 26
    k = min(1, (SPAN - 8 - 2 * side) / max(r[2] - r[0] for r in cut["rows"]))
    for r in cut["rows"]:
        piece = whole.crop(r)
        piece = piece.resize((round(piece.width * k), round(piece.height * k)), Image.Resampling.LANCZOS)
        im = Image.new("RGB", (piece.width + 2 * side, piece.height + 2 * air), whole.getpixel((0, 0)))           # the page's own paper
        im.paste(piece, (side, air))
        out.append((im, [0, y, im.width + 7, y + im.height + 7]))
        y += im.height + 8 + gap
    return out


def on_color(data, marks, ground):
    """The picture's own dots. Under the marked words its colored ground turns into the color of a mark, the letters stay dark."""
    im = Image.open(BytesIO(data)).convert("RGB")
    under = Image.merge("RGB", [ch.point([min(255, round(v * tint / g)) for v in range(256)]) for ch, tint, g in zip(im.split(), TINT, ground)])
    for box in marks:
        im.paste(under.crop(box), tuple(box[:2]))
    return im


def band(image, x0, a, x1, b, h, color, ways=1):
    """A band as thick as its money from (x0, a) to (x1, b), both its upper edges, drawn at twice the size so that its edges are smooth."""
    lo, hi, n = int(min(a, b)) - 2, int(max(a, b) + h) + 3, 60
    layer = Image.new("L", (2 * (x1 - x0), 2 * (hi - lo)), 0)
    curve = [(k / n, (3 * (k / n) ** 2 - 2 * (k / n) ** 3)) for k in range(n + 1)]
    upper = [(2 * (x1 - x0) * s, 2 * (a + (b - a) * v - lo)) for s, v in curve]
    ImageDraw.Draw(layer).polygon(upper + [(x, y + 2 * h) for x, y in reversed(upper)], fill=255)
    layer = layer.resize((x1 - x0, hi - lo), Image.LANCZOS)
    image.paste(Image.new("RGB", layer.size, color), (x0, lo), layer)


def draw(card, fonts, pictures):
    font = _fonts(Path(fonts))
    sans, serif = lambda px, weight="regular": font("sans", px, STYLE[weight]), lambda px: font("serif", px, STYLE["display_weight"])
    HIGH = card.get("high", SIZE)
    image, lines, marks = Image.new("RGB", (SIZE, HIGH), STYLE["paper"]), [], []
    pen = ImageDraw.Draw(image)

    def put(words, face, left, top, color="ink", width=SPAN, limit=1):
        t = _Text(words, face, width, "text", limit)
        t.paint(pen, lines, left, top, color)
        return top + t.height

    y, size = 125, card.get("title_size", 140)
    while size > 130 and any(sans(size, "bold").getlength(x) > SPAN - 4 for x in card["title"]):      # a title a few letters too long gets a slightly smaller letter
        size -= 1
    if card["kind"] == "papers" and card.get("number"):
        large = next(n for n in range(330, 200, -2) if serif(n).getlength(card["number"]) <= SPAN - 8)
        y = put(card["number"], serif(large), MARGIN, y - 10, "emphasis") + 56
        size = min(size, 112)
    for line in card["title"]:
        y = put(line, sans(size, "bold"), MARGIN, y) + 34
    if card["under"]:
        under = next((n for n in range(104, card.get("under_low", 95), -1) if sans(n).getlength(card["under"]) <= SPAN - 4), 96)
        y = put(card["under"], sans(under), MARGIN, y + 14, "body")
    top = y
    y = HIGH - 115
    for line in reversed(card["foot"]):
        t = _Text(line, sans(card.get("foot_size", 72)), SPAN, "foot")
        y -= t.height
        t.paint(pen, lines, MARGIN, y, "body")
        y -= 26
    low = y - 60
    for words in reversed(card.get("after", [])):                                              # what the cut leaves out: a label like the cut's own, and plain words
        t = _Text(words, sans(80, "bold") if words.endswith(":") else sans(92), SPAN, "after the cut")
        low -= t.height
        t.paint(pen, lines, MARGIN, low, "ink")
        low -= 26 if not words.endswith(":") else 60
    if card.get("small"):                                                                       # a second cut, small, its label beside it
        q = card["small"]
        im = marked(pictures[q["cut"] + ".png"], q["marks"], 1180, 400)
        low -= im.height + 40
        pen.rectangle((MARGIN, low, MARGIN + im.width + 55, low + im.height + 39), fill=STYLE["line"])
        pen.rectangle((MARGIN + 4, low + 4, MARGIN + im.width + 51, low + im.height + 35), fill="white")
        image.paste(im, (MARGIN + 28, low + 20))
        marks.append(dict(name=q["cut"], box=[MARGIN, low, MARGIN + im.width + 55, low + im.height + 39]))
        y = low + 8
        for k, words in enumerate(q["label"]):
            y = put(words, sans(76, "bold" if k == 0 else "regular"), MARGIN + im.width + 116, y, "ink" if k == 0 else "body", SPAN - im.width - 116, 3) + 14
        low -= 80
    if "cut" in card:                                                                          # the page's own pixels, a thin line around them, the label over them
        pieces = cut_of(card["cut"], pictures["CUT.png"])
        y = low - pieces[-1][1][3] if card["foot"] or card.get("after") or card.get("small") else HIGH - 116 - pieces[-1][1][3]
        for im, (l, a, r, b) in pieces:
            pen.rectangle((MARGIN + l, y + a, MARGIN + r, y + b), fill=STYLE["line"])
            image.paste(im, (MARGIN + l + 4, y + a + 4))
            marks.append(dict(name="the cut", box=[MARGIN + l, y + a, MARGIN + r, y + b]))
        cap = _Text(card["cut"]["caption"], sans(80, "bold"), SPAN, "caption", 2)
        cap.paint(pen, lines, MARGIN, y - 40 - cap.height, "ink")
        low = y - 40 - cap.height
    if card["kind"] == "fields":
        step, w, wide = 126, 82, 1260
        field = low - (9 * step + round(w * 1.3))
        for j, s in enumerate(card["sides"]):
            x = MARGIN + j * (SPAN - wide)
            said = _Text(s["said"], sans(86), wide, "count")
            said.paint(pen, lines, x, field - 56 - said.height, "body")
            big = _Text(str(s["n"]), serif(400), wide, "share", figures=True)
            base = field - 56 - said.height - 44 - big.height
            big.paint(pen, lines, x, base, WORD[s["tone"]])
            of = _Text("in 100", sans(124, "bold"), wide - big.width - 44, "of a hundred")
            of.paint(pen, lines, x + big.width + 44, base + big.first_baseline - of.first_baseline, WORD[s["tone"]])
            name = _Text(s["name"], sans(100, "bold"), wide, "name", 2)
            if base - 46 - name.height < top + 60:
                raise _DoesNotFit("the title and the names touch")
            name.paint(pen, lines, x, base - 46 - name.height, "ink")
            for k in range(100):
                sheet(pen, x + k % 10 * step, field + k // 10 * step, w, BAR[s["tone"]] if k < s["n"] else PALE)
            marks.append(dict(name=s["name"], box=[x, field, x + 9 * step + w, field + 9 * step + round(w * 1.3)], step=step, sheet=w, n=s["n"], tone=s["tone"]))
    elif card["kind"] == "switches":
        gutter, tall = 470, 124

        def row(r, y, paint):
            """One measure from y down. Gives back where it ends."""
            x = MARGIN + gutter
            name = _Text(r["name"], sans(116, "bold"), SPAN - gutter - 330, "a measure")
            kind = _Text(r["kind"], sans(60), SPAN - gutter - 330 - name.width - 40, "where it stands")
            names = _Text(", ".join(r["names"]), sans(74), SPAN - gutter, "names", 2)
            under = y + max(name.height, 140) + 14
            if paint:
                _Text(str(r["number"]), serif(470), gutter, "number", figures=True).paint(pen, lines, MARGIN, y, "emphasis")
                name.paint(pen, lines, x, y, "ink")
                kind.paint(pen, lines, x + name.width + 40, y + name.first_baseline - kind.first_baseline, "body")
                names.paint(pen, lines, x, under, "body")
                left, up = MARGIN + SPAN - 270, y + 4                                         # the switch, turned off
                pen.rounded_rectangle((left, up, left + 269, up + 135), radius=68, fill=STYLE["accent"])
                pen.ellipse((left + 14, up + 14, left + 121, up + 121), fill=STYLE["paper"])
                marks.append(dict(name="a switch", box=[left, up, left + 269, up + 135]))
            over = _Text(r["over"], sans(62, "medium"), SPAN - gutter, "words over the cut")
            if paint:
                over.paint(pen, lines, x, under + names.height + 30, "ink")
            a = under + names.height + 30 + over.height + 16
            for q in r["cuts"]:
                data = pictures[q["cut"] + ".png"]
                im = marked(data, q["marks"], *Image.open(BytesIO(data)).size)
                if q["pieces"]:                                                             # one box around the lines asked for: the page's own lines, without what stands beside them
                    im = im.crop((min(b[0] for b in q["pieces"]), min(b[1] for b in q["pieces"]), max(b[2] for b in q["pieces"]), max(b[3] for b in q["pieces"])))
                k = min((SPAN - gutter - 8 - 48) / im.width, tall / (q["marks"][0][3] - q["marks"][0][1]))
                w, h = round(im.width * k), round(im.height * k)
                if paint:
                    pen.rectangle((x, a, x + w + 55, a + h + 59), fill=STYLE["line"])
                    pen.rectangle((x + 4, a + 4, x + w + 51, a + h + 55), fill="white")
                    image.paste(im.resize((w, h), Image.Resampling.LANCZOS), (x + 28, a + 30))
                    marks.append(dict(name=q["cut"], box=[x, a, x + w + 55, a + h + 59]))
                a += h + 60 + 22
            return max(a - 22, y + 400)
        tops = top + 70
        high = [row(r, 0, False) for r in card["rows"]]
        gap = (low - tops - sum(high)) / len(high)
        if gap < 70:
            raise _DoesNotFit("the rows are too full")
        y = tops
        for i, (r, h) in enumerate(zip(card["rows"], high)):
            if i:
                pen.rectangle((MARGIN, round(y - gap / 2) - 2, MARGIN + SPAN - 1, round(y - gap / 2) + 1), fill=STYLE["line"])
            row(r, round(y), True)
            y += h + gap
    elif card["kind"] == "pairs":
        y, tones = top + 70, ("emphasis", "ink")
        blocks = [[_Text(d["day"], sans(104, "bold"), SPAN // 2, "a day"), _Text(d["who"], sans(70), SPAN // 2, "a paper")] for d in card["days"]]
        for i, (d, w) in enumerate(blocks):
            x = MARGIN if i == 0 else MARGIN + SPAN - max(d.width, w.width)
            d.paint(pen, lines, x, y, tones[i])
            w.paint(pen, lines, x, y + d.height + 26, "body")
        a, b, h = MARGIN + max(q.width for q in blocks[0]) + 70, MARGIN + SPAN - max(q.width for q in blocks[1]) - 70, y + 118
        word = _Text(card["between"], sans(78, "medium"), b - a, "the time between")
        if b - a < word.width + 120:
            raise _DoesNotFit("no room for the arrow")
        word.paint(pen, lines, (a + b - word.width) // 2, h - 30 - word.height, "ink")
        pen.rectangle((a, h - 5, b - 40, h + 5), fill=STYLE["ink"])
        pen.polygon([(b - 48, h - 34), (b, h), (b - 48, h + 34)], fill=STYLE["ink"])
        marks.extend([dict(name="the arrow", box=[a, h - 5, b - 49, h + 5]), dict(name="the arrow's head", box=[b - 48, h - 34, b, h + 34])])
        y += blocks[0][0].height + 26 + blocks[0][1].height
        side, tall, strip = 430, (122, 94), 178                                        # the web page's cut has more paper around its letters: both papers in letters of one size

        def row(r, y):
            _Text(r["word"], sans(112, "bold"), SPAN, "a row").paint(pen, lines, MARGIN, y, "ink")
            y += 112 + 44
            for i, q in enumerate(r["two"]):
                day = _Text(card["days"][i]["day"], sans(76, "bold"), side - 40, "a day beside its words")
                day.paint(pen, lines, MARGIN, y + (strip - day.height) // 2, tones[i])
                x = MARGIN + side
                if q["cut"]:
                    data = pictures[q["cut"] + ".png"]
                    im = marked(data, q["marks"], *Image.open(BytesIO(data)).size)
                    im = im.crop(tuple(q["pieces"][0])) if q["pieces"] else im
                    k = tall[i] / im.height
                    im = im.resize((round(im.width * k), tall[i]), Image.Resampling.LANCZOS)
                    if x + im.width + 64 > MARGIN + SPAN:
                        raise _DoesNotFit("a cut is too long")
                    pen.rectangle((x, y, x + im.width + 63, y + strip - 1), fill=STYLE["line"])
                    pen.rectangle((x + 4, y + 4, x + im.width + 59, y + strip - 5), fill="white")
                    image.paste(im, (x + 32, y + (strip - tall[i]) // 2))
                    marks.append(dict(name=q["cut"], box=[x, y, x + im.width + 63, y + strip - 1]))
                else:
                    none = _Text(q["says"], sans(76), SPAN - side, "nothing there")
                    none.paint(pen, lines, x + 32, y + (strip - none.height) // 2, "muted")
                y += strip + 22
            return y - 22
        high = 112 + 44 + 2 * strip + 22
        gap = (low - y - 3 * high) / 3
        if gap < 90:
            raise _DoesNotFit("the rows are too full")
        for r in card["rows"]:
            pen.rectangle((MARGIN, round(y + gap / 2) - 2, MARGIN + SPAN - 1, round(y + gap / 2) + 1), fill=STYLE["line"])
            y = row(r, round(y + gap))
    elif card["kind"] == "pages":
        a, b = card["groups"]
        step = (SPAN + 48) / card["row"]
        w = round(step - 48)
        down, many = round(w * 1.3) + 48, -(-a["whole"] // card["row"])

        def field(g, x, y):
            for k in range(g["whole"]):
                sheet(pen, x + round(k % card["row"] * step), y + k // card["row"] * down, w, STYLE["accent"] if k < g["part"] else PALE)
            marks.append(dict(name=g["name"] or "the count", box=[x, y, x + round((min(card["row"], g["whole"]) - 1) * step) + w, y + (-(-g["whole"] // card["row"]) - 1) * down + round(w * 1.3)], step=step, down=down, row=card["row"], sheet=w, part=g["part"], whole=g["whole"]))
        big = _Text(f"{a['part']} of {a['whole']}", serif(500), SPAN, "the count", figures=True)
        said = _Text(" ".join(a["said"]), sans(132, "bold"), SPAN, "what they are")
        small = _Text(f"{b['part']} of {b['whole']}", serif(200), SPAN, "the second count", figures=True)
        name = _Text(b["name"], sans(92, "bold"), SPAN, "its name")
        fields = [many * down - 48, round(w * 1.3)]
        gap = (low - top - big.height - 60 - said.height - 80 - fields[0] - name.height - 44 - max(small.height, fields[1])) / 3
        if gap < 90:
            raise _DoesNotFit(f"the counts are too full by {round(270 - 3 * gap)}")
        y = round(top + gap * .8)
        big.paint(pen, lines, MARGIN, y, "emphasis")
        said.paint(pen, lines, MARGIN, y + big.height + 60, "ink")
        y += big.height + 60 + said.height + 80
        field(a, MARGIN, y)
        y = round(y + fields[0] + gap)
        pen.rectangle((MARGIN, round(y - gap / 2) - 2, MARGIN + SPAN - 1, round(y - gap / 2) + 1), fill=STYLE["line"])
        name.paint(pen, lines, MARGIN, y, "ink")
        y += name.height + 44
        left = MARGIN + SPAN + 48 - round(b["whole"] * step)
        if small.width + 60 > left - MARGIN:
            raise _DoesNotFit("the second count and its pages touch")
        small.paint(pen, lines, MARGIN, y + fields[1] - 20 - small.first_baseline, "emphasis")
        field(b, left, y)
        y = round(y + fields[1] + gap * .6)
        pen.rectangle((MARGIN, y - 2, MARGIN + SPAN - 1, y + 1), fill=STYLE["line"])
    elif card["kind"] == "lines":
        left, right, floor, roof = MARGIN + 96, 2130, low - 150, top + 130
        highest = max(v for q in card["lines"] for v in q["values"])
        step, unit = (right - left) / (len(card["years"]) - 1), (floor - roof) / highest
        at = lambda i, v: (left + i * step, floor - v * unit)
        for v in card["grid"]:                                                                # the scale, light
            y = round(at(0, v)[1])
            pen.rectangle((MARGIN, y - 2, right + 40, y + 1), fill=STYLE["line"])
            n = _Text(f"{v:,}", sans(64), 300, "the scale")
            n.paint(pen, lines, MARGIN, y - 18 - n.height, "muted")
        pen.rectangle((MARGIN, floor - 2, right + 40, floor + 3), fill=STYLE["ink"])
        for i, year in enumerate(card["years"]):
            bold = year in (card["mark"], card["years"][-1])
            n = _Text(str(year), sans(76, "bold" if bold else "regular"), 300, "a year", figures=True)
            n.paint(pen, lines, round(at(i, 0)[0] - n.width / 2), floor + 46, "ink" if bold else "body")
        m = card["years"].index(card["mark"])
        x = round(at(m, 0)[0])
        for q in card["lines"]:                                                               # drawn four times as fine and brought down, so that a slope has no steps
            layer = Image.new("L", (4 * (right - left + 80), 4 * (floor - roof + 80)), 0)
            fine = ImageDraw.Draw(layer)
            dots = [(4 * (a - left + 40), 4 * (b - roof + 40)) for a, b in (at(i, v) for i, v in enumerate(q["values"]))]
            fine.line(dots, fill=255, width=4 * 26, joint="curve")
            for k, (a, b) in enumerate(dots):
                r = 4 * (34 if k in (m, len(dots) - 1) else 13)
                fine.ellipse((a - r, b - r, a + r, b + r), fill=255)
            image.paste(BAR[q["tone"]], (left - 40, roof - 40), layer.resize((right - left + 80, floor - roof + 80), Image.Resampling.LANCZOS))
            marks.append(dict(name="the line " + q["name"], box=[left - 40, round(min(b for _, b in (at(i, v) for i, v in enumerate(q["values"])))) - 13, right + 34, floor + 34], points=[[round(a, 2), round(b, 2)] for a, b in (at(i, v) for i, v in enumerate(q["values"]))]))
        first, second = sorted(card["lines"], key=lambda q: -q["values"][m])                       # the marked year: the higher number over its line, the lower one between the two
        for q, over in ((first, True), (second, False)):
            n = _Text(f"{q['values'][m]:,}", serif(230), 500, "the marked year", figures=True)
            y = round(at(m, q["values"][m])[1])
            n.paint(pen, lines, x - n.width // 2, y - (92 if over else 62) - n.height, WORD[q["tone"]])
        for q in card["lines"]:                                                               # the last number and the name beside the end of the line
            n, name = _Text(f"{q['values'][-1]:,}", serif(330), 700, "the last number", figures=True), _Text(q["name"], sans(150, "bold"), 700, "a name")
            y, x1 = round(at(0, q["values"][-1])[1]), right + 90
            if q["values"][-1] == highest:
                n.paint(pen, lines, x1, y - 60, WORD[q["tone"]])
                name.paint(pen, lines, x1, y - 60 + n.height + 52, WORD[q["tone"]])
            else:
                n.paint(pen, lines, x1, floor - n.height + 6, WORD[q["tone"]])
                name.paint(pen, lines, x1, floor - n.height + 6 - 52 - name.height, WORD[q["tone"]])
    elif card["kind"] == "clients":
        y = low - 54
        for words in reversed(card["turn"]):                                                  # the line in the accent, right over the cut and its label
            q = _Text(words, sans(132, "bold"), SPAN, "the line over the cut")
            y -= q.height
            q.paint(pen, lines, MARGIN, y, "emphasis")
            y -= 34
        names, also = [_Text(n, sans(180, "bold"), SPAN, "a client") for n in card["names"]], [_Text(card["also"][0], sans(112, "bold"), SPAN, "also"), _Text(card["also"][1], sans(84), SPAN, "also, in full", 2)]
        under = sum(q.height for q in also) + 28
        step = min((y - 110 - under - 80 - top - 60) // len(names), 300)                          # one step from line to line, whatever letters a name has
        if step < 230:
            raise _DoesNotFit(f"the names have no room, {step} a line")
        for i, n in enumerate(names):
            a = top + 60 + i * step
            pen.rectangle((MARGIN, a - 2, MARGIN + SPAN - 1, a + 1), fill=STYLE["line"])                  # a light line over every name, as in a list
            n.paint(pen, lines, MARGIN, a + round(step * .5 + 66) - n.first_baseline, "ink")
        a = top + 60 + len(names) * step
        pen.rectangle((MARGIN, a - 2, MARGIN + SPAN - 1, a + 1), fill=STYLE["line"])
        a += 60
        for q, tone in zip(also, ("ink", "body")):
            q.paint(pen, lines, MARGIN, a, tone)
            a += q.height + 28
    elif card["kind"] == "squares":
        a, b = card["shares"]
        full, step = int(Decimal(a["drawn"])), min(196, (low - top - 100) // 10)
        w = step - 26
        y0 = top + 70
        box = lambda k: (MARGIN + k % 10 * step, y0 + k // 10 * step)
        half = card["row"] * 10 - 1                                                            # the half square stands at the right edge, beside its words
        need(full <= half, "the shares lie over each other")
        for k in range(100):
            x, y = box(k)
            pen.rectangle((x, y, x + w - 1, y + w - 1), fill=STYLE["accent"] if k < full else PALE)
        x, y = box(half)
        pen.rectangle((x + w // 2, y, x + w - 1, y + w - 1), fill=STYLE["ink"])
        edge = MARGIN + 9 * step + w
        marks.append(dict(name="the squares", box=[MARGIN, y0, edge, y0 + 9 * step + w], step=step, square=w, full=full, half=half))
        left, room = edge + 90, MARGIN + SPAN - edge - 90

        def words(s, sizes, y, tone):
            for i, q in enumerate(s["said"]):
                big = _Text(q, serif(sizes[i]), room, "a share", figures=True)
                big.paint(pen, lines, left, y, tone)
                y += big.height + 34
            name = _Text(s["name"], sans(92, "bold"), room, "its name", 3)
            name.paint(pen, lines, left, y + 14, "ink" if tone == "ink" else tone)
            return y + 14 + name.height
        end = words(a, [330], y0, "emphasis")
        first = _Text(b["said"][0], serif(168), room, "a share", figures=True)
        at = y + w // 2 - first.height // 2                                                      # the first line of its words stands at the height of the half square
        if at < end + 80:
            raise _DoesNotFit("the two shares touch")
        pen.rectangle((edge + 14, y + w // 2 - 4, left - 24, y + w // 2 + 3), fill=STYLE["ink"])
        marks.append(dict(name="the way to its words", box=[edge + 14, y + w // 2 - 4, left - 24, y + w // 2 + 3]))
        if words(b, [168, 168], at, "ink") > y0 + 9 * step + w:
            raise _DoesNotFit("the second share runs out of the field")
    elif card["kind"] == "bars":
        blocks = [(_Text(b["name"], sans(124, "bold"), SPAN, "a name"), _Text(b["number"], serif(360), SPAN, "a sum", figures=True)) for b in card["bars"]]
        high = 190
        tall = [n.height + 44 + v.height + 52 + high for n, v in blocks]
        gap = (low - top - sum(tall)) / 3
        if gap < 90:
            raise _DoesNotFit(f"the bars are too full by {round(270 - 3 * gap)}")
        y = top + gap
        for b, (n, v), h in zip(card["bars"], blocks, tall):
            n.paint(pen, lines, MARGIN, round(y), WORD[b["tone"]])
            v.paint(pen, lines, MARGIN, round(y) + n.height + 44, WORD[b["tone"]])
            a = round(y) + n.height + 44 + v.height + 52
            wide = max(1, round(SPAN * b["usd"] / card["bars"][0]["usd"]))
            pen.rectangle((MARGIN, a, MARGIN + wide - 1, a + high - 1), fill=BAR[b["tone"]])
            marks.append(dict(name="the bar of " + b["name"], box=[MARGIN, a, MARGIN + wide - 1, a + high - 1]))
            y += h + gap
    elif card["kind"] == "months":
        px = 420
        while serif(px).getlength(card["big"]) > SPAN - 30:
            px -= 4
        big = _Text(card["big"], serif(px), SPAN, "the large line", figures=True)
        big.paint(pen, lines, MARGIN, top + 34, "emphasis")
        years, y0 = len(card["tones"]) // 12, top + 34 + big.height + 110
        step = min((low - y0) // years, 116)
        if step < 96:
            raise _DoesNotFit(f"the squares get too small, {step}")
        w, x0 = step - 24, MARGIN + 230
        for i, tone in enumerate(card["tones"]):
            x, y = x0 + i % 12 * step, y0 + i // 12 * step
            pen.rectangle((x, y, x + w - 1, y + w - 1), fill=PALE if tone == "pale" else BAR[tone])
        for r in range(years):
            now = "accent" in card["tones"][12 * r:12 * r + 12]
            n = _Text(str(card["first"] + r), sans(70, "bold" if now else "regular"), 220, "a year", figures=True)
            n.paint(pen, lines, MARGIN, y0 + r * step + (w - n.height) // 2, "emphasis" if now else "body")
        edge = x0 + 11 * step + w
        marks.append(dict(name="the months", box=[x0, y0, edge, y0 + (years - 1) * step + w], step=step, square=w))
        left, room = edge + 130, MARGIN + SPAN - edge - 130
        head, tail = card["beside"][0].split(" ", 1)
        size = 260
        while serif(size).getlength(head) > room - 20:
            size -= 2
        texts = [(_Text(head, serif(size), room, "the sum", figures=True), "ink", 30), (_Text(tail, sans(124, "bold"), room, "of what"), "ink", 110)] + [(_Text(x, sans(104), room, "the pace", 2), "body", 34) for x in card["beside"][1:]]
        y = y0 + ((years - 1) * step + w - sum(q.height + g for q, _, g in texts)) // 2
        for q, tone, g in texts:
            q.paint(pen, lines, left, y, tone)
            y += q.height + g
    elif card["kind"] == "score":
        def fit(words, px, width, field):
            while serif(px).getlength(words) > width - 30:
                px -= 4
            return _Text(words, serif(px), width, field, figures=True)
        big, row = fit(card["number"], 470, SPAN, "the sum"), fit(card["row"], 400, SPAN, "the second line")
        first = [(big, "ink", 54)] + [(_Text(x, sans(104, "bold"), SPAN, "what it is"), "ink", 24) for x in card["said"]] + [(_Text(card["part"], sans(104), SPAN, "a part of it"), "body", 0)]
        first[-2] = (first[-2][0], "ink", 52)
        second = [(row, "emphasis", 50), (_Text(card["row_said"], sans(104, "bold"), SPAN, "what goes on"), "emphasis", 0)]
        tall = [sum(q.height + g for q, _, g in b) for b in (first, second)]
        gap = (low - top - sum(tall)) // 2
        if gap < 110:
            raise _DoesNotFit(f"the two lines are too full by {220 - 2 * gap}")
        y = top
        for b, h in zip((first, second), tall):
            if b is second:
                pen.rectangle((MARGIN, y - gap // 2 - 2, MARGIN + SPAN - 1, y - gap // 2 + 1), fill=STYLE["line"])
            for q, tone, g in b:
                q.paint(pen, lines, MARGIN, y, tone)
                y += q.height + g
            y += gap
    elif card["kind"] == "columns":
        shares, n = [Decimal(s) for s in card["shares"]], len(card["shares"])
        names = [_Text(x, sans(80, "bold" if i == card["accent"] else "regular"), 300, "a month") for i, x in enumerate(card["names"])]
        floor, roof, step = low - 110 - max(q.height for q in names) - 34, top + 100, (SPAN + 62) // n
        w = step - 62
        if floor - roof < 700:
            raise _DoesNotFit(f"the columns are too low, {floor - roof}")
        unit = Decimal(floor - roof) / max(shares)
        for i, (s, q) in enumerate(zip(shares, names)):
            x, own = MARGIN + i * step, i == card["accent"]
            pen.rectangle((x, floor - round(s * unit), x + w - 1, floor - 1), fill=STYLE["accent"] if own else PALE)
            q.paint(pen, lines, round(x + w / 2 - q.width / 2), floor + 34, "emphasis" if own else "body")
            marks.append(dict(name="the column " + card["names"][i], box=[x, floor - round(s * unit), x + w - 1, floor - 1]))
        pen.rectangle((MARGIN, floor, MARGIN + n * step - 63, floor + 4), fill=STYLE["ink"])
        y = floor - round(Decimal(100) / n * unit)
        pen.rectangle((MARGIN, y - 2, MARGIN + n * step - 63, y + 2), fill=STYLE["muted"])
        q = _Text(card["even"], sans(80), 900, "the line")
        q.paint(pen, lines, MARGIN, y - 34 - q.height, "body")
        x = MARGIN + card["accent"] * step
        big = _Text(card["number"], serif(520), 1500, "the highest", figures=True)
        big.paint(pen, lines, x - 56 - big.width, roof - 4, "emphasis")
        marks.append(dict(name="the even share", box=[MARGIN, y - 2, MARGIN + n * step - 63, y + 2], points=[[MARGIN + k * step, y] for k in range(n)] + [[MARGIN + n * step - 63, y]]))
    elif card["kind"] == "millions":
        count, y0 = card["squares"], top + 60
        deep = (count + 9) // 10
        step = min(184, (low - y0 - 90) // deep)
        w = step - 26
        if step < 150:
            raise _DoesNotFit(f"the squares get too small, {step}")
        for k in range(count):
            x, y = MARGIN + k % 10 * step, y0 + k // 10 * step
            pen.rectangle((x, y, x + w - 1, y + w - 1), fill=PALE)
        edge = MARGIN + 9 * step + w                                                            # the known part stands at the right edge of the first row, beside its words
        s = round(w * card["part"] / 10**6)
        pen.rectangle((edge - s, y0, edge - 1, y0 + w - 1), fill=STYLE["accent"])
        left, room = edge + 96, MARGIN + SPAN - edge - 96
        pen.rectangle((edge + 12, y0 + w // 2 - 4, left - 22, y0 + w // 2 + 3), fill=STYLE["accent"])
        marks.append(dict(name="the squares", box=[MARGIN, y0, edge, y0 + (deep - 2) * step + w], step=step, square=w, count=count, part=s))
        marks.append(dict(name="the way to its words", box=[edge + 12, y0 + w // 2 - 4, left - 22, y0 + w // 2 + 3]))
        px = 420
        while serif(px).getlength(card["share"]) > room - 40:
            px -= 4
        big = _Text(card["share"], serif(px), room, "the share", figures=True)
        big.paint(pen, lines, left, y0, "emphasis")
        known = _Text(card["known"], sans(94, "bold"), room, "what is known", 3)
        known.paint(pen, lines, left, y0 + big.height + 50, "emphasis")
        head, rest = _Text("The rest", sans(94, "bold"), room, "the rest"), _Text(card["rest"], sans(94), room, "what is said of the rest", 4)
        y = max(y0 + big.height + 50 + known.height + 130, y0 + 4 * step - 60)
        head.paint(pen, lines, left, y, "ink")
        rest.paint(pen, lines, left, y + head.height + 34, "body")
        if y + head.height + 34 + rest.height > y0 + (deep - 1) * step + w:
            raise _DoesNotFit("the words run out of the field")
        one = _Text(card["one"], sans(72), SPAN, "what a square is")
        a = MARGIN + ((count - 1) % 10 + 1) * step + 20
        if a + one.width > edge:
            raise _DoesNotFit("no room beside the last square")
        one.paint(pen, lines, a, y0 + (deep - 1) * step + (w - one.height) // 2, "body")
        marks.append(dict(name="the last row", box=[MARGIN, y0 + (deep - 1) * step, a - 46, y0 + (deep - 1) * step + w]))
    elif card["kind"] == "heard":
        gap, n, k = 18, len(card["print"]["pieces"]), card["across"]
        wide, tall, deep = (SPAN - gap * (k - 1)) / k, 134, -(-n // k)
        field = deep * tall + (deep - 1) * gap
        air = low - top - (2 * (field + 124) + 4 + 100 + 116 + 230)
        if air < 200:
            raise _DoesNotFit(f"the two fields have no room, {air}")
        air = min(air, 420)
        y, printed = top + air // 5, Image.open(BytesIO(pictures[card["print"]["file"] + ".png"])).convert("RGB")
        for head, full in ((card["said"]["head"], True), (card["never"]["head"], False)):
            w = _Text(head, sans(108, "bold"), SPAN, "over a field")
            w.paint(pen, lines, MARGIN, y + 84 - w.first_baseline, "ink" if full else "emphasis")
            y += 124
            if full:
                for i, r in enumerate(card["print"]["pieces"]):
                    box = [round(MARGIN + i % k * (wide + gap)), y + i // k * (tall + gap)]
                    box += [round(box[0] + wide), box[1] + tall]
                    pen.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill="white", outline=STYLE["line"], width=4)
                    piece = printed.crop(r)
                    if piece.width > wide - 12 or piece.height > tall - 12:
                        raise _DoesNotFit("a piece is wider than its place")
                    at = (box[0] + (box[2] - box[0] - piece.width) // 2, box[1] + (tall - piece.height) // 2)
                    image.paste(piece, at)
                    marks.append(dict(name="said", box=box, at=[*at, at[0] + piece.width, at[1] + piece.height]))
            else:
                box = [MARGIN, y, MARGIN + SPAN, y + field]
                pen.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), outline=STYLE["accent"], width=8)
                marks.append(dict(name="never said", box=box))
            y += field + air // 5 + 30
        pen.rectangle((MARGIN, y, MARGIN + SPAN - 1, y + 3), fill=STYLE["line"])
        y += 4 + air // 8
        w = _Text(card["over"], sans(88, "bold"), SPAN, "over the sums")
        w.paint(pen, lines, MARGIN, y + 74 - w.first_baseline, "ink")
        y += 116
        size = next(n for n in range(212, 150, -2) if serif(n).getlength(card["less"]["number"]) <= round(SPAN * .47) - 10)
        for x, q, color in ((MARGIN, card["worth"], "ink"), (MARGIN + round(SPAN * .53), card["less"], "emphasis")):
            w = _Text(q["number"], serif(size), MARGIN + SPAN - x, "a sum", figures=True)
            w.paint(pen, lines, x - 4, y + 168 - w.first_baseline, color)
            w = _Text(q["said"], sans(80), MARGIN + SPAN - x, "under a sum")
            w.paint(pen, lines, x, y + 278 - w.first_baseline, "body")
    elif card["kind"] == "answers":
        whole = [("“" if not k else "") + s + ("”" if k == len(q["lines"]) - 1 else "") for q in card["answers"] for k, s in enumerate(q["lines"])]
        size = next(n for n in range(card["size"], 90, -1) if max(serif(n).getlength(s) for s in whole) <= SPAN - 24)
        step, block = round(size * 1.3), 0
        block = sum(120 + step * len(q["lines"]) for q in card["answers"])
        need_ = block + 60 + 4 + 116 + 190 + 170 + 120 + 84 * len(card["beneath"])
        air = low - top - need_
        if air < 120:
            raise _DoesNotFit(f"the answers have no room, {air}")
        air = min(air, 420)
        y = top + air // 4
        for q in card["answers"]:
            w = _Text(q["head"], sans(84, "bold"), SPAN, "day and minute")
            w.paint(pen, lines, MARGIN, y + 70 - w.first_baseline, "ink")
            y += 120
            for k, s in enumerate(q["lines"]):
                s, base = ("“" if not k else "") + s + ("”" if k == len(q["lines"]) - 1 else ""), y + round(size * .8)
                if q["mark"] in s:                                                             # the color under the words that count
                    a = MARGIN + round(serif(size).getlength(s[:s.index(q["mark"])]))
                    box = [a - 8, base - round(size * .84), a + round(serif(size).getlength(q["mark"])) + 8, base + round(size * .28)]
                    pen.rectangle(box, fill=TINT)
                    marks.append(dict(name="under the words", box=box))
                w = _Text(s, serif(size), SPAN, "an answer")
                w.paint(pen, lines, MARGIN, base - w.first_baseline, "ink")
                y += step
            y += air // 5
        pen.rectangle((MARGIN, y, MARGIN + SPAN - 1, y + 3), fill=STYLE["line"])
        y += 4 + air // 8
        w = _Text(card["over"], sans(84, "bold"), SPAN, "over the bar")
        w.paint(pen, lines, MARGIN, y + 74 - w.first_baseline, "ink")
        y += 116
        edge = MARGIN + round(SPAN * card["share"])
        (a, b), right = card["parts"], MARGIN + SPAN
        for q, px, x, color in ((a, 176, None, "emphasis"), (b, 112, right, "body")):
            w = _Text(q["number"], serif(px), SPAN, "a part", figures=True)
            w.paint(pen, lines, MARGIN - 4 if x is None else x - round(w.width), y + 140 - w.first_baseline, color)
        y += 190
        for name, box, color in (("the part", [MARGIN, y, edge - 5, y + 170], STYLE["accent"]), ("the rest", [edge + 5, y, right, y + 170], STYLE["muted"])):
            pen.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=color)
            marks.append(dict(name=name, box=box))
        y += 170
        for k, s in enumerate(a["said"] + card["beneath"]):
            w = _Text(s, sans(76, "bold") if k < len(a["said"]) else sans(70), edge - MARGIN - 40, "under the part")
            w.paint(pen, lines, MARGIN, y + 92 + 84 * k - w.first_baseline, "ink" if k < len(a["said"]) else "body")
        for k, s in enumerate(b["said"]):
            w = _Text(s, sans(76, "bold"), SPAN, "under the rest")
            w.paint(pen, lines, right - round(w.width), y + 92 + 84 * k - w.first_baseline, "ink")
    elif card["kind"] == "trail":
        bars = [[float(Decimal(x)) for x in b] for b in card["bars"]]
        per = SPAN / max(sum(b) for b in bars)
        tall, head = (390, 150, 560), [100 * len(h) + 26 for h in card["heads"]]
        need_ = sum(tall) + sum(head) + 110 * len(card["beneath"]) + 40
        gap = (low - top - need_ - 40) // 3
        if gap < 50:
            raise _DoesNotFit(f"the bars have no room, {gap}")
        gap = min(gap, 130)
        y, spots = top + 60, []
        for h, d in zip(tall, head):
            spots.append(y + d)
            y += d + h + gap
        for k in (0, 1):                                                                       # from bar to bar: the color goes on, narrower
            (g, c1), (g2, c2) = bars[k], bars[k + 1]
            a, b = spots[k] + tall[k], spots[k + 1]
            pen.polygon([(MARGIN, a), (MARGIN + g * per, a), (MARGIN + g2 * per, b), (MARGIN, b)], fill=OTHER_PALE)
            pen.polygon([(MARGIN + g * per, a), (MARGIN + (g + c1) * per, a), (MARGIN + (g2 + c2) * per, b), (MARGIN + g2 * per, b)], fill=GIFT_PALE)
        for k, ((g, c1), a, h) in enumerate(zip(bars, spots, tall)):
            m_, e_ = MARGIN + round(g * per), MARGIN + round((g + c1) * per)
            pen.rectangle((MARGIN, a, m_ - 1, a + h - 1), fill=OTHER)
            pen.rectangle((m_, a, e_ - 1, a + h - 1), fill=GIFT)
            marks += [dict(name=f"other money, bar {k + 1}", box=[MARGIN, a, m_, a + h], usd=card["bars"][k][0]), dict(name=f"the gift, bar {k + 1}", box=[m_, a, e_, a + h], usd=card["bars"][k][1])]
            for i, words in enumerate(card["heads"][k]):
                w = _Text(words, sans(84, "bold"), SPAN, "over a bar")
                w.paint(pen, lines, MARGIN if k else MARGIN, a - 100 * (len(card["heads"][k]) - i) + 50 - w.first_baseline + 6, "ink")

        def inside(x, y, room, words):
            for s, face, px, color in words:
                f = face(px)
                while f.getlength(s) > room and px > 60:
                    px -= 2
                    f = face(px)
                if f.getlength(s) > room:
                    raise _DoesNotFit(f"too wide inside a bar: {s}")
                y += round(px * 1.24)
                pen.text((x, y), s, font=f, fill=color, anchor="ls")
                lines.append(dict(text=s, box=[round(x), y - round(px * .75), round(x + f.getlength(s)), y + round(px * .2)]))
            return y
        bold = lambda px: sans(px, "bold")
        a, b, c_, d, e = card["numbers"]
        w = card["words"]
        g, m_ = MARGIN + 40, lambda k: MARGIN + round(bars[k][0] * per) + 48
        inside(g, spots[0] + 74, bars[0][0] * per - 60, [(a, serif, 116, STYLE["ink"])] + [(s, sans, 74, STYLE["ink"]) for s in w["before"]])
        inside(m_(0), spots[0] + 56, bars[0][1] * per - 80, [(b, serif, 150, "white")] + [(s, bold, 84, "white") for s in w["gift"]])
        inside(g, spots[2] + 116, bars[2][0] * per - 60, [(s, bold, 84, STYLE["ink"]) for s in w["other"][:1]] + [(c_, serif, 150, STYLE["ink"])] + [(s, bold, 84, STYLE["ink"]) for s in w["other"][1:]])
        inside(m_(2), spots[2] + 40, bars[2][1] * per - 80, [(s, bold, 84, "white") for s in w["least"]] + [(d, serif, 226, "white")] + [(s, bold, 84, "white") for s in w["gift"]])
        x = MARGIN + round(sum(bars[2]) * per) + 50
        inside(x, spots[2] + 40, MARGIN + SPAN - x, [(w["ads"][0], bold, 88, STYLE["ink"])] + [(s, sans, 78, STYLE["body"]) for s in w["ads"][1:]] + [(e, serif, 160, STYLE["ink"])])
        y = spots[2] + tall[2]
        for k, s in enumerate(card["beneath"]):
            w = _Text(s, sans(84, "bold"), SPAN, "under the bars")
            w.paint(pen, lines, MARGIN, y + 116 + 106 * k - w.first_baseline, "ink")
    elif card["kind"] == "list":
        every = [r for b in card["blocks"] for r in b["rows"]]
        names = max(sans(78, "bold").getlength(r["name"]) for r in every)
        seats_ = MARGIN + round(names) + 44
        left = seats_ + round(max(sans(66).getlength(r["where"]) for r in every)) + 40
        right = MARGIN + SPAN - 236
        per = (right - left) / float(max(Decimal(r["usd"]) for r in every))
        head = 256
        step = min(118, (low - top - 40 - head * len(card["blocks"]) - 30) // len(every))
        if step < 100:
            raise _DoesNotFit(f"the rows have no room, {step}")
        y = top + 40
        for n, b in enumerate(card["blocks"]):
            pen.rectangle((MARGIN, y, MARGIN + SPAN - 1, y + 3), fill=STYLE["ink"] if not n else STYLE["line"])
            w = _Text(b["head"], sans(82, "bold"), SPAN, "a block")
            w.paint(pen, lines, MARGIN, y + 104 - w.first_baseline, "ink")
            w = _Text(b["sum"], sans(82, "bold"), SPAN, "a block's sum", figures=True)
            w.paint(pen, lines, MARGIN + SPAN - round(w.width), y + 104 - w.first_baseline, "ink")
            w = _Text(card["over"], sans(70), SPAN, "over the last column")
            w.paint(pen, lines, MARGIN + SPAN - round(w.width), y + 196 - w.first_baseline, "body")
            w = _Text(b["share"], sans(70), SPAN, "a block's share")
            w.paint(pen, lines, MARGIN, y + 196 - w.first_baseline, "body")
            y += head
            for r in b["rows"]:
                base, usd = y + round(step * .5) + 27, Decimal(r["usd"])
                w = _Text(r["name"], sans(78, "bold"), SPAN, "a name")
                w.paint(pen, lines, MARGIN, base - w.first_baseline, "ink")
                w = _Text(r["where"], sans(66), SPAN, "a seat")
                w.paint(pen, lines, seats_, base - w.first_baseline, "body")
                box = [left, y + 12, left + max(4, round(per * float(usd))), y + step - 12]
                pen.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=SIDE[r["side"]])
                marks.append(dict(name=r["name"], box=box, usd=r["usd"]))
                said = f"${round(usd):,} {r['side']}"
                w = _Text(said, sans(72, "bold"), SPAN, "the dollars", figures=True)
                inside = box[2] + 30 + w.width > right
                if inside:
                    pen.text((box[2] - 34 - w.width, base), said, font=sans(72, "bold"), fill=STYLE["paper"], anchor="ls")
                    lines.append(dict(text=said, box=[round(box[2] - 34 - w.width), base - 56, box[2] - 34, base + 14]))
                else:
                    w.paint(pen, lines, box[2] + 26, base - w.first_baseline, "ink")
                w = _Text(r["result"], sans(72, "bold" if r["result"] == "won" else "regular"), SPAN, "how it ended")
                w.paint(pen, lines, MARGIN + SPAN - round(w.width), base - w.first_baseline, "ink" if r["result"] == "won" else "body")
                y += step
            y += 30
    elif card["kind"] == "flow":
        S, two = card["scale"] / 10**6, list(card["names"])[:2]
        tall = lambda x: float(Decimal(x)) * S
        m = lambda x: f"${(Decimal(x) / 10**6).quantize(Decimal('0.1'), ROUND_HALF_UP)} million"
        A, B, C, E = (130, 850), (980, 1440), (1640, 2190), (2350, 2870)                          # givers, the nonprofit, committees, candidates
        small_ = 70
        if card["every"]:
            A, B, C, E = (130, 800), (910, 1330), (1500, 2010), (2160, 2870)
            small_ = 65

        def block(col, y, h, color, fill, dashed=False):
            x0, x1 = col
            y, h = round(y), round(h)
            if dashed:
                for a in range(x0, x1, 44):
                    pen.rectangle((a, y, min(a + 25, x1 - 1), y + 5), fill=color)
                    pen.rectangle((a, y + h - 6, min(a + 25, x1 - 1), y + h - 1), fill=color)
                for a in range(y, y + h, 44):
                    pen.rectangle((x0, a, x0 + 5, min(a + 25, y + h - 1)), fill=color)
            else:
                pen.rectangle((x0, y, x1 - 1, y + h - 1), fill=fill)
                pen.rectangle((x0, y, x0 + 17, y + h - 1), fill=color)
            return y

        def say(col, y, words, lead=1.24):
            """Lines of (text, size, weight, color) from y down; gives back where they end."""
            x = col[0] + 44
            for s, px, weight, color in words:
                least = px * 3 // 4
                while px > least and (serif(px) if weight == "serif" else sans(px, weight)).getlength(s) > col[1] - x - 12:
                    px -= 1
                face = serif(px) if weight == "serif" else sans(px, weight)
                if face.getlength(s) > col[1] - x - 6:
                    raise _DoesNotFit(f"too wide for its box: {s}, {face.getlength(s):.0f} of {col[1] - x - 6}")
                w = _Text(s, face, SPAN, "a box", figures=weight == "serif")
                y += round(px * lead)
                w.paint(pen, lines, x, round(y - px * .24) - w.first_baseline, color)
            return y

        def fold(words, px, weight, width):
            out, line = [], ""
            for word in (x.replace("_", " ") for x in re.sub(r"(Feb[.]) (12,) |([$]20) |(July) ", lambda q: q[0].strip().replace(" ", "_") + "_", words).split()):
                if line and sans(px, weight).getlength(line + " " + word) > width:
                    out.append(line)
                    line = word
                else:
                    line = (line + " " + word).strip()
            return out + [line]

        y0 = top + (50 if card["every"] else 66)
        low -= 128                                                                             # the key stands in one line over the foot
        lab_h, said_h = card["announced"] * card["scale"], card["said"] * card["scale"]
        # the givers' bands go to the nonprofit's left edge and not one pixel further
        band(image, A[1], y0, B[0], y0, lab_h, STYLE["accent"])
        block(A, y0, lab_h, STYLE["accent"], LAB_BOX)
        marks.append(dict(name="announced", box=[A[0], y0, B[0], y0 + lab_h]))
        block((A[0], B[0]), y0 + lab_h, said_h, STYLE["muted"], None, dashed=True)
        marks.append(dict(name="said", box=[A[0], y0 + lab_h, B[0], y0 + lab_h + said_h]))
        block(B, y0, lab_h + said_h, STYLE["ink"], "#e9e6dc")
        marks.append(dict(name="the nonprofit", box=[B[0], y0, B[1], y0 + lab_h + said_h]))
        fixed = fold(FUNDING, small_, "regular", A[1] - A[0] - 56)
        y = say(A, y0 + 14, [(card["lab"], 92, "bold", "ink"), (f"${card['announced']} million", 120, "serif", "emphasis")])
        y = say(A, y + 8, [(s, small_, "regular", "ink") for s in fixed])
        if y > y0 + lab_h - 6:
            raise _DoesNotFit(f"the sentence under the $40 million is too long, {y - y0 - lab_h:.0f}")
        y = say((A[0], B[0]), y0 + lab_h + 36, [("1,000 people", 92, "bold", "ink"), (f"${card['said']} million", 120, "serif", "ink")])
        y = say((A[0], B[0]), y + 26, [("No names.", 124, "bold", "ink")])
        say((A[0], B[0]), y + 16, [(s, small_, "regular", "body") for s in fold(curl("Both numbers are the group's own word."), small_, "regular", A[1] - A[0] - 40)])
        y = say(B, y0 + 14, [("Public First", 72, "bold", "ink"), ("Action,", 72, "bold", "ink"), ("a nonprofit", 70, "regular", "body")])
        say(B, y + 26, [(f"${card['announced'] + card['said']} million", 84, "serif", "ink"), ("by its own", 70, "regular", "body"), ("word", 70, "regular", "body")])
        # what the reports show: out of the nonprofit's right edge, in another color
        third = list(card["names"])[2]
        rest = [k for k in card["names"] if k not in two and k != third]
        into = {k: Decimal(card["from_it"][k]) + Decimal(card["passed"].get(k, 0)) + Decimal(card["named"].get(k, 0)) for k in card["names"]}
        starts, at = {}, y0
        for k in two + rest:
            starts[k] = at
            at += tall(card["from_it"][k])
        w = fold("Most of the rest is in no report to the election commission.", 70, "bold", B[1] - B[0] - 50)
        say(B, max(at + 70, y0 + 740), [(s, 70, "bold", "ink") for s in w])
        spots, y = {}, y0
        for k in two:
            spots[k] = [y, max(tall(into[k]), 276)]
            y += spots[k][1] + (480 if card["every"] else 76)
        spots["four"] = [y, 276]
        by = y0 + lab_h + said_h
        py, ph = by + 96, 296
        fy = spots["four"][0]
        into_at = {k: spots[k][0] for k in two}
        for k in two + rest:
            h = tall(card["from_it"][k])
            b = into_at[k] if k in two else fy
            band(image, B[1], starts[k], C[0], b, h, FILED)
            marks.append(dict(name=f"out to {k}", box=[B[1], round(starts[k]), C[0], round(b + h)], usd=card["from_it"][k]))
            if k in two:
                into_at[k] += h
            else:
                fy += h
        h = round(tall(card["from_it"][third]))
        pen.rectangle((B[1] - 120 - h, by, B[1] - 121, py), fill=FILED)
        marks.append(dict(name=f"out to {third}", box=[B[1] - 120 - h, by, B[1] - 120, py], usd=card["from_it"][third]))
        # the people with names: past the nonprofit, straight into the super PACs
        gy, gh = by + 44, py + ph + 74 - by - 44
        h = tall(card["named"][third])
        band(image, A[1], gy + 90, B[0], py + 90, h, FILED)
        low_ = py + ph + 24
        for k in two:
            h = max(tall(card["named"][k]), 3)
            pen.rectangle((A[1], round(low_), B[1], round(low_ + h) - 1), fill=FILED)
            band(image, B[1], low_, C[0], into_at[k] + tall(card["passed"][k]), h, FILED)
            low_ += h + 14
        at = py + 60
        for k in two:
            h = tall(card["passed"][k])
            band(image, B[1], at, C[0], into_at[k], h, FILED)
            at += h
        block(B, py, ph, SIDE["for"], FILED_BOX)
        say(B, py + 10, [("Public First,", 72, "bold", "ink"), ("a third PAC", 70, "regular", "body"), (m(into[third]), 72, "bold", "ink")])
        block(A, gy, gh, SIDE["for"], FILED_BOX)
        say(A, gy + 10, [(f"{card['people']} with names", 84, "bold", "ink"), (m(sum(Decimal(x) for x in card["named"].values())), 84, "bold", "ink"), (f"{m(card['at_lab'])} of it from", small_, "regular", "body"), (f"six people at {card['lab']}", small_, "regular", "body")])
        for k in two:
            y, h = spots[k]
            block(C, y, h, SIDE["for"], FILED_BOX)
            say(C, y + 8, [(card["names"][k][0], 72, "bold", "ink"), (card["names"][k][1], 72, "bold", "ink"), (m(sum(Decimal(r["usd"]) for r in card["ads"] if r["committee"] == k)) + " in ads", 70, "regular", "body")])
        y, h = spots["four"]
        block(C, y, h, SIDE["for"], FILED_BOX)
        need(5.5 * 10**6 < sum(Decimal(card["from_it"][k]) for k in rest) < 6.5 * 10**6 and len(rest) == 4, "about $6 million to four others")
        say(C, y + 8, [("Four other", 72, "bold", "ink"), ("committees", 72, "bold", "ink"), ("about $6 million", 70, "regular", "body")])
        # the ads
        outs, slots = {k: spots[k][0] for k in two}, []
        if card["every"]:
            y = y0
            for k in two:
                for r in [r for r in card["ads"] if r["committee"] == k]:
                    slots.append((r, y, max(tall(r["usd"]), 136)))
                    y += slots[-1][2] + 7
                y += 22
        else:
            [front] = [r for r in card["ads"] if r["id"] == card["front"]]
            slots.append((front, y0, tall(front["usd"])))
            y = y0 + slots[0][2] + 130
            for k in two:
                for r in [r for r in card["ads"] if r["committee"] == k and r is not front]:
                    slots.append((r, y, tall(r["usd"])))
                    y += tall(r["usd"]) + 6
        for r, y, h in slots:
            t = tall(r["usd"])
            band(image, C[1], outs[r["committee"]], E[0], y + (h - t) / 2 if card["every"] and h > t else y, max(t, 2), SIDE[r["side"]])
            outs[r["committee"]] += t
        for r, y, h in slots:
            if card["every"]:
                block(E, y, h, SIDE[r["side"]], FILED_BOX if r["side"] == "for" else "#e4e1d8")
                say(E, y - 6 + (h - 136) / 2, [(f"{r['name']}, {r['party'][0]}", 62, "bold", "ink"), (f"{r['short']}, ${round(Decimal(r['usd'])):,} {r['side']}", 58, "regular", "ink")], 1.14)
            else:
                pen.rectangle((E[0], round(y), E[1] - 1, max(round(y) + 2, round(y + h) - 1)), fill=SIDE[r["side"]])
            marks.append(dict(name=r["name"], box=[E[0], round(y), E[1], round(y + h)], usd=r["usd"]))
        if card["every"]:
            col, y, large = (A[0] - 44, C[0] + 100), gy + gh + 40, 118
        else:
            r, y, h = slots[0]
            for k, (s, face) in enumerate(((f"Ads {r['side']}", sans(72)), (r["name"], sans(96, "bold")), (m(r["usd"]), serif(next(n for n in range(108, 70, -1) if serif(n).getlength(m(r["usd"])) <= E[1] - C[1] - 110))))):
                base = round(y) + (76, 172, 280)[k]
                pen.text((C[1] + 76, base), s, font=face, fill="white", anchor="ls")
                lines.append(dict(text=s, box=[round(v) for v in face.getbbox(s, anchor="ls")]))
                lines[-1]["box"] = [lines[-1]["box"][0] + C[1] + 76, lines[-1]["box"][1] + base, lines[-1]["box"][2] + C[1] + 76, lines[-1]["box"][3] + base]
            others, y = [r for r, *_ in slots[1:]], slots[-1][1] + slots[-1][2]
            say((E[0] - 44, E[1]), y + 10, [("Ads on 15 others", 72, "bold", "ink"), (m(sum(Decimal(r["usd"]) for r in others)), 90, "serif", "ink"), (f"for {sum(r['side'] == 'for' for r in others)}, against {sum(r['side'] == 'against' for r in others)}", 70, "regular", "body")])
            need(len(others) == 15, "another number of others")
            col, y, large = (C[0] - 44, E[1]), spots["four"][0] + spots["four"][1] + 130, 146
        y = say(col, y, [(s, large, "serif", "ink") for s in card["point"]])
        x, base = MARGIN, low + 104
        for k, (s, color, fill) in enumerate(((f"announced by {card['lab']}", STYLE["accent"], STYLE["accent"]), ("said by the group", STYLE["muted"], None), ("filed with the election commission", FILED, FILED))):
            a0 = base - 54
            if fill:
                pen.rectangle((x, a0, x + 79, a0 + 57), fill=fill)
            else:
                for a in range(0, 80, 24):
                    pen.rectangle((x + a, a0, min(x + a + 14, x + 79), a0 + 5), fill=color)
                    pen.rectangle((x + a, a0 + 52, min(x + a + 14, x + 79), a0 + 57), fill=color)
                for a in range(0, 58, 24):
                    pen.rectangle((x, a0 + a, x + 5, a0 + min(a + 14, 57)), fill=color)
                    pen.rectangle((x + 74, a0 + a, x + 79, a0 + min(a + 14, 57)), fill=color)
            w = _Text(s, sans(70), SPAN, "the key")
            w.paint(pen, lines, x + 104, base - w.first_baseline, "body")
            x += 104 + round(w.width) + 62
        if max(y, gy + gh, slots[-1][1] + slots[-1][2]) > low + 30:
            raise _DoesNotFit(f"the flow is too tall by {max(y, gy + gh, slots[-1][1] + slots[-1][2]) - low:.0f}")
    elif card["kind"] == "frames":
        n, w, gap = max(1, len(card["columns"])), card["wide"], 60
        left = (SIZE - n * w - (n - 1) * gap) // 2
        y = top + (50 if card["title"] else -20)
        for k, (a, b, c_) in enumerate(card["columns"]):
            for words, face, color, down in ((a, sans(88, "bold"), "ink", 0), (b, sans(88), "ink", 104), (c_, sans(62), "body", 196)):      # the lines of both columns at the same height
                s = _Text(words, face, w, "over a column")
                s.paint(pen, lines, left + k * (w + gap), y + 70 + down - s.first_baseline, color)
        y += 326 if card["columns"] else 0
        for r in card["rows"]:
            if r["head"]:
                y = put(r["head"], sans(100, "bold"), left, y + 30, "ink", SIZE - 2 * left) + 34
            z = y
            for k, f in enumerate(r["films"]):
                x, z = left + k * (w + gap), y
                for words, face, up, down in ((f["big"], serif(150), 108, 146), (f["label"], sans(68), 54, 84)):      # on one line in both columns, whatever letters stand in it
                    if words:
                        s = _Text(words, face, w, "over a picture")
                        s.paint(pen, lines, x, z + up - s.first_baseline, "ink")
                        z += down
                im = Image.open(BytesIO(pictures[f["cut"]])).convert("RGB")               # the whole picture of the film, only larger
                im = im.resize((w, round(im.height * w / im.width)), Image.Resampling.LANCZOS)
                image.paste(im, (x, z))
                marks.append(dict(name=f["cut"], box=[x, z, x + w, z + im.height]))
                z += im.height
                if f["paid"]:
                    s = Image.open(BytesIO(pictures[f["paid"]])).convert("RGB").crop(f["box"])
                    s = s.resize((w, round(s.height * w / s.width)), Image.Resampling.LANCZOS)
                    image.paste(s, (x, z + card["apart"]))
                    marks.append(dict(name=f["paid"], box=[x, z + card["apart"], x + w, z + card["apart"] + s.height]))
                    z += card["apart"] + s.height
            y = max(b_["box"][3] for b_ in marks) + card["space"]
        if y - card["space"] > (low + 10 if card["foot"] else HIGH - 105):
            raise _DoesNotFit(f"the pictures have no room, {y} of {low if card['foot'] else HIGH}")
    elif card["kind"] == "sixty":
        def paper(q, y):
            y = put(q["label"], sans(84, "bold"), MARGIN, y, "ink", SPAN, 2) + 30
            whole = Image.open(BytesIO(pictures[q["cut"] + ".png"]))
            im = marked(pictures[q["cut"] + ".png"], q["marks"], q["wide"], round(whole.height * q["wide"] / whole.width) + 1)
            r, b = MARGIN + im.width + 87, y + im.height + 47
            pen.rectangle((MARGIN, y, r, b), fill=STYLE["line"])
            pen.rectangle((MARGIN + 4, y + 4, r - 4, b - 4), fill="white")
            image.paste(im, (MARGIN + 44, y + 24))
            marks.append(dict(name=q["cut"], box=[MARGIN, y, r, b]))
            return b
        y = paper(card["upper"], top + 70) + 96
        big = _Text(card["over"], serif(170), SPAN, "over the days", figures=True)
        big.paint(pen, lines, MARGIN, y, "ink")
        if card["beside"]:                                                                     # one line behind the large words, on their line
            s = _Text(card["beside"], sans(84), SPAN - big.width - 60, "beside the days")
            s.paint(pen, lines, MARGIN + big.width + 60, y + big.first_baseline - s.first_baseline, "ink")
        y += big.height + 48
        step, w = SPAN / card["days"], round(SPAN / card["days"]) - 9
        at = [MARGIN + round(k * step) for k in range(card["days"])]
        for k, x in enumerate(at):
            pen.rectangle((x, y, x + w - 1, y + w - 1), fill=STYLE["ink"] if k in {q["at"] for q in card["named"]} else PALE)
        marks.append(dict(name="the days", box=[MARGIN, y, at[-1] + w, y + w], count=card["days"], side=w))
        foot, low_ = y + w, []
        for q, right in zip(card["named"], [at[q["at"]] - 60 for q in card["named"][1:]] + [MARGIN + SPAN]):       # a thin line from its square down beside its words
            x, z = at[q["at"]], foot + 34
            for k, s in enumerate([q["day"], *q["lines"]]):
                s = _Text(s, sans(70, "regular" if k else "bold"), right - x - 34, "a named day")
                s.paint(pen, lines, x + 34, z + 58 - s.first_baseline, "ink")
                z += 90
            pen.rectangle((x, foot, x + 5, z - 14), fill=STYLE["ink"])
            low_.append(z)
        y = paper(card["lower"], max(low_) + 74)
        if y > low + 20:
            raise _DoesNotFit(f"the two papers and the days have no room, {y} of {low}")
    elif card["kind"] == "pot":
        right, cash = MARGIN + SPAN, lambda v: f"${Decimal(v).quantize(Decimal(1), ROUND_HALF_UP):,}"

        def at(words, face, x, base, color="ink", side="left", width=SPAN):                      # one line by its base line
            w = _Text(words, face, width, "a line", figures="$" in words)
            w.paint(pen, lines, x if side == "left" else round(x - w.width if side == "right" else x - w.width / 2), base - w.first_baseline, color)
            return w.width
        y = top + 60
        big = _Text(card["big"], serif(330), SPAN, "the share", figures=True)
        big.paint(pen, lines, MARGIN, y, "ink")
        for k, s in enumerate(card["beside"]):
            at(s, sans(80), MARGIN + big.width + 60, y + big.first_baseline - 100 * (len(card["beside"]) - 1 - k), "ink", "left", SPAN - big.width - 60)
        y += big.height + 56 + card["air"]
        for q in card["parts"]:                                                                # a line for each giver
            pen.rectangle((MARGIN, y + 16, MARGIN + 57, y + 73), fill=POT[q["kind"]])
            marks.append(dict(name="the color of " + q["kind"], box=[MARGIN, y + 16, MARGIN + 58, y + 74]))
            at(q["words"], sans(78), MARGIN + 92, y + 72)
            at(cash(q["usd"]), sans(78, "bold"), right, y + 72, "ink", "right")
            y += 100
            if q["kind"] == "lab" and card["names"]:
                for k, (a, b) in enumerate(card["names"]):
                    x = MARGIN + 92 + k % 2 * 1330
                    at(a, sans(64), x, y + k // 2 * 84 + 52, "body")
                    at(b, sans(64), x + 1150, y + k // 2 * 84 + 52, "body", "right")
                y += 84 * ((len(card["names"]) + 1) // 2) + 16
        y += 26 + card["air"] // 2
        whole, x, edge = Decimal(card["whole"]), MARGIN, {}
        for k, q in enumerate(card["parts"]):                                                  # everything it was given, as wide as the card
            end = right if k == len(card["parts"]) - 1 else round(MARGIN + SPAN * float(sum(Decimal(r["usd"]) for r in card["parts"][:k + 1]) / whole))
            pen.rectangle((x, y, end - 1, y + 199), fill=POT[q["kind"]])
            marks.append(dict(name="the bar: " + q["kind"], box=[x, y, end, y + 200], usd=q["usd"]))
            edge[q["kind"]] = x
            x = end
        y += 200
        if card["story"] == "day":
            d = card["day"]
            y += 150 + card["air"]
            at(card["head"], sans(100, "bold"), 1500, y, "ink", "middle")
            floor, wide, tall = y + 480 + card["air"] // 2, 860, 300
            person(pen, 1500, floor, 420)
            marks.append(dict(name="the person", box=[1500 - 72, floor - 420, 1500 + 72, floor]))
            at(d["who"], sans(84, "bold"), 1500, floor + 96, "ink", "middle")
            at(d["what"], sans(70), 1500, floor + 188, "ink", "middle")
            for q, x in zip(d["sides"], (MARGIN, right - wide)):
                a = floor - 390
                pen.rectangle((x, a, x + wide - 1, a + tall - 1), fill=POT["lab"])
                marks.append(dict(name="to " + q["pac"], box=[x, a, x + wide, a + tall], usd=q["usd"]))
                pen.text((x + wide / 2, a + tall / 2 + 54), cash(q["usd"]), font=serif(160), fill=STYLE["ink"], anchor="ms")
                w = serif(160).getlength(cash(q["usd"]))
                lines.append(dict(text=cash(q["usd"]), box=[round(x + wide / 2 - w / 2), a + 70, round(x + wide / 2 + w / 2), a + 250]))
                at(q["pac"], sans(68, "bold"), x + wide // 2, a + tall + 92, "ink", "middle", wide)
                at(q["side"], sans(68), x + wide // 2, a + tall + 182, "ink", "middle", wide)
                s, e = (1500 - 110, x + wide + 24) if x == MARGIN else (1500 + 110, x - 24)      # an arrow from the person to the gift
                pen.rectangle((min(s, e), a + tall // 2 - 5, max(s, e), a + tall // 2 + 5), fill=STYLE["ink"])
                n = 1 if e > s else -1
                pen.polygon([(e + 2 * n, a + tall // 2), (e - 38 * n, a + tall // 2 - 30), (e - 38 * n, a + tall // 2 + 30)], fill=STYLE["ink"])
            y = floor + 210
            if card["tiny"]:
                y += 110 + card["air"]
                at(card["tiny"], sans(72), 1500, y, "body", "middle")
        elif card["story"] == "rest":
            whole_, x0 = sum(Decimal(r["usd"]) for r in card["rest"]), min(edge["lab"], edge["others"])
            low_ = y + 210
            pen.polygon([(x0, y), (right, y), (right, low_), (MARGIN, low_)], fill=OTHER_PALE)
            at(card["head"], sans(84, "bold"), right - 40, low_ - 38, "ink", "right")
            x, got = MARGIN, Decimal(0)
            for k, r in enumerate(card["rest"]):
                got += Decimal(r["usd"])
                end = right if k == len(card["rest"]) - 1 else round(MARGIN + SPAN * float(got / whole_))
                pen.rectangle((x, low_, max(x + 2, end - (4 if k < len(card["rest"]) - 1 else 1)), low_ + 199), fill=POT[r["kind"]])
                marks.append(dict(name="the rest: " + r["name"], box=[x, low_, end, low_ + 200], usd=r["usd"]))
                x = end
            y = low_ + 200 + 30 + card["air"] // 2
            for r in card["rest"]:
                pen.rectangle((MARGIN, y + 18, MARGIN + 45, y + 63), fill=POT[r["kind"]])
                n = at(r["name"], sans(74, "bold"), MARGIN + 80, y + 66)
                at(r["what"], sans(74), MARGIN + 80 + n + 34, y + 66, "body", "left", SPAN - n - 500)
                at(cash(r["usd"]), sans(74, "bold"), right, y + 66, "ink", "right")
                y += 94
        else:
            per, low_ = SPAN / float(whole), y + 350                                         # nothing leads from the upper bar to the lower ones: whose dollars went on to whom no report says
            under = []
            for k, q in enumerate(card["out"]):
                w = round(per * float(Decimal(q["usd"])))
                x_ = MARGIN if k == 0 else right - w
                under.append((q, x_, w))
            for q, x_, w in under:
                pen.rectangle((x_, low_, x_ + w - 1, low_ + 199), fill=STYLE["ink"])
                marks.append(dict(name="to " + q["pac"], box=[x_, low_, x_ + w, low_ + 200], usd=q["usd"]))
            for k, words in enumerate(card["head"].split(" / ")):
                at(words, sans(84, "bold"), MARGIN, y + 176 + 110 * k)
            for k, (q, x_, w) in enumerate(under):
                side, x = ("left", MARGIN) if k == 0 else ("right", right)
                at(cash(q["usd"]), serif(150), x, low_ + 350, "ink", side)
                at(q["pac"], sans(72, "bold"), x, low_ + 450, "ink", side)
                at(q["side"], sans(72), x, low_ + 540, "ink", side)
            y = low_ + 560
        if y > low + 30:
            raise _DoesNotFit(f"the bar and its story have no room, {y} of {low}")
    elif card["kind"] == "promise":
        right, column = MARGIN + SPAN, 640

        def at(words, face, x, base, color="ink", width=SPAN):                                   # one line by its base line
            w = _Text(words, face, width, "a line", figures="$" in words)
            w.paint(pen, lines, x, base - w.first_baseline, color)
            return w.width
        y = top + 34
        for s in card["who"]:
            y = put(s, sans(88), MARGIN, y, "body") + 26

        def paper(q, y):
            """The year in large figures, beside it the sentence in the page's own print, line for line or in halves of a line, each in a thin frame."""
            pen.rectangle((MARGIN, y, right - 1, y + 4), fill=STYLE["line"])
            y += 54
            at(q["year"], serif(212), MARGIN, y + 152)
            for k, s in enumerate(q["label"]):
                at(s, sans(66), MARGIN, y + 250 + 84 * k, "body", column - 20)
            low_ = y + 250 + 84 * (len(q["label"]) - 1) + 22
            data = pictures[q["cut"] + ".png"]
            whole = Image.open(BytesIO(data)).convert("RGB")
            k = (SPAN - column - 8 - 52) / max(r[2] - r[0] for r in q["rows"])
            k = min(k, 100 / (q["rows"][0][3] - q["rows"][0][1]))
            x, a = MARGIN + column, y
            for n, r in enumerate(q["rows"], 1):
                mine = [[m[0], max(m[1], r[1]), m[2], min(m[3], r[3])] for m in q["marks"] if r[1] < (m[1] + m[3]) / 2 < r[3]]                # a tint belongs to one line and never touches the next one
                im = marked(data, mine, *whole.size).crop(r)
                im = im.resize((round(im.width * k), round(im.height * k)), Image.Resampling.LANCZOS)
                box = [x, a, x + im.width + 60, a + im.height + 30]
                pen.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=STYLE["line"])
                pen.rectangle((box[0] + 4, box[1] + 4, box[2] - 5, box[3] - 5), fill=whole.getpixel((0, 0)))
                image.paste(im, (x + 30, a + 15))
                marks.append(dict(name=f"line {n} of {q['cut']}", box=box))
                a = box[3] + 12
            return max(low_, a) + 40
        y = paper(card["papers"][0], y + 60)
        pen.rectangle((MARGIN, y, right - 1, y + 4), fill=STYLE["line"])
        n = at(card["hinge"]["words"], sans(84, "bold"), MARGIN, y + 132)
        at(card["hinge"]["who"], sans(72), MARGIN, y + 236, "body")
        y = paper(card["papers"][1], y + 290)
        pen.rectangle((MARGIN, y, right - 1, y + 4), fill=STYLE["line"])
        at(card["over"], sans(84, "bold"), MARGIN, y + 134)
        y += 134
        big = _Text(card["sum"], serif(280), SPAN, "the sum", figures=True)
        big.paint(pen, lines, MARGIN, y + 70, "ink")
        for k, s in enumerate(card["beside"]):
            at(s, sans(72), MARGIN + big.width + 70, y + 70 + big.first_baseline - 92 * (len(card["beside"]) - 1 - k), "ink", SPAN - big.width - 70)
        y += 70 + big.height + 54
        part = round(SPAN * int(card["then"]) / int(card["now"]))
        pen.rectangle((MARGIN, y, right - 1, y + 149), fill=STYLE["accent"])
        pen.rectangle((MARGIN, y, MARGIN + part - 1, y + 149), fill=STYLE["emphasis"])
        marks += [dict(name="the rest of the shares", box=[MARGIN + part, y, right, y + 150], usd=card["now"]), dict(name="at the earlier price", box=[MARGIN, y, MARGIN + part, y + 150], usd=card["then"])]
        at(card["below"], sans(card["below_size"]), MARGIN, y + 240)
        y += 262
        if y > low + 30:
            raise _DoesNotFit(f"the papers and the bar have no room, {y} of {low}")
    elif card["kind"] == "climb":
        def at(words, face, x, base, color="ink", side="left", width=SPAN, tone=None):           # one line by its base line
            w = _Text(words, face, width, "a line", figures="$" in words)
            x = x if side == "left" else round(x - w.width if side == "right" else x - w.width / 2)
            w.paint(pen, lines, x, base - w.first_baseline, color)
            if tone:                                                                           # the same letters in the color of their line
                pen.text((x - w.lines[0][2], base), words, font=face, fill=tone, anchor="ls", features=["tnum"] if "$" in words else None)
            return w.width
        y = put(card["head"], sans(84, "bold"), MARGIN, top + 74) + 150
        left, wide, ceiling, floor = MARGIN, 1950, y, low - 150
        px = lambda d: left + wide * d / card["days"]
        most = max(float(q["last"]) for q in card["lines"])
        py = lambda v: floor - (floor - ceiling - 20) * float(v) / most
        pen.rectangle((left, floor, left + wide, floor + 4), fill=STYLE["ink"])
        for d, name in card["months"]:                                                         # a short stroke where a month begins, its name behind it
            pen.rectangle((round(px(d)) - 2, floor + 5, round(px(d)) + 2, floor + 26), fill=STYLE["ink"])
            at(name, sans(60), round(px(d)) + 14, floor + 78, "body")
        marks.append(dict(name="the days", box=[left, floor, left + wide, floor + 5], count=card["days"]))
        a = card["article"]
        x = round(px(a["at"]))
        pen.rectangle((x - 2, ceiling, x + 2, floor), fill=STYLE["muted"])
        marks.append(dict(name="the day of the article", box=[x - 2, floor - 60, x + 3, floor], at=a["at"], top=ceiling))
        for q in card["lines"]:
            tone, path = SIDE[q["tone"]], []
            for (d, v), (e, _) in zip(q["points"], q["points"][1:] + [[card["days"], None]]):     # a step on every day with an ad, level until the next one
                path += [(px(d), py(v)), (px(e), py(v))]
            pen.line([(left, floor)] + path, fill=tone, width=15, joint="curve")
            end = path[-1]
            pen.ellipse((end[0] - 21, end[1] - 21, end[0] + 21, end[1] + 21), fill=tone)
            marks.append(dict(name="the end of " + q["key"], box=[round(end[0]) - 21, round(end[1]) - 21, round(end[0]) + 22, round(end[1]) + 22], usd=q["last"]))
            base = round(end[1]) + 72
            at(q["end"], serif(250), left + wide + 74, base, tone=tone)
            for k, s in enumerate(q["words"]):
                at(s, sans(76, "bold"), left + wide + 80, base + 112 + 92 * k, tone=tone)
        for q, tone in zip(a["sums"], [SIDE[q["tone"]] for q in card["lines"]]):
            v = round(py(q["usd"]))
            pen.ellipse((x - 21, v - 21, x + 21, v + 21), fill=STYLE["paper"], outline=tone, width=9)
            marks.append(dict(name="that day " + q["key"], box=[x - 21, v - 21, x + 22, v + 22], usd=q["usd"]))
        at(a["line"], sans(80, "bold"), x - 40, ceiling + 60, side="right")
        for k, (q, r) in enumerate(zip(a["sums"], card["lines"])):                             # the two sums of that day, each in the color of its line
            at(f"{q['says']} {r['words'][-1]}", sans(80, "bold"), x - 40, ceiling + 172 + 104 * k, side="right", tone=SIDE[r["tone"]])
        c_, w_ = card["cross"], card["word"]
        u, v = round(px(c_["at"])), round(py(c_["usd"]))
        pen.ellipse((u - 40, v - 40, u + 40, v + 40), outline=STYLE["ink"], width=7)
        marks.append(dict(name="where they cross", box=[u - 40, v - 40, u + 41, v + 41], at=c_["at"]))
        for k, s in enumerate(reversed(c_["lines"])):
            at(s, sans(72, "bold" if k == len(c_["lines"]) - 1 else "regular"), u - 10, v - 84 - 90 * k, side="right")
        u, v = round(px(w_["at"])), floor - 600
        pen.rectangle((u - 3, v - 50, u + 3, floor), fill=STYLE["ink"])
        marks.append(dict(name="the day of the word", box=[u - 3, v - 50, u + 4, v + 150], at=w_["at"]))
        for k, s in enumerate(w_["lines"]):
            at(s, sans(72, "regular" if k else "bold"), u - 34, v + 90 * k, side="right")
        at(card["ends"][0], sans(60), left, floor + 78, "body")
        at(card["ends"][1], sans(60, "bold"), left + wide + 40, floor + 78)
    elif card["kind"] == "fortunes":
        right = MARGIN + SPAN

        def at(words, face, x, base, color="ink", side="left", width=SPAN):                      # one line by its base line
            w = _Text(words, face, width, "a line", figures="$" in words)
            w.paint(pen, lines, x if side == "left" else round(x - w.width), base - w.first_baseline, color)
            return w.width
        y = top + 44
        for s in card["who"]:
            y = put(s, sans(88), MARGIN, y, "body") + 26
        y += 74
        y = put(card["over"], sans(84, "bold"), MARGIN, y) + 34
        wide = max(max(sans(76, "bold").getlength(r["did"]) + 22 + sans(76).getlength(r["year"].strip()), sans(76).getlength(r["buyer"])) for r in card["rows"] if r["did"])
        x = right - round(wide)                                                                # the right column begins at one place in every row
        large = next(n for n in range(236, 150, -1) if max(serif(n).getlength(r["company"]) for r in card["rows"]) <= x - 74 - MARGIN)      # the longest name ends before it
        for r in card["rows"]:                                                                 # one form for all of them, a thin line over each
            pen.rectangle((MARGIN, y, right - 1, y + 4), fill=STYLE["line"])
            at(r["name"], sans(80), MARGIN, y + 106)
            floor = y + 330
            at(r["company"], serif(large), MARGIN, floor)
            if r["did"]:
                at(r["buyer"], sans(76), x, floor - 102)
                d = at(r["did"], sans(76, "bold"), x, floor, "accent")
                at(r["year"].strip(), sans(76), x + d + 22, floor)
            else:
                for k, s in enumerate(r["none"].split(" / ")):
                    at(s, sans(76), x, floor - 102 * (1 - k), "muted")
            y = floor + 74
        pen.rectangle((MARGIN, y, right - 1, y + 4), fill=STYLE["line"])
        y += 92
        y = put(card["bar"], sans(84, "bold"), MARGIN, y) + 36
        cut_, tall = MARGIN + round(SPAN * card["part"] / card["whole"]), 210
        pen.rectangle((MARGIN, y, right - 1, y + tall - 1), fill=FILED_BOX)
        pen.rectangle((MARGIN, y, cut_ - 1, y + tall - 1), fill=SIDE["for"])
        marks += [dict(name="all other gifts", box=[cut_, y, right, y + tall], usd=str(card["whole"] - card["part"])), dict(name="the part of one fund", box=[MARGIN, y, cut_, y + tall], usd=str(card["part"]))]
        face = serif(150)
        pen.text((MARGIN + 44, y + tall / 2 + 50), card["inside"], font=face, fill="white", anchor="ls", features=["lnum"])
        lines.append(dict(text=card["inside"], box=[MARGIN + 44, y + 40, MARGIN + 44 + round(face.getlength(card["inside"])), y + 180]))
        y += tall + 34
        for s in card["below"]:
            y = put(s, sans(80), MARGIN, y) + 26
        if y > low + 30:
            raise _DoesNotFit(f"the funders and the bar have no room, {y} of {low}")
    elif card["kind"] == "newyear":
        right, wide = MARGIN + SPAN, 640

        def at(words, face, x, base, color="ink", side="left", width=SPAN):                      # one line by its base line
            w = _Text(words, face, width, "a line", figures="$" in words)
            w.paint(pen, lines, x if side == "left" else round(x - w.width if side == "right" else x - w.width / 2), base - w.first_baseline, color)
            return w.width
        y = top + 30
        for s in card["who"]:
            y = put(s, sans(88), MARGIN, y, "body") + 26
        axis = low - 60 - 90 * len(card["news"]["lines"]) - 60                                   # the line of days
        ceiling = y + 60 + 230 + 60                                                             # the high bar begins under its number
        per = (axis - ceiling) / float(card["whole"])                                            # one scale for both bars
        thin = float(card["cash"]["exact"]) * per
        pen.rectangle((MARGIN, axis - round(thin), MARGIN + wide - 1, axis - 1), fill=SIDE["for"])
        marks.append(dict(name="the cash", box=[MARGIN, axis - round(thin), MARGIN + wide, axis], usd=card["cash"]["exact"]))
        at(card["cash"]["under"], sans(80), MARGIN, axis - round(thin) - 44)
        at(card["cash"]["usd"], serif(225), MARGIN, axis - round(thin) - 168)
        got, left = Decimal(0), right - wide
        for k, q in enumerate(card["gifts"]):
            b = axis - round(per * float(got))
            got += Decimal(q["usd"])
            a = axis - round(per * float(got))
            pen.rectangle((left, a + (4 if k < len(card["gifts"]) - 1 else 0), right - 1, b - 1), fill=SIDE["for"])
            marks.append(dict(name=f"{q['day']} {q['to']}", box=[left, a, right, b], usd=q["usd"]))
            mid, face = (a + b) // 2 + 3, sans(66, "bold")
            pen.text((right - 40, mid + 24), f"${Decimal(q['usd']):,.0f}", font=face, fill="white", anchor="rs", features=["tnum"])
            lines.append(dict(text=f"${Decimal(q['usd']):,.0f}", box=[right - 40 - round(face.getlength(f"${Decimal(q['usd']):,.0f}")), mid - 26, right - 40, mid + 26]))
            n = at(q["to"], sans(66), left - 44, mid + 24, "ink", "right")
            at(q["day"], sans(66, "bold"), left - 44 - n - 28, mid + 24, "ink", "right")
        at(card["sum"], serif(260), right, ceiling - 62, "ink", "right")
        pen.rectangle((MARGIN, axis, right - 1, axis + 5), fill=STYLE["ink"])
        first, last = MARGIN + wide // 2, right - wide // 2
        place = lambda d: round(first + (last - first) * d / card["days"])
        for d in range(0, card["days"] + 1, 7):                                                 # a short stroke for every week
            pen.rectangle((place(d) - 2, axis + 6, place(d) + 2, axis + 27), fill=STYLE["ink"])
        x = place(card["news"]["at"])
        pen.rectangle((x - 4, axis + 6, x + 4, axis + 40 + 90 * len(card["news"]["lines"])), fill=STYLE["ink"])
        marks += [dict(name="the days", box=[first, axis, last, axis + 6], count=card["days"]), dict(name="the mark", box=[x - 4, axis + 6, x + 5, axis + 41 + 90 * len(card["news"]["lines"])], at=card["news"]["at"])]
        at(card["cash"]["day"], sans(80, "bold"), first, axis + 112, "ink", "middle")
        at(card["last"], sans(80, "bold"), last, axis + 112, "ink", "middle")
        for k, s in enumerate(card["news"]["lines"]):
            at(s, sans(72), x - 34, axis + 106 + 90 * k, "ink", "right")
        if ceiling + 900 > axis:
            raise _DoesNotFit("no room for the high bar")
    elif card["kind"] == "answer":
        right, column = MARGIN + SPAN, 620

        def at(words, face, x, base, color="ink", width=SPAN):                                   # one line by its base line
            w = _Text(words, face, width, "a line", figures="$" in words)
            w.paint(pen, lines, x, base - w.first_baseline, color)
            return w.width

        def strips(q, x, y, tall, wide, air=15, longest=0):
            """Each line of the cut in its own frame, filled with the page's own paper, all at one scale."""
            data = pictures[q["cut"] + ".png"]
            whole = Image.open(BytesIO(data)).convert("RGB")
            k = min(tall / max(r[3] - r[1] for r in q["rows"]), (wide - 60) / max([longest] + [r[2] - r[0] for r in q["rows"]]))
            for n, r in enumerate(q["rows"], 1):
                mine = [[m[0], max(m[1], r[1]), m[2], min(m[3], r[3])] for m in q["marks"] if r[1] < (m[1] + m[3]) / 2 < r[3]]
                im = marked(data, mine, *whole.size).crop(r)
                im = im.resize((round(im.width * k), round(im.height * k)), Image.Resampling.LANCZOS)
                box = [x, y, x + im.width + 60, y + im.height + 2 * air]
                pen.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=STYLE["line"])
                pen.rectangle((box[0] + 4, box[1] + 4, box[2] - 5, box[3] - 5), fill=whole.getpixel((2, 2)))
                image.paste(im, (x + 30, y + air))
                marks.append(dict(name=f"line {n} of {q['cut']}", box=box))
                y = box[3] + 12
            return y
        y = top + 30
        for s in card["who"]:
            y = put(s, sans(88), MARGIN, y, "body") + 26
        y = strips(card["answer"][0], MARGIN, y + 44, 300, SPAN, 26)
        y = strips(card["answer"][1], MARGIN, y + 6, 128, SPAN)
        if card["also"]:
            y = put(card["also"]["label"], sans(88), MARGIN, y + 34, "body") + 26
            y = strips(card["also"], MARGIN, y, 128, SPAN)
        y += 60
        y = put(card["over"], sans(92, "bold"), MARGIN, y) + 44
        wide = max(r[2] - r[0] for z in card["rows"] for r in z["rows"])
        for q in card["rows"]:
            pen.rectangle((MARGIN, y, right - 1, y + 4), fill=STYLE["line"])
            at("page", sans(66), MARGIN, y + 82, "body")
            at(q["page"], serif(230), MARGIN, y + 296)
            at(q["label"], sans(78, "bold"), MARGIN + column, y + 100)
            y = max(strips(q, MARGIN + column, y + 136, 92, SPAN - column, 15, wide), y + 310) + 30
        q = card["next"]                                                                                     # not in this bill: a black line parts it from the pages
        pen.rectangle((MARGIN, y, right - 1, y + 7), fill=STYLE["ink"])
        at("in", sans(66), MARGIN, y + 86, "body")
        need(at(q["year"], serif(218), MARGIN, y + 294) < column - 20, "the year runs into the words")
        at(q["label"], sans(78, "bold"), MARGIN + column, y + 104)
        y = strips(q, MARGIN + column, y + 140, 124, SPAN - column)
        y = put(q["source"], sans(60), MARGIN + column, y + 14, "body", width=SPAN - column)
        if y > low + 30:
            raise _DoesNotFit(f"the answer and the bill have no room, {y} of {low}")
    elif card["kind"] == "states":
        z = card["sizes"]
        gap, wide = z["gap"], z["wide"]
        col = (SPAN - gap * (len(card["states"]) - 1)) // len(card["states"])

        def at(words, face, x, base, color="ink", side="left", width=SPAN):                      # one line by its base line
            w = _Text(words, face, width, "a line", figures="$" in words)
            w.paint(pen, lines, x if side == "left" else round(x - w.width if side == "right" else x - w.width / 2), base - w.first_baseline, color)
            return w.width
        y = top + 110
        head = y + 150
        n = max(len(s["runs"]) for s in card["states"])
        floor = low - 190                                                                        # the line that all four bars stand on, the parties' names under it
        ceiling = head + 60 + 112 * n + z["number"] + 100                                                       # the highest bar begins under its number
        most = max(b["usd"] for s in card["states"] for b in s["bars"])
        per = (floor - ceiling) / most
        if floor - ceiling < 700:
            raise _DoesNotFit(f"the bars have no room, {floor - ceiling}")
        for i, s in enumerate(card["states"]):
            x0 = MARGIN + i * (col + gap)
            at(s["state"], serif(z["state"]), x0, head)
            for k, words in enumerate(s["runs"]):
                at(words, sans(z["runs"], "bold"), x0, head + 136 + 112 * k)
            pen.rectangle((x0, floor, x0 + col - 1, floor + 5), fill=STYLE["ink"])
            for b, x in zip(s["bars"], (x0, x0 + col - wide)):
                u = floor - round(per * b["usd"])
                if b["usd"]:
                    pen.rectangle((x, u, x + wide - 1, floor - 1), fill=PARTY[b["party"]])
                    at(b["number"], serif(z["number"]), *((x0, u - 48) if x == x0 else (x + wide, u - 48, "ink", "right")))
                else:
                    at(b["number"], serif(z["number"]), x + wide / 2, floor - 48, "ink", "middle")
                marks.append(dict(name=f"{b['party']} in {s['state']}", box=[x, min(u, floor - 1), x + wide, floor], usd=b["usd"]))
                at(b["party"], sans(z["party"], "bold"), x + wide / 2, floor + 118, "ink", "middle")
    elif card["kind"] == "access":
        right, column = MARGIN + SPAN, 700

        def at(words, face, x, base, color="ink", width=SPAN):                                   # one line by its base line
            w = _Text(words, face, width, "a line", figures=False)
            w.paint(pen, lines, x, base - w.first_baseline, color)
            return w.width
        data = {q["cut"]: pictures[q["cut"] + ".png"] for q in card["papers"]}
        widest = lambda q: max(r[2] - r[0] for r in q["rows"])
        scale = {}
        for q in card["papers"]:                                                                      # one paper, one scale
            scale[q["address"]] = min(scale.get(q["address"], 9), (SPAN - column - 60) / widest(q), 138 / max(r[3] - r[1] for r in q["rows"]))
        y = top + 40

        def paper(q, y):
            """Who wrote it, in large letters, beside it the sentence in the page's own print, whole pieces of its lines, each in a thin frame."""
            pen.rectangle((MARGIN, y, right - 1, y + 4), fill=STYLE["line"])
            y += 50
            at(q["name"], serif(card["name_size"]), MARGIN, y + 116, width=column - 30)
            for k, s in enumerate(q["label"]):
                at(s, sans(62), MARGIN, y + 212 + 80 * k, "body", column - 30)
            low_ = y + 212 + 80 * (len(q["label"]) - 1) + 24
            whole, k, a = Image.open(BytesIO(data[q["cut"]])).convert("RGB"), scale[q["address"]], y
            high_ = round(k * max(r[3] - r[1] for r in q["rows"])) + 40                                # every frame of one cut is as high as the highest
            for n, r in enumerate(q["rows"], 1):
                mine = [[m[0], max(m[1], r[1]), m[2], min(m[3], r[3])] for m in q["marks"] if r[1] < (m[1] + m[3]) / 2 < r[3] and r[0] <= m[0] < r[2]]
                im = marked(data[q["cut"]], mine, *whole.size).crop(r)
                im = im.resize((round(im.width * k), round(im.height * k)), Image.Resampling.LANCZOS)
                box = [MARGIN + column, a, MARGIN + column + im.width + 60, a + high_]
                pen.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=STYLE["line"])
                pen.rectangle((box[0] + 4, box[1] + 4, box[2] - 5, box[3] - 5), fill=whole.getpixel((2, 2)))
                image.paste(im, (box[0] + 30, a + 20))
                marks.append(dict(name=f"line {n} of {q['cut']}", box=box))
                a = box[3] + 10
            return max(low_, a) + 38
        y = paper(card["papers"][0], y)
        y = paper(card["papers"][1], y)
        x = MARGIN + at(card["count"]["said"], sans(68, "bold"), MARGIN, y + 62) + 48
        for n, s in enumerate(card["count"]["days"], 1):                                               # a small page for each report
            marks.append(dict(name=f"report {n}", box=[x, y - 6, x + 58, y + 72]))
            pen.rectangle((x, y - 6, x + 57, y + 71), fill=STYLE["ink"])
            for j in range(3):
                pen.rectangle((x + 12, y + 12 + 18 * j, x + 45 - 12 * (j == 2), y + 17 + 18 * j), fill=STYLE["paper"])
            x += 58 + 18
            x += at(s, sans(62), x, y + 62, "body") + 36
        need_ = right
        if x - 36 > need_:
            raise _DoesNotFit(f"the reports are too wide, {x} of {need_}")
        y = paper(card["papers"][2], y + 118)
        if y > low + 30:
            raise _DoesNotFit(f"the papers have no room, {y} of {low}")
    elif card["kind"] == "dozen":
        right, mark_ = MARGIN + SPAN, (255, 226, 122)

        def at(words, face, x, base, color="ink", side="left", width=SPAN):                                   # one line by its base line
            w = _Text(words, face, width, "a line")
            w.paint(pen, lines, x if side == "left" else x - w.width / 2 if side == "middle" else x - w.width, base - w.first_baseline, color)
            return w.width

        def square(x, y, w, kind, words, name):
            pen.rectangle((x, y, x + w - 1, y + w - 1), fill=STANDS[kind] or STYLE["paper"], outline=STANDS[kind] or "#a29c8e", width=6)
            if words:
                f = sans(round(w * .52), "bold"); at(words, f, x + w / 2, y + w * .5 + f.getbbox("0", anchor="ls")[1] * -.5, "paper" if STANDS[kind] else "body", "middle")
            marks.append(dict(name=name, box=[x, y, x + w, y + w], stands=kind, holds=[words] if words else []))

        def print_(q, x, y, k, air=17):                                                                       # the page's own print, row under row, at one scale
            whole = Image.open(BytesIO(pictures[q["cut"] + ".png"])).convert("RGB")
            for x0, y0, x1, y1 in q["marks"]:
                whole.paste(ImageChops.multiply(whole.crop((x0, y0, x1, y1)), Image.new("RGB", (x1 - x0, y1 - y0), mark_)), (x0, y0))
            high_ = round(k * max(r[3] - r[1] for r in q["rows"])) + 2 * air
            for n, r in enumerate(q["rows"], 1):
                im = whole.crop(r); im = im.resize((round(im.width * k), round(im.height * k)), Image.Resampling.LANCZOS)
                box = [x, y, x + im.width + 52, y + high_]
                pen.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=STYLE["line"])
                pen.rectangle((box[0] + 4, box[1] + 4, box[2] - 5, box[3] - 5), fill="white")
                image.paste(im, (box[0] + 26, y + air))
                marks.append(dict(name=f"line {n} of {q['cut']}", box=box)); y = box[3] + 10
            return y - 10
        y = top + 34
        for s in card["who"]:
            y = put(s, sans(card["who_size"]), MARGIN, y, "body") + 20
        y += 64
        at(card["where"], sans(72, "bold"), MARGIN, y + 56); y += 96
        w = 196
        for n, k in card["kinds"].items():
            n = int(n); square(round(MARGIN + (n - 1) * (SPAN - w) / 11), y, w, k, str(n), f"square {n}")
        y += w + 40; x = MARGIN
        for k, words in card["keys"]:
            square(x, y, 56, k, "", f"key {k}"); x += 56 + 22
            x += at(words, sans(66), x, y + 51) + 74
        y += 56 + 70
        pen.rectangle((MARGIN, y, right - 1, y + 3), fill=STYLE["line"]); y += 40
        at(card["most"]["label"], sans(72, "bold"), MARGIN, y + 60); y += 100
        y = print_(card["most"], MARGIN, y, (SPAN - 56) / max(r[2] - r[0] for r in card["most"]["rows"]) * card["most"].get("part", .86), 20) + 70
        pen.rectangle((MARGIN, y, right - 1, y + 3), fill=STYLE["line"]); y += 40
        a, b, c_ = MARGIN + 196 + 44, MARGIN + 1870, 1
        at(card["heads"][0], sans(72, "bold"), MARGIN, y + 60); at(card["heads"][1], sans(72, "bold"), b, y + 60); y += 104
        k = (b - a - 70 - 52) / max(r[2] - r[0] for q in card["now"] for r in q["rows"])
        for n, q in enumerate(card["now"]):
            y0 = y; y = print_(q, a, y, k)
            square(MARGIN, y0, 196, q["kind"], str(q["n"]), f"row {q['n']}")
            for m, s in enumerate(q["now"]):
                at(s, sans(84, "bold"), b, y0 + 66 + 96 * m)
            at(q["sub"], sans(58), b, y0 + 66 + 96 * len(q["now"]) - 14, "body")
            y = max(y, y0 + 66 + 96 * len(q["now"]) + 4) + 46
        if "left" in card:
            pen.rectangle((MARGIN, y, right - 1, y + 3), fill=STYLE["line"]); y += 40
            at(card["left"]["label"], sans(72, "bold"), MARGIN, y + 60); y += 100
            y = print_(card["left"], MARGIN, y, (SPAN - 56) / max(r[2] - r[0] for r in card["left"]["rows"]) * .95) + 40
        marks.append(dict(name="the end", box=[MARGIN, y, right, y + 1]))
        if y > low + 30:
            raise _DoesNotFit(f"the twelve have no room, {y} of {low}")
    elif card["kind"] == "form":
        right, mark_ = MARGIN + SPAN, (255, 226, 122)

        def at(words, face, x, base, color="ink", width=SPAN):                                                 # one line by its base line
            w = _Text(words, face, width, "a line"); w.paint(pen, lines, x, base - w.first_baseline, color); return w.width

        def print_(q, x, y, k, air=17):                                                                       # the paper's own print, row under row, at one scale
            whole = Image.open(BytesIO(pictures[q["cut"] + ".png"])).convert("RGB")
            for x0, y0, x1, y1 in q["marks"]:
                whole.paste(ImageChops.multiply(whole.crop((x0, y0, x1, y1)), Image.new("RGB", (x1 - x0, y1 - y0), mark_)), (x0, y0))
            high_ = round(k * max(r[3] - r[1] for r in q["rows"])) + 2 * air
            for n, r in enumerate(q["rows"], 1):
                im = whole.crop(r); im = im.resize((round(im.width * k), round(im.height * k)), Image.Resampling.LANCZOS)
                box = [x, y, x + im.width + 52, y + high_]
                pen.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=STYLE["line"])
                pen.rectangle((box[0] + 4, box[1] + 4, box[2] - 5, box[3] - 5), fill=whole.getpixel((2, 2)))
                image.paste(im, (box[0] + 26, y + air))
                marks.append(dict(name=f"line {n} of {q['cut']}", box=box)); y = box[3] + 10
            return y - 10
        y = top - 30
        big = _Text(card["number"], serif(360), SPAN, "the number", figures=True); big.paint(pen, lines, MARGIN - 4, y, "ink"); y += big.height + 44
        for s in card["what"]:
            y = put(s, sans(108, "bold"), MARGIN, y) + 22
        y = put(card["by"], sans(76), MARGIN, y + 22, "body") + 66
        pen.rectangle((MARGIN, y, right - 1, y + 3), fill=STYLE["line"]); y += 40
        half = (SPAN - 70) // 2; second = MARGIN + half + 70
        at(card["heads"][0], sans(72, "bold"), MARGIN, y + 60); at(card["heads"][1], sans(72, "bold"), second, y + 60); y += 100
        k = (half - 52) / max(r[2] - r[0] for q in card["form"] for s in (q["ask"], q["answer"]) for r in s["rows"])                       # one paper, one scale; a short answer larger, as the settings say
        for q in card["form"]:
            y = max(print_(q["ask"], MARGIN, y, k), print_(q["answer"], second, y, k * q["large"])) + 56
        pen.rectangle((MARGIN, y, right - 1, y + 3), fill=STYLE["line"]); y += 40
        at(card["head"]["label"], sans(72, "bold"), MARGIN, y + 60); at(card["head"]["about"], sans(66), MARGIN, y + 146, "body"); y += 178
        face, x0, words, row, out_ = serif(card["head"]["size"]), MARGIN + 44, card["head"]["words"].split(), [], []
        for w in words:
            if face.getlength(" ".join(row + [w])) > right - x0: out_.append(row); row = []
            row.append(w)
        out_.append(row); m = card["head"]["mark"].split(); [at_] = [i for i in range(len(words)) if words[i:i + len(m)] == m]; n, y1 = 0, y
        for row in out_:
            a, b = max(at_ - n, 0), min(at_ + len(m) - n, len(row))
            if a < b:
                l = x0 + face.getlength(" ".join(row[:a]) + (" " if a else "")); box = [round(l) - 10, y + 12, round(l + face.getlength(" ".join(row[a:b]))) + 10, y + round(card["head"]["size"] * 1.26)]
                pen.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=mark_); marks.append(dict(name=f"marked {' '.join(row[a:b])}", box=box, holds=[" ".join(row)], under=True))
            at(" ".join(row), face, x0, y + round(card["head"]["size"] * .98)); n += len(row); y += round(card["head"]["size"] * 1.34)
        pen.rectangle((MARGIN, y1 + 12, MARGIN + 7, y - 6), fill=STYLE["ink"]); marks.append(dict(name="the bar", box=[MARGIN, y1 + 12, MARGIN + 8, y - 5]))
        marks.append(dict(name="the end", box=[MARGIN, y, right, y + 1]))
        if y > low + 30:
            raise _DoesNotFit(f"the form has no room, {y} of {low}")
    elif card["kind"] == "world":
        right, mark_ = MARGIN + SPAN, (255, 226, 122)

        def at(words, face, x, base, color="ink", width=SPAN):                                                 # one line by its base line
            w = _Text(words, face, width, "a line"); w.paint(pen, lines, x, base - w.first_baseline, color); return w.width

        def print_(q, x, y, k, air=17):                                                                       # the page's own print, row under row, at one scale
            whole = Image.open(BytesIO(pictures[q["cut"] + ".png"])).convert("RGB")
            for x0, y0, x1, y1 in q["marks"]:
                whole.paste(ImageChops.multiply(whole.crop((x0, y0, x1, y1)), Image.new("RGB", (x1 - x0, y1 - y0), mark_)), (x0, y0))
            high_ = round(k * max(r[3] - r[1] for r in q["rows"])) + 2 * air
            for n, r in enumerate(q["rows"], 1):
                im = whole.crop(r); im = im.resize((round(im.width * k), round(im.height * k)), Image.Resampling.LANCZOS)
                box = [x, y, x + im.width + 52, y + high_]
                pen.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=STYLE["line"])
                pen.rectangle((box[0] + 4, box[1] + 4, box[2] - 5, box[3] - 5), fill=whole.getpixel((2, 2)))
                image.paste(im, (box[0] + 26, y + air))
                marks.append(dict(name=f"line {n} of {q['cut']}", box=box)); y = box[3] + 10
            return y - 10

        def voice(q, y):                                                                                      # a sentence set in our type, a bar beside it, the marked words in yellow
            at(q["label"], sans(72, "bold"), MARGIN, y + 60); at(q["about"], sans(66), MARGIN, y + 146, "body"); y += 176
            size = card["size"]; face, x0, words, row, out_ = serif(size), MARGIN + 44, q["words"].split(), [], []
            for w in words:
                if face.getlength(" ".join(row + [w])) > right - x0: out_.append(row); row = []
                row.append(w)
            out_.append(row); m = q["mark"].split(); [at_] = [i for i in range(len(words)) if [z.rstrip(".,") for z in words[i:i + len(m)]] == [z.rstrip(".,") for z in m]]; n, y1 = 0, y
            for row in out_:
                a, b = max(at_ - n, 0), min(at_ + len(m) - n, len(row))
                if a < b:
                    l = x0 + face.getlength(" ".join(row[:a]) + (" " if a else "")); box = [round(l) - 10, y + 12, round(l + face.getlength(" ".join(row[a:b]))) + 10, y + round(size * 1.26)]
                    pen.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=mark_); marks.append(dict(name=f"marked {' '.join(row[a:b])}", box=box, under=True))
                at(" ".join(row), face, x0, y + round(size * .98)); n += len(row); y += round(size * 1.34)
            pen.rectangle((MARGIN, y1 + 12, MARGIN + 7, y - 6), fill=STYLE["ink"]); marks.append(dict(name=f"the bar beside {q['mark']}", box=[MARGIN, y1 + 12, MARGIN + 8, y - 5]))
            return y
        full = lambda q: (SPAN * q["part"] - 56) / max(r[2] - r[0] for r in q["rows"])
        y = put(card["day"], sans(80), MARGIN, top + 12, "body") + 46
        y = print_(card["first"], MARGIN, y, full(card["first"]), 26) + 74
        for q in card["voices"]:
            pen.rectangle((MARGIN, y, right - 1, y + 3), fill=STYLE["line"]); y = voice(q, y + 36) + 56
        pen.rectangle((MARGIN, y, right - 1, y + 3), fill=STYLE["line"]); y += 36
        at(card["last"]["label"], sans(72, "bold"), MARGIN, y + 60); at(card["last"]["about"], sans(66), MARGIN, y + 146, "body")
        y = print_(card["last"], MARGIN, y + 180, full(card["last"]))
        marks.append(dict(name="the end", box=[MARGIN, y + 8, right, y + 9]))
        if y > low + 30:
            raise _DoesNotFit(f"the world has no room, {y} of {low}")
    elif card["kind"] == "newhouse":
        cell, step, deep, mark_ = 106, 120, 5, (255, 226, 122)

        def at(words, face, x, base, color="ink", side="left", width=SPAN):                                    # one line by its base line
            w = _Text(words, face, width, "a line"); w.paint(pen, lines, x if side == "left" else round(x - w.width), base - w.first_baseline, color); return w.width
        many = card["early"] + card["late"]; across = -(-card["none"] // deep); second = MARGIN + SPAN - (across * step - 14)
        y = top + 40
        for x, q in ((MARGIN, card["groups"][0]), (second, card["groups"][1])):
            at(q["name"], sans(84, "bold"), x, y + 66); at(q["big"], serif(242), x, y + 300)
        y += 372
        for n in range(many):
            x, z = MARGIN + n // deep * step, y + n % deep * step; tone = card["parts"][n >= card["early"]]["color"]
            pen.rectangle((x, z, x + cell - 1, z + cell - 1), fill=tone); marks.append(dict(name=f"new Democrat {n + 1}", box=[x, z, x + cell, z + cell]))
        for n in range(card["none"]):
            x, z = second + n // deep * step, y + n % deep * step
            pen.rectangle((x, z, x + cell - 1, z + cell - 1), outline=OTHER, width=6); marks.append(dict(name=f"new Republican {n + 1}", box=[x, z, x + cell, z + cell]))
        y += deep * step + 6
        for x, q in ((MARGIN, card["parts"][0]), (MARGIN + card["early"] // deep * step, card["parts"][1])):
            at(q["head"], sans(74, "bold"), x, y + 66, "ink")
            for i, s in enumerate(q["under"]): at(s, sans(66), x, y + 66 + (i + 1) * 82, "body")
        at(card["empty"], sans(74, "bold"), second, y + 66, "ink")
        y += 66 + 82 * max(len(q["under"]) for q in card["parts"]) + 60
        if card["cuts"]:
            pen.rectangle((MARGIN, y, MARGIN + SPAN - 1, y + 3), fill=STYLE["line"]); y += 36
            at(card["label"], sans(74, "bold"), MARGIN, y + 58); at(card["beneath"], sans(66), MARGIN, y + 146, "body"); y += 182
            many_ = card["columns"]; wide_ = [max(q["rows"][0][2] for q in card["cuts"][i::many_]) for i in range(many_)]
            k = (SPAN - 12 * (many_ - 1) - 60 * many_) / sum(wide_); left = [MARGIN + sum(round(w * k) + 60 + 12 for w in wide_[:i]) for i in range(many_)]     # one scale for all parts of the form
            for r in range(0, len(card["cuts"]), many_):
                row = card["cuts"][r:r + many_]; high_ = round(max(q["rows"][0][3] for q in row) * k) + 36
                for i, q in enumerate(row):
                    whole = Image.open(BytesIO(pictures[q["cut"] + ".png"])).convert("RGB")
                    for a, b, c_, d in q["marks"]:
                        whole.paste(ImageChops.multiply(whole.crop((a, b, c_, d)), Image.new("RGB", (c_ - a, d - b), mark_)), (a, b))
                    im = whole.resize((round(whole.width * k), round(whole.height * k)), Image.Resampling.LANCZOS); box = [left[i], y, left[i] + round(wide_[i] * k) + 60, y + high_]
                    pen.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=STYLE["line"]); pen.rectangle((box[0] + 4, box[1] + 4, box[2] - 5, box[3] - 5), fill="white")
                    image.paste(im, (box[0] + 30, y + (high_ - im.height) // 2)); marks.append(dict(name=q["cut"], box=box))
                y += high_ + 12
        if y > low + 30:
            raise _DoesNotFit(f"the squares have no room, {y} of {low}")
    elif card["kind"] == "roll":
        def at(words, face, x, base, color="ink", side="left", width=SPAN):                                    # one line by its base line
            w = _Text(words, face, width, "a line"); w.paint(pen, lines, x if side == "left" else round(x - w.width), base - w.first_baseline, color); return w.width
        y = top + 6
        for s in card["said"]: at(s, sans(70), MARGIN, y + 60, "body"); y += 88
        y += 30; x = MARGIN
        for q in card["key"]:
            pen.rectangle((x, y + 8, x + 51, y + 59), fill=q["color"]); marks.append(dict(name=f"key {q['color']}", box=[x, y + 8, x + 52, y + 60])); x += 76 + at(q["words"], sans(66, "bold"), x + 76, y + 58) + 90
        y += 104; pen.rectangle((MARGIN, y, MARGIN + SPAN - 1, y + 3), fill=STYLE["line"]); y += 34
        cols, gap, step = len(card["breaks"]) + 1, 66, 67; wide = (SPAN - gap * (cols - 1)) / cols; face, bold = sans(54), sans(58, "bold"); names = [s["state"] for s in card["states"]]; cut = [0] + [names.index(b) for b in card["breaks"]] + [len(names)]
        ends = []
        for i in range(cols):
            x, z = round(MARGIN + i * (wide + gap)), y; right = round(x + wide)
            for s in card["states"][cut[i]:cut[i + 1]]:
                at(s["state"], bold, x, z + 58); z += step + 4
                for q in s["rows"]:
                    pen.rectangle((x, z + 14, x + 37, z + 51), fill=card["key"][q["late"]]["color"]); marks.append(dict(name=f"{s['state']} {q['district']}", box=[x, z + 14, x + 38, z + 52]))
                    at(q["district"], face, x + 118, z + 52, "muted", "right"); at(q["dollars"], face, right, z + 52, "ink", "right")
                    room = right - face.getlength(q["dollars"]) - 26 - (x + 144); words, line = q["name"].split(" "), ""; parts = []
                    for w in words:
                        if face.getlength((line + " " + w).strip()) > room: parts.append(line); line = w
                        else: line = (line + " " + w).strip()
                    for w in parts + [line]: at(w, face, x + 144, z + 52); z += step if w == line else 58
                z += 14
            ends.append(z)
        if max(ends) > low + 20:
            raise _DoesNotFit(f"the names have no room, {ends} of {low}")
    elif card["kind"] == "twice":
        def at(words, face, x, base, color="ink", width=SPAN, middle=False):                                   # one line by its base line, from x or around x
            w = _Text(words, face, width, "a line"); w.paint(pen, lines, round(x - w.width / 2) if middle else x, base - w.first_baseline, color); return w.width
        S, W_, H_ = 3, 1330, 640
        def drawing(does, ground):                                                                            # one robot, the same in both, three times as large and brought down
            big = Image.new("RGB", (W_ * S, H_ * S), ground); d_ = ImageDraw.Draw(big); sc = lambda v: round(v * S); body, black, edge = "#5a5750", "#0f0e0d", "#3d3b36"
            def rect(a, b, c_, e, r=0, **k_): d_.rounded_rectangle([sc(a), sc(b), sc(c_), sc(e)], sc(r), **k_)
            def oval(cx, cy, r, **k_): d_.ellipse([sc(cx - r), sc(cy - r), sc(cx + r), sc(cy + r)], **k_)
            def poly(points, fill): d_.polygon([(sc(a), sc(b)) for a, b in points], fill=fill)
            def limb(a, b, w): d_.line([sc(a[0]), sc(a[1]), sc(b[0]), sc(b[1])], fill=body, width=sc(w)); oval(*a, w / 2, fill=body); oval(*b, w / 2, fill=body)
            cx = 560 if does == "loot" else 500; floor = 622; rect(90, floor, W_ - 90, floor + 10, fill="#cfc9ba")
            if does == "loot":                                                                                # the sack over the shoulder, papers looking out of it
                for a, b, tilt in ((856, 150, -22), (916, 128, 6), (968, 160, 26)): poly([(a, b), (a + 74, b + tilt * .4), (a + 60, b + 130), (a - 14, b + 124)], "#fdfdfb"); [d_.line([sc(a + 10), sc(b + 26 + 22 * j), sc(a + 56), sc(b + 28 + 22 * j)], fill="#a39d90", width=sc(5)) for j in range(3)]
                poly([(838, 226), (1014, 226), (1046, 300), (806, 300)], "#8a7a58"); oval(926, 414, 156, fill="#8a7a58"); rect(838, 218, 1014, 244, 12, fill="#6b5e42"); limb((cx + 120, 400), (842, 262), 40)
                limb((cx - 126, 400), (cx - 176, 520), 40)
            else:                                                                                             # a stack of papers and a page under the glass
                for j in range(6): rect(828 + (j % 2) * 10, 590 - 26 * j, 1150 + (j % 2) * 10, 614 - 26 * j, 4, fill="#fdfdfb", outline="#a39d90", width=sc(3))
                poly([(812, 190), (1090, 160), (1122, 436), (844, 466)], "#fdfdfb")
                for j in range(8): d_.line([sc(846 + 3.4 * j), sc(222 + 29 * j), sc(1066 + 3.4 * j - (70 if j == 7 else 0)), sc(198 + 29 * j)], fill="#a39d90", width=sc(7))
                limb((cx - 126, 400), (cx - 176, 520), 40); limb((cx + 120, 400), (782, 452), 40); d_.line([sc(782), sc(452), sc(876), sc(370)], fill=edge, width=sc(26)); oval(944, 306, 104, fill=edge); oval(944, 306, 82, fill="#dbe8ee")
                for j in range(3): d_.line([sc(886), sc(272 + 34 * j), sc(1002), sc(264 + 34 * j)], fill="#77736a", width=sc(12))
            rect(cx - 8, 34, cx + 8, 96, fill=body); oval(cx, 30, 24, fill=body); rect(cx - 170, 88, cx + 170, 312, 48, fill=body); rect(cx - 150, 144, cx + 150, 238, 34, fill=black)
            look = 14 if does == "reads" else -8
            for e in (-70, 70): oval(cx + e, 191, 31, fill="#faf9f5"); oval(cx + e + look, 191, 13, fill=black)
            rect(cx - 128, 330, cx + 128, 560, 28, fill=body); rect(cx - 104, 540, cx - 30, floor, 16, fill=body); rect(cx + 30, 540, cx + 104, floor, 16, fill=body)
            return big.resize((W_, H_), Image.Resampling.LANCZOS)
        y = top + 98; at(card["when"], sans(84), MARGIN, y, "body"); y += 62; tall = 0
        for i, q in enumerate(card["two"]):
            x, ground = MARGIN + i * (W_ + 80), "#efece3"; b = y + 118; pen.rounded_rectangle((x, y, x + W_ - 1, y + 1330 - 1), 30, fill=ground); at(q["head"], sans(108, "bold"), x + W_ // 2, b, "ink", W_ - 60, True); image.paste(drawing(q["does"], ground), (x, y + 160))
            marks.append(dict(name=f"robot {i + 1}", box=[x, y + 160, x + W_, y + 160 + H_])); face = sans(100, "bold"); w = face.getlength(card["name"]); plate = [round(x + W_ / 2 - w / 2 - 50), y + 830, round(x + W_ / 2 + w / 2 + 50), y + 966]; pen.rounded_rectangle((plate[0], plate[1], plate[2] - 1, plate[3] - 1), 26, fill="white", outline="#33312d", width=7)
            at(card["name"], face, x + W_ // 2, y + 934, "emphasis", W_ - 60, True); marks.append(dict(name=f"plate {i + 1}", box=plate, holds=[card["name"]])); b = y + 1050
            for s in q["says"]:                                                                               # a line with a star in front is the large one
                if s[0] == "*": b += 34; at(s[1:], sans(108, "bold"), x + W_ // 2, b, "ink", W_ - 60, True); b += 88
                else: at(s, sans(64), x + W_ // 2, b, "body", W_ - 60, True); b += 82
            marks.append(dict(name=f"box {i + 1}", box=[x, y, x + W_, y + 1330], under=True))
        y += 1330 + 128; at(card["wrote"], sans(92, "bold"), MARGIN, y); y += 104; at(card["quote_head"], sans(62), MARGIN, y, "body")
        for s in card["quote"]: y += 112; at(s, sans(92, "bold"), MARGIN, y)
        y += 128; q = card["print"]; at(q["head"], sans(62), MARGIN, y, "body"); y += 32; im_ = Image.open(BytesIO(pictures[q["cut"] + ".png"])).convert("RGB")
        for a, b, c_, d in q["marks"]: im_.paste(ImageChops.multiply(im_.crop((a, b, c_, d)), Image.new("RGB", (c_ - a, d - b), (255, 226, 122))), (a, b))
        f_ = (SPAN - 80) / max(r[2] - r[0] for r in q["rows"]); step_ = max(round((r[3] - r[1]) * f_) for r in q["rows"]) + 12; box = [MARGIN, y, MARGIN + SPAN, y + step_ * len(q["rows"]) + 40]
        pen.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=STYLE["line"]); pen.rectangle((box[0] + 4, box[1] + 4, box[2] - 5, box[3] - 5), fill="white")
        for i, r in enumerate(q["rows"]): s_ = im_.crop(r); image.paste(s_.resize((round(s_.width * f_), round(s_.height * f_)), Image.Resampling.LANCZOS), (MARGIN + 40, y + 26 + step_ * i))
        marks.append(dict(name="the print", box=box)); y = box[3] + 186; w = at(card["open"], sans(190, "bold"), MARGIN, y, "emphasis")
        for i, s in enumerate(card["open_says"]): at(s, sans(80), MARGIN + w + 60, y - 74 + 96 * i, "body", SPAN - w - 60)
        y += 74
        if y > low + 14: raise _DoesNotFit(f"the pieces have no room, {y} of {low}")
    elif card["kind"] == "ledger":
        half = MARGIN + 1520
        px = 250
        while any(serif(px).getlength(b) > MARGIN + SPAN - half - 10 for _, b in card["rows"]):
            px -= 2
        step = min(250, (low - 90 - top - 50) // len(card["rows"]))
        if step < px:
            raise _DoesNotFit(f"the rows have no room, {step} a line")
        for i, (a, b) in enumerate(card["rows"]):
            y, own = top + 50 + i * step, i == len(card["rows"]) - 1
            pen.rectangle((MARGIN, y - (5 if own else 2), MARGIN + SPAN - 1, y + (4 if own else 1)), fill=STYLE["ink" if own else "line"])
            left, right = _Text(a, sans(92), half - MARGIN - 40, "a thing"), _Text(b, serif(px), MARGIN + SPAN - half, "whose it is")
            base = y + round(step * .5 + px * .26)
            left.paint(pen, lines, MARGIN, base - left.first_baseline, "ink" if own else "body")
            right.paint(pen, lines, half, base - right.first_baseline, "ink" if own else "emphasis")
    elif card["kind"] == "papers":
        blocks, top = [], top + (64 if card.get("number") else 0)
        if card.get("route"):                                                          # three stops in a row with arrows between them, the end under them, larger than anything else
            r_, y0 = card["route"], top + 110
            faces = [[_Text(s["place"], sans(104, "bold"), 860, "a stop"), _Text(s["who"], sans(74), 860, "who"), _Text(s["sum"], serif(118), 860, "a sum", figures=True) if s["sum"] else None] for s in r_["stops"]]
            wide = [max(q.width for q in f if q) for f in faces]
            space = (SPAN - sum(wide)) // 2
            if space < 230:
                raise _DoesNotFit(f"the stops have no room, {space}")
            x, deep = MARGIN, 0
            for i, (place, who, usd) in enumerate(faces):
                z = y0 + 84
                place.paint(pen, lines, x, z - place.first_baseline, "ink")
                who.paint(pen, lines, x, z + 108 - who.first_baseline, "body")
                if usd:
                    usd.paint(pen, lines, x, z + 262 - usd.first_baseline, "ink")
                if i < 2:
                    a, b = x + wide[i] + 46, x + wide[i] + space - 46
                    pen.line((a, y0 + 46, b - 40, y0 + 46), fill=STYLE["muted"], width=9)
                    pen.polygon(((b - 46, y0 + 16), (b, y0 + 46), (b - 46, y0 + 76)), fill=STYLE["muted"])
                    marks.append(dict(name="an arrow", box=[a, y0 + 16, b, y0 + 76]))
                x += wide[i] + space
            y0, x = y0 + 400, MARGIN + sum(wide[:2]) + 2 * space + 60                      # the last arrow falls from the last stop
            pen.line((x, y0, x, y0 + 130), fill=STYLE["accent"], width=11)
            pen.polygon(((x - 38, y0 + 122), (x, y0 + 184), (x + 38, y0 + 122)), fill=STYLE["accent"])
            marks.append(dict(name="an arrow", box=[x - 38, y0, x + 38, y0 + 184]))
            large = next(n for n in range(360, 150, -2) if serif(n).getlength(r_["end"]) <= SPAN - 8)
            end = _Text(r_["end"], serif(large), SPAN, "the end of the way")
            y0 += 236
            end.paint(pen, lines, MARGIN, y0, "emphasis")
            top = y0 + end.height
        if card.get("years"):
            q = card["years"]
            y0, base, slot = top + 70, top + 70 + q["tall"], SPAN / len(q["bars"])
            most = q["bars"][-1][1]
            for i, (year, usd) in enumerate(q["bars"]):
                last, x = i == len(q["bars"]) - 1, MARGIN + round(i * slot)
                box = [x, base - round(q["tall"] * usd / most), x + round(slot * .78), base]
                pen.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=STYLE["accent"] if last else STYLE["muted"])
                marks.append(dict(name="a bar", box=box))
                w = _Text(str(year), sans(54, "bold" if last else "regular"), 200, "a year")
                w.paint(pen, lines, round((box[0] + box[2] - w.width) / 2), base + 26, "emphasis" if last else "body")
                if year == q["before"][0]:
                    w = _Text(q["before"][1], sans(76, "bold"), 700, "the highest year before")
                    w.paint(pen, lines, round((box[0] + box[2] - w.width) / 2), box[1] - w.height - 24, "ink")
            pen.rectangle((MARGIN, base, MARGIN + SPAN - 1, base + 3), fill=STYLE["line"])
            free = SPAN - round(slot) - 60
            large = next(n for n in range(390, 200, -2) if serif(n).getlength(q["number"]) <= free)
            w = _Text(q["number"], serif(large), free, "the last bar's sum", figures=True)
            w.paint(pen, lines, MARGIN - 4, y0 - 20, "emphasis")
            at = y0 - 20 + w.height + 50
            w = _Text(q["said"], sans(88), free, "what the last bar is")
            w.paint(pen, lines, MARGIN, at, "ink")
            at += w.height
            w = _Text(q["same"], sans(66), free, "what the small bars are")                  # over the small ones and over the highest one's sum
            low_ = base - round(q["tall"] * max(u for _, u in q["bars"][:-1]) / most) - 24 - 76 - 70 - w.height
            if at + 120 > low_:
                raise _DoesNotFit("the words over the small bars have no room")
            w.paint(pen, lines, MARGIN, low_, "body")
            top = base + 100
        if card.get("both_bars"):
            q, y0 = card["both_bars"], top + 70
            edge = MARGIN + round(SPAN * (q["whole"] - q["part"]) / q["whole"])
            for i, head in enumerate(q["heads"]):
                w = _Text(head, sans(88, "bold"), SPAN, "over a bar")
                w.paint(pen, lines, MARGIN, y0 + 70 - w.first_baseline, "ink")
                a = y0 + 116
                for name, box, color, words in ((("the rest", [MARGIN, a, edge - 5, a + q["thick"]], STYLE["muted"], q["names"][0]), ("the part", [edge + 5, a, MARGIN + SPAN, a + q["thick"]], STYLE["accent"], q["names"][1])) if not i else (("the whole again", [MARGIN, a, MARGIN + SPAN, a + q["thick"] + 110], STYLE["ink"], q["inside"]),)):
                    pen.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=color)
                    marks.append(dict(name=name, box=box))
                    size, step = (92, 0) if not i else (next(n for n in range(120, 90, -1) if max(serif(n).getlength(s) for s in words) <= SPAN - 88), 146)
                    for k, s in enumerate(words if i else [words]):
                        w = _Text(s, serif(size) if i else sans(size, "bold"), box[2] - box[0] - 60, "in a bar")
                        w.paint(pen, lines, box[0] + 44, box[1] + (box[3] - box[1]) // 2 + 32 + round((k - (len(words) - 1) / 2) * step if i else 0) - w.first_baseline, "paper")
                y0 = a + q["thick"] + 110 * i
                if not i:                                                              # about the part, right under it
                    for k, s in enumerate(q["said"]):
                        w = _Text(s, sans(70), MARGIN + SPAN - edge, "under the part")
                        w.paint(pen, lines, edge + 5, y0 + 88 + 84 * k - w.first_baseline, "body")
                    y0 += 88 + 84 * len(q["said"]) + 10
            top = y0 + 30
        if card.get("two"):                                                            # each number with its words over and under it, both on one line
            faces = [(_Text(q["before"], sans(80), 1500, "before a number"), _Text(q["number"], serif(card["two_size"]), 1500, "a number", figures=True), _Text(q["after"], sans(88, "bold"), 1500, "what is counted")) for q in card["two"]]
            wide = [max(f.width for f in q) for q in faces]
            if sum(wide) + 200 > SPAN:
                raise _DoesNotFit(f"the two numbers have no room, {sum(wide)}")
            y0 = top + 60
            for x, (before, number, after) in zip((MARGIN, MARGIN + SPAN - round(wide[1])), faces):
                base = y0 + 96 + round(card["two_size"] * .74)
                before.paint(pen, lines, x, y0 + 60 - before.first_baseline, "body")
                number.paint(pen, lines, x - 4, base - number.first_baseline, "emphasis")
                after.paint(pen, lines, x, base + 128 - after.first_baseline, "ink")
            top = y0 + 96 + round(card["two_size"] * .74) + 128 + 30
        if card.get("share"):
            q = card["share"]
            edge = MARGIN + round(SPAN * q["part"] / q["whole"])
            for name, box, color in (("the part", [MARGIN, top + 56, edge - 8, top + 175], STYLE["accent"]), ("the rest", [edge, top + 56, MARGIN + SPAN - 1, top + 175], PALE)):
                pen.rectangle(box, fill=color)
                marks.append(dict(name=name, box=box))
            for x, words, color in zip((MARGIN, edge), q["said"], ("emphasis", "body")):
                last = put(words, sans(72, "medium" if color == "emphasis" else "regular"), x, top + 205, color, SPAN if x > MARGIN else edge - MARGIN - 20)
            top = last + 20
        if card.get("twins"):
            q, k, between = card["twins"], card["twins"]["scale"], 190
            head, x = _Text(q["label"], sans(88, "bold"), SPAN, "over the two numbers"), MARGIN

            def framed(n, size, marks_=()):
                data = pictures[n + ".png"]
                piece = marked(data, marks_, *Image.open(BytesIO(data)).size)
                piece = piece.resize((round(piece.width * size), round(piece.height * size)), Image.Resampling.LANCZOS)
                im = Image.new("RGB", (piece.width + 60, piece.height + 32), "white")
                im.paste(piece, (30, 16))
                return im
            lead, two = framed(q["lead"]["cut"], q["lead"]["scale"]), [framed(s["cut"], k, s["marks"]) for s in q["two"]]
            low -= head.height + 40 + lead.height + 30 + sum(im.height for im in two) + between + 50
            pen.rectangle((MARGIN, low - 60, MARGIN + SPAN - 1, low - 57), fill=STYLE["line"])
            head.paint(pen, lines, MARGIN, low, "ink")
            y0, places = low + head.height + 40, []
            for n, im in [(q["lead"]["cut"], lead)] + [(s["cut"], im) for s, im in zip(q["two"], two)]:
                pen.rectangle((x, y0, x + im.width + 7, y0 + im.height + 7), fill=STYLE["line"])
                image.paste(im, (x + 4, y0 + 4))
                marks.append(dict(name=n, box=[x, y0, x + im.width + 7, y0 + im.height + 7]))
                places.append([x + 34, y0, y0 + im.height + 7, x + im.width + 7])
                y0 += im.height + (30 if n == q["lead"]["cut"] else between)
            middle = lambda i, c: round(places[i + 1][0] + (c[1] + c[2]) / 2 * k)
            (up, down), a, b = (s["letters"] for s in q["two"]), places[1][2], places[2][1]
            for c, d in zip([c for c in up if c[0].isdigit()], [d for d in down if d[0].isdigit()]):
                line = [middle(0, c), a + 10, middle(1, d), b - 10]
                pen.line(line, fill=STYLE["muted"], width=7)
                marks.append(dict(name="a tie", box=[min(line[0], line[2]) - 3, line[1], max(line[0], line[2]) + 4, line[3]], digits=[c[0], d[0]]))
            [point] = [c for c in up if c[0] == "."]
            z = middle(0, point)
            pen.ellipse((z - 21, a + 46, z + 21, a + 88), fill=STYLE["accent"])
            marks.append(dict(name="the point", box=[z - 21, a + 46, z + 21, a + 88]))
            for s, (_, u, d, r) in zip(q["two"], places[1:]):                              # who says it, beside its number
                said = [_Text(w, sans(88, "bold"), MARGIN + SPAN - r - 50, "who says it") for w in s["said"]]
                v = (u + d) // 2 - (104 * len(said)) // 2 + 6
                for w in said:
                    w.paint(pen, lines, r + 50, v, "ink")
                    v += 104
            low -= 60
        if card.get("unnamed"):
            q, gap_, step_ = card["unnamed"], 110, 84
            wide = [round((SPAN - gap_) * x / sum(q["usd"])) for x in q["usd"]]
            step = (wide[1] + 8) / q["across"]
            tall, deep = round(step * q["down"]) - 8, step_ * max(map(len, q["said"]))
            head = _Text(q["head"], sans(88, "bold"), SPAN, "over the two givers")
            low -= 140 + 110 + 290 + deep + 50 + tall + 40
            pen.rectangle((MARGIN, low - 60, MARGIN + SPAN - 1, low - 57), fill=STYLE["line"])
            head.paint(pen, lines, MARGIN, low, "ink")
            low += 140
            for i, x in enumerate((MARGIN, MARGIN + wide[0] + gap_)):
                name, usd = _Text(q["names"][i], sans(100, "bold"), wide[i], "a giver"), _Text(q["sums"][i], serif(230), wide[i] + 40, "a sum", figures=True)
                name.paint(pen, lines, x, low + 80 - name.first_baseline, "ink")
                usd.paint(pen, lines, x - 4, low + 110 + 222 - usd.first_baseline, "emphasis" if i else "ink")
                for k, line in enumerate(q["said"][i]):
                    line = _Text(line, sans(q["size"]), wide[i] + (gap_ - 40 if not i else 0), "about a giver")
                    line.paint(pen, lines, x, low + 400 + 62 + k * step_ - line.first_baseline, "body")
            y0, x = low + 110 + 290 + deep + 50, MARGIN + wide[0] + gap_
            pen.rectangle((MARGIN, y0, MARGIN + wide[0] - 1, y0 + tall - 1), fill=STYLE["muted"])
            marks.append(dict(name="the named one", box=[MARGIN, y0, MARGIN + wide[0], y0 + tall]))
            side = round(step) - 8
            for n in range(q["across"] * q["down"]):                                   # an empty square for everybody
                a, b = x + round(n % q["across"] * step), y0 + round(n // q["across"] * step)
                pen.rectangle((a, b, a + side - 1, b + side - 1), outline=STYLE["accent"], width=5)
            marks.append(dict(name="the unnamed", box=[x, y0, x + wide[1], y0 + tall], step=step, side=side))
            low -= 60 + 140
        if card.get("squares"):
            q = card["squares"]
            said, side = _Text(q["said"], sans(92, "bold"), SPAN, "what is counted"), 108
            step = (SPAN - side) / (q["all"] - 1)
            low -= said.height + 40 + side + 30
            pen.rectangle((MARGIN, low - 50, MARGIN + SPAN - 1, low - 47), fill=STYLE["line"])
            said.paint(pen, lines, MARGIN, low, "ink")
            for n in range(q["all"]):
                x, y0 = MARGIN + round(n * step), low + said.height + 40
                pen.rectangle((x, y0, x + side - 1, y0 + side - 1), fill=STYLE["accent"] if n < q["filled"] else PALE)
                marks.append(dict(name="a square", box=[x, y0, x + side, y0 + side]))
            low -= 50
        if card.get("found"):                                                          # its number, the thing beside it, the place at the right edge
            q, step = card["found"], 196
            said = _Text(q["said"], sans(92, "bold"), SPAN, "over the rows")
            low -= step * len(q["rows"]) + 40 + said.height + 20
            pen.rectangle((MARGIN, low - 60, MARGIN + SPAN - 1, low - 57), fill=STYLE["line"])
            said.paint(pen, lines, MARGIN, low, "ink")
            for i, r in enumerate(q["rows"]):
                base = low + said.height + 40 + i * step + step // 2 + 36
                number, what, where = _Text(str(i + 1), serif(150), 200, "a number", figures=True), _Text(r["what"], sans(100, "bold"), 1200, "a thing"), _Text(r["where"], sans(92, "medium"), 1560, "a place")
                number.paint(pen, lines, MARGIN, base + 12 - number.first_baseline, "emphasis")
                what.paint(pen, lines, MARGIN + 160, base - what.first_baseline, "ink")
                where.paint(pen, lines, MARGIN + SPAN - round(where.width), base - where.first_baseline, "emphasis")
            low -= 100
        if card.get("counts"):                                                         # a row each, a thin line over it, the number at the right edge
            step = 232
            low -= step * len(card["counts"]) + 20
            for i, (a, n) in enumerate(card["counts"]):
                y0 = low + i * step
                pen.rectangle((MARGIN, y0, MARGIN + SPAN - 1, y0 + 2), fill=STYLE["line"])
                what, many = _Text(a, sans(96, "bold"), SPAN - 500, "what is counted"), _Text(f"{n:,}", serif(200), 480, "a count", figures=True)
                base = y0 + step // 2 + 66
                what.paint(pen, lines, MARGIN, base - 30 - what.first_baseline, "ink")
                many.paint(pen, lines, MARGIN + SPAN - round(many.width), base - many.first_baseline, "emphasis")
            low -= 40
        if card.get("tally"):                                                          # two numbers side by side at the foot, what they count beside them
            a, b = (_Text(str(n), serif(300), 500, "a count", figures=True) for n in card["tally"]["numbers"])
            words = [_Text(x, sans(92, "bold"), 1900, "what is counted") for x in card["tally"]["said"]]
            deep = max(a.height, 116 * len(words))
            low -= deep + 30
            pen.rectangle((MARGIN, low - 50, MARGIN + SPAN - 1, low - 47), fill=STYLE["line"])
            a.paint(pen, lines, MARGIN, low + (deep - a.height) // 2, "ink")
            x = MARGIN + a.width + 70
            y0 = low + deep // 2
            pen.line((x, y0, x + 170, y0), fill=STYLE["muted"], width=9)
            pen.polygon(((x + 164, y0 - 30), (x + 216, y0), (x + 164, y0 + 30)), fill=STYLE["muted"])
            b.paint(pen, lines, x + 216 + 70, low + (deep - b.height) // 2, "emphasis")
            at, y0 = x + 216 + 70 + b.width + 120, low + (deep - 116 * len(words)) // 2 + 92
            for w in words:                                                            # one step from line to line
                w.paint(pen, lines, at, y0 - w.first_baseline, "ink")
                y0 += 116
            low -= 50
        for b in card["blocks"]:
            large = next((n for n in range(210, 179, -1) if serif(n).getlength(b["big"]) <= SPAN - 8), 180)      # words a few letters too long get slightly smaller letters
            two = serif(large).getlength(b["big"]) > SPAN
            head, pics = _Text(b["big"], serif(210 if two else large), SPAN, "large words", 2 if two else 1) if b["big"] else None if b["bare"] else _Text(b["label"], sans(b["size"], "bold"), SPAN, "a label"), []
            wide = lambda q: max(r[2] - r[0] for r in q["pieces"]) if q["pieces"] else Image.open(BytesIO(pictures[q["cut"] + ".png"])).width
            k = min([b["scale"]] + [(SPAN - 8 - 60 * bool(q["pieces"])) / wide(q) for q in b["cuts"]])        # one scale for the whole block
            for q in b["cuts"]:
                if b["own"]:                                                           # the paper alone: a head may be smaller than the line it stands over
                    k = min(b["own"][q["cut"]], (SPAN - 8 - 60 * bool(q["pieces"])) / wide(q))
                data = pictures[q["cut"] + ".png"]
                who = _Text(q["who"], sans(66), SPAN, "who says it") if q["who"] else None
                whole = marked(data, q["marks"], *Image.open(BytesIO(data)).size) if not q["ground"] else on_color(data, q["marks"], q["ground"])
                for i, r in enumerate(q["pieces"] or [[0, 0, *whole.size]]):
                    side, air = (30, 16) if q["pieces"] else (0, 0)
                    piece = whole.crop(r).resize((round((r[2] - r[0]) * k), round((r[3] - r[1]) * k)), Image.Resampling.LANCZOS)
                    im = Image.new("RGB", (piece.width + 2 * side, piece.height + 2 * air), q.get("air", "white"))
                    im.paste(piece, (side, air))
                    if i in q["beside"] or not i and q["cut"] in b["beside"]:                  # in one row with the piece before it
                        pics[-1].append((q["cut"], im, None, None if i else who))
                        if sum(x[1].width + 30 for x in pics[-1]) - 22 > SPAN:
                            raise _DoesNotFit("the pieces of one row are too wide")
                    else:
                        pics.append([(q["cut"], im, None, None if i else who)])
                if q["source"]:                                                        # the name of the paper, small and grey under its cut
                    pics[-1][-1] = (*pics[-1][-1][:2], _Text(q["source"], sans(66), SPAN, "the name of a paper"), pics[-1][-1][3])
            over = 0 if b["bare"] else 44 if b["big"] else 36
            deep = 0 if b["bare"] else head.height if b["big"] or b["size"] == 84 else round(b["size"] * .98)                     # the same room under every label, with or without a letter that hangs
            after = [_Text(x, serif(112) if x[0] == "“" else sans(80), SPAN, "words between two papers") for x in b["then"]]
            blocks.append((b, head, pics, after, deep, sum(w.height + 24 for w in after) + (64 if after else 0) + deep + over + sum(max(x[1].height for x in row) + 8 + (row[-1][2].height + 22 if row[-1][2] else 0) + 96 * any(x[3] for x in row) for row in pics) + 22 * (len(pics) - 1) + (22 + 326 + 112 * bool(b["total"]) if b["gifts"] else 0) + 104 * bool(b["under"])))
        gap = (low - top - sum(q[5] for q in blocks)) // len(blocks)
        if gap < 90:
            raise _DoesNotFit(f"the papers have no room, {gap}")
        y = top + gap // 2
        for i, (b, head, pics, after, deep, tall) in enumerate(blocks):
            if i or card.get("number"):
                pen.rectangle((MARGIN, y - gap // 2 - 2, MARGIN + SPAN - 1, y - gap // 2 + 1), fill=STYLE["line"])
            if head:
                head.paint(pen, lines, MARGIN, y, "emphasis" if b["big"] else "ink")
            z = y + deep + (0 if b["bare"] else 44 if b["big"] else 36)
            if b["under"]:                                                            # one line under the label, before the cuts
                w = _Text(b["under"], sans(76), SPAN, "under a label")
                w.paint(pen, lines, MARGIN, z + 54 - w.first_baseline, "body")
                z += 104
            for row in pics:
                x, high, source = MARGIN, max(q[1].height for q in row), row[-1][2]
                z += 96 * any(q[3] for q in row)
                for name, im, _, who in row:
                    if who:
                        who.paint(pen, lines, x + 4, z - 28 - who.first_baseline, "body")
                    t0 = z + (high - im.height) // 2
                    pen.rectangle((x, t0, x + im.width + 7, t0 + im.height + 7), fill=STYLE["line"])
                    image.paste(im, (x + 4, t0 + 4))
                    marks.append(dict(name=name, box=[x, t0, x + im.width + 7, t0 + im.height + 7]))
                    x += im.width + 30
                z += high + 30
                if source:
                    source.paint(pen, lines, MARGIN, z, "body")
                    z += source.height + 22
            for i, (usd, day) in enumerate(b["gifts"]):                                # equal places from the left edge
                x = MARGIN + round(i * SPAN / len(b["gifts"]))
                usd = _Text(usd, serif(180), round(SPAN / len(b["gifts"])) - 40, "a gift", figures=True)
                usd.paint(pen, lines, x, z + 164 - usd.first_baseline, "emphasis")
                day = _Text(day, sans(84), round(SPAN / len(b["gifts"])) - 40, "its day")
                day.paint(pen, lines, x + 6, z + 288 - day.first_baseline, "ink")
            if b["total"]:
                w = _Text(b["total"], sans(76), SPAN, "what it came to")
                w.paint(pen, lines, MARGIN + 6, z + 412 - w.first_baseline, "body")
            z += 64 - 22
            for w in after:
                w.paint(pen, lines, MARGIN, z, "ink")
                z += w.height + 24
            y += tall + gap
    elif card["kind"] == "days":
        gap = 60
        side = (SPAN - 4 * gap) // 5
        note = _Text(card["line"], sans(122, "bold"), SPAN, "the line")
        room = low - top - 2 * side - gap - note.height
        if room < 260:
            raise _DoesNotFit(f"the squares have no room, {room}")
        y = top + room // 3
        for i, year in enumerate(card["years"]):
            x, t0 = MARGIN + i % 5 * (side + gap), y + i // 5 * (side + gap)
            pen.rectangle((x, t0, x + side - 1, t0 + side - 1), fill=STYLE["accent"])
            w = _Text(str(year), serif(150), side - 80, "a year", figures=True)
            w.paint(pen, lines, x + (side - w.width) // 2, t0 + (side - w.height) // 2, "paper")
            marks.append(dict(name="a day", box=[x, t0, x + side, t0 + side]))
        note.paint(pen, lines, MARGIN, y + 2 * side + gap + room // 3, "ink")
    elif card["kind"] == "blacked":
        thick, most = 250, max(b["usd"] for b in card["bars"])
        blocks = [(_Text(b["number"], serif(300), 2000, "a sum", figures=True), _Text(b["year"], sans(112, "bold"), 900, "its year")) for b in card["bars"]]
        tall = [a.height + 46 + thick for a, _ in blocks]
        gap = (low - top - sum(tall)) // 3
        if gap < 70:
            raise _DoesNotFit(f"the bars have no room, {gap}")
        gap, y = min(gap, 130), top + min(gap, 110)
        for b, (a, d), h in zip(card["bars"], blocks, tall):
            a.paint(pen, lines, MARGIN, y, "ink")
            d.paint(pen, lines, MARGIN + a.width + 70, y + a.first_baseline - d.first_baseline, "body")
            t0, wide, black = y + a.height + 46, round(b["usd"] / most * SPAN), round(b["black"] / most * SPAN)
            pen.rectangle((MARGIN, t0, MARGIN + wide - 1, t0 + thick - 1), fill=PALE)
            pen.rectangle((MARGIN, t0, MARGIN + black - 1, t0 + thick - 1), fill=STYLE["ink"])
            marks.append(dict(name="a bar", box=[MARGIN, t0, MARGIN + wide, t0 + thick], black=[MARGIN, t0, MARGIN + black, t0 + thick]))
            inside = sans(104, "bold").getlength(b["said"]) < black - 160
            w = _Text(b["said"], sans(104, "bold") if inside else sans(92), SPAN - (0 if inside else wide + 50), "the black part")
            mid = t0 + (thick - w.height) // 2
            if inside:                                                                             # white words on the black, as part of the bar
                w.paint(pen, lines, MARGIN + 80, mid, "paper")
            else:
                w.paint(pen, lines, MARGIN + wide + 50, mid, "body")
            y += h + gap
    elif card["kind"] == "purse":
        gap, column = 120, (SPAN - 120) // 2
        px = 380
        while any(serif(px).getlength(q["number"]) > column - 20 for q in card["sums"]):
            px -= 2
        two = [(_Text(q["name"], sans(112, "bold"), column, "whom it is for"), _Text(q["number"], serif(px), column, "a sum", figures=True), _Text(q["said"], sans(80), column, "what it is", 3)) for q in card["sums"]]
        tall = max(a.height + 66 + b.height + 62 + d.height for a, b, d in two)
        small = next((q for q in range(104, 87, -1) if sans(q).getlength(card["note"][0]) <= SPAN - 4), 88)
        note = [_Text(x, sans(128, "bold") if i else sans(small), SPAN, "what the articles leave out") for i, x in enumerate(card["note"])]
        room = low - top - tall - sum(q.height for q in note) - 44
        if room < 200:
            raise _DoesNotFit(f"the sums have no room, {room}")
        y = top + min(110, room // 3)
        for i, (a, b, d) in enumerate(two):
            x = MARGIN + i * (column + gap)
            a.paint(pen, lines, x, y, "ink")
            b.paint(pen, lines, x, y + a.height + 66, "emphasis")
            d.paint(pen, lines, x, y + a.height + 66 + b.height + 62, "body")
        pen.rectangle((MARGIN + column + gap // 2 - 2, y, MARGIN + column + gap // 2 + 1, y + tall), fill=STYLE["line"])
        z = low - (low - y - tall - sum(q.height for q in note) - 44) // 2 - sum(q.height for q in note) - 44
        for q, tone in zip(note, ("ink", "emphasis")):
            q.paint(pen, lines, MARGIN, z, tone)
            z += q.height + 44
    elif card["kind"] == "seats":
        note = _Text(card["note"], sans(88), SPAN, "the sentence", 2)
        low -= note.height
        note.paint(pen, lines, MARGIN, low, "ink")
        low -= 84
        size_ = [Image.open(BytesIO(pictures[q["cut"] + ".png"])).size for q in card["cuts"]]
        k = (SPAN - 8) / max(w for w, _ in size_)                                               # one scale for both
        for q, (w, h) in reversed(list(zip(card["cuts"], size_))):
            im = marked(pictures[q["cut"] + ".png"], q["marks"], round(w * k), round(h * k) + 1)
            low -= im.height + 7
            pen.rectangle((MARGIN, low, MARGIN + im.width + 7, low + im.height + 7), fill=STYLE["line"])
            image.paste(im, (MARGIN + 4, low + 4))
            marks.append(dict(name=q["cut"], box=[MARGIN, low, MARGIN + im.width + 7, low + im.height + 7]))
            cap = _Text(q["caption"], sans(80, "bold"), SPAN, "caption")
            low -= 34 + cap.height
            cap.paint(pen, lines, MARGIN, low, "ink")
            low -= 74
        n, tall, under_ = len(card["seats"]), 0, []
        pitch, half = SPAN / n, 0
        for i, s in enumerate(card["seats"]):
            if s:
                a, b = (_Text(x, sans(px, w), round(pitch * 4) - 50, "a name") for x, px, w in ((s["name"], 100, "bold"), (s["said"], 80, "regular")))
                under_.append((i, s, a, b))
        up, down = max(a.first_baseline for *_, a, _ in under_), max(b.height - b.first_baseline for *_, b in under_)                # all names on one line, all posts on one line
        tall = up + 118 + down
        high = min(560, low - top - 60 - 44 - tall)
        if high < 420:
            raise _DoesNotFit(f"the figures are too small, {round(high)}")
        air = (low - top - high - 44 - tall) / 2
        floor = round(top + air + high)
        for i, s in enumerate(card["seats"]):
            tone = {"accent": STYLE["accent"], "ink": STYLE["ink"]}[s["tone"]] if s else PALE
            marks.append(dict(name="a figure", tone=s["tone"] if s else "pale", box=person(pen, MARGIN + high * .17 + i * (SPAN - 2 * high * .17) / (n - 1), floor, high, tone)))
        for i, s, a, b in under_:
            x = round(MARGIN + i * (SPAN - 2 * high * .17) / (n - 1))
            a.paint(pen, lines, x, floor + 44 + up - a.first_baseline, "ink")
            b.paint(pen, lines, x, floor + 44 + up + 118 - b.first_baseline, "emphasis" if s["tone"] == "accent" else "body")
    elif card["kind"] == "few":
        big, of = _Text(card["total"], serif(430), SPAN, "all of them", figures=True), _Text(card["of"], sans(116, "bold"), SPAN, "what they are")
        big.paint(pen, lines, MARGIN, top, "ink")
        y = top + big.height + 46
        of.paint(pen, lines, MARGIN, y, "ink")
        y += of.height + 76
        pen.rectangle((MARGIN, y - 2, MARGIN + SPAN - 1, y + 1), fill=STYLE["line"])
        y += 64
        n = _Text(card["few"], serif(640), 700, "the few", figures=True)
        n.paint(pen, lines, MARGIN, y, "emphasis")
        left = MARGIN + n.width + 90
        a, b = _Text(card["do"], sans(150, "bold"), MARGIN + SPAN - left, "what they do"), _Text(card["then"], sans(132, "bold"), MARGIN + SPAN - left, "who they are for")
        z = y + (n.height - a.height - 56 - b.height) // 2
        a.paint(pen, lines, left, z, "emphasis")
        b.paint(pen, lines, left, z + a.height + 56, "ink")
        y += n.height + 90
        for r in card["rows"]:
            pen.rectangle((MARGIN, y - 2, MARGIN + SPAN - 1, y + 1), fill=STYLE["line"])
            when, who_, usd = _Text(r["when"], sans(84), 460, "a month"), _Text(r["who"], sans(88, "bold"), 1500, "a firm"), _Text(r["usd"], sans(88), 700, "a sum", figures=True)
            for q, x in ((when, MARGIN), (who_, MARGIN + 500), (usd, MARGIN + SPAN - usd.width)):
                q.paint(pen, lines, x, y + 92 - q.first_baseline, "body" if q is when else "ink")
            y += 130
        pen.rectangle((MARGIN, y - 2, MARGIN + SPAN - 1, y + 1), fill=STYLE["line"])
        if y > low - 90:
            raise _DoesNotFit(f"the rows are too full by {y + 90 - low}")
    elif card["kind"] == "votes":
        blocks = [(_Text(v["number"], serif(660), SPAN, "a vote", figures=True), _Text(v["said"], sans(118, "bold"), SPAN, "what it did"), _Text(v["day"], sans(96), SPAN, "its day")) for v in card["votes"]]
        tall = [a.height + 58 + b.height + 26 + d.height for a, b, d in blocks]
        gap = (low - top - sum(tall)) / 2
        if gap < 90:
            raise _DoesNotFit(f"the votes are too full by {round(180 - 2 * gap)}")
        y = top
        for i, (a, b, d) in enumerate(blocks):
            if i:
                pen.rectangle((MARGIN, round(y - gap / 2) - 2, MARGIN + SPAN - 1, round(y - gap / 2) + 1), fill=STYLE["line"])
            a.paint(pen, lines, MARGIN, round(y), "ink")
            b.paint(pen, lines, MARGIN, round(y) + a.height + 58, "ink")
            d.paint(pen, lines, MARGIN, round(y) + a.height + 58 + b.height + 26, "body")
            y += tall[i] + gap
    elif card["kind"] == "halves":
        if card["accent"]:
            px = 92
            while px > 78 and sans(px, "bold").getlength(card["accent"]) > SPAN - 4:
                px -= 1
            said = _Text(card["accent"], sans(px, "bold"), SPAN, "the line in the accent")
            low -= said.height
            said.paint(pen, lines, MARGIN, low, "emphasis")
            low -= 70
        wide = (SPAN - 120) // 2 if card["beside"] else SPAN

        def box(q):
            """What of the cut is shown: the lines asked for, or all of it."""
            size = Image.open(BytesIO(pictures[q["cut"] + ".png"])).size
            return (min(b[0] for b in q["pieces"]), min(b[1] for b in q["pieces"]), max(b[2] for b in q["pieces"]), max(b[3] for b in q["pieces"])) if q["pieces"] else (0, 0, *size)
        broad = [max(box(q)[2] - box(q)[0] for q in h["cuts"]) for h in card["halves"]]
        scale = [(wide - 8 - 56) / (b if card["apart"] else max(broad)) for b in broad]                 # one text at one scale, two papers each at its own

        def half(h, x, y, paint):
            """One half from y down. Gives back where it ends."""
            k = scale[card["halves"].index(h)]
            for words, face, color, limit, gap in ((h["section"], sans(76 if card["apart"] else 66, "medium"), "body", 1, 26), (h["does"], sans(104 if card["beside"] else h["size"], "bold"), h["tone"], 4 if card["beside"] else 1, 0), (h["more"], sans(78), "body", 3 if card["beside"] else 1, 0)):
                if not words:
                    continue
                y += 32 if words == h["more"] else 0
                b = _Text(words, face, wide, "a half", limit)
                if paint:
                    b.paint(pen, lines, x, y, color)
                y += b.height + gap
            y += 40
            for q in h["cuts"]:
                im = marked(pictures[q["cut"] + ".png"], q["marks"], *Image.open(BytesIO(pictures[q["cut"] + ".png"])).size)
                im = im.crop(box(q))
                w, high = round(im.width * k), round(im.height * k)
                if paint:
                    pen.rectangle((x, y, x + w + 63, y + high + 67), fill=STYLE["line"])
                    pen.rectangle((x + 4, y + 4, x + w + 59, y + high + 63), fill="white")
                    image.paste(im.resize((w, high), Image.Resampling.LANCZOS), (x + 32, y + 34))
                    marks.append(dict(name=q["cut"], box=[x, y, x + w + 63, y + high + 67]))
                y += high + 68 + 22
            return y - 22
        y = top + 60
        tall = [half(h, 0, 0, False) for h in card["halves"]]
        if card["beside"]:
            if y + max(tall) > low:
                raise _DoesNotFit("the halves are too full")
            for i, h in enumerate(card["halves"]):
                half(h, MARGIN + i * (wide + 120), y, True)
            pen.rectangle((MARGIN + wide + 58, y, MARGIN + wide + 61, y + max(tall)), fill=STYLE["line"])
        else:
            gap = (low - y - sum(tall)) / 2
            if gap < 90:
                raise _DoesNotFit(f"the halves are too full by {round(180 - 2 * gap)}")
            half(card["halves"][0], MARGIN, y, True)
            between = round(gap * 1.24)                                                       # more room between the halves than under them
            y = y + tall[0] + between
            pen.rectangle((MARGIN, y - between // 2 - 2, MARGIN + SPAN - 1, y - between // 2 + 1), fill=STYLE["line"])
            half(card["halves"][1], MARGIN, y, True)
    elif card["kind"] == "pipe":
        many, end = len(card["stations"]), low
        w, tops, bodies = SPAN // many, [], []
        size = 260
        while max(serif(size).getlength(part) for s in card["stations"] for part in s["number"].split()[:1]) > w - 46:
            size -= 2
        for s in card["stations"]:
            head, *tail = s["number"].split()
            tops.append([_Text(head, serif(size), w - 30, "number", figures=True)] + ([_Text(" ".join(tail), sans(100, "bold"), w - 30, "unit")] if tail else []))
            bodies.append([[_Text(q[0], face, w, "station") for q in _Text(words, face, w - 44, "station", limit).lines] for words, face, limit in ((s["name"], sans(84, "bold"), 2), (s["more"], sans(68), 5))])
        over = max(sum(t.height for t in b) + 24 * (len(b) - 1) for b in tops) + 60
        under = max(104 * len(a) + 88 * len(b) for a, b in bodies) + 80
        r, half = 124, 66
        free = end - top - over - under - 2 * r
        if free < 160:
            raise _DoesNotFit("the stations have too many words")
        axis = top + round(free * .55) + over + r
        pen.rounded_rectangle((MARGIN, axis - half, MARGIN + SPAN - 1, axis + half), radius=half, fill=STYLE["ink"])
        for i, (numbers, (name, more)) in enumerate(zip(tops, bodies)):
            x, here, tone = MARGIN + i * w + w // 2, axis - r - 60, i == many - 1
            pen.ellipse((x - r, axis - r, x + r, axis + r), fill=STYLE["paper"], outline=STYLE["accent"] if tone else STYLE["ink"], width=38)
            if tone:
                pen.ellipse((x - 58, axis - 58, x + 58, axis + 58), fill=STYLE["accent"])
            for t in reversed(numbers):
                here -= t.height
                t.paint(pen, lines, x - t.width // 2, here, "emphasis" if tone else "ink")
                here -= 24
            base = axis + r + 60 + 62                                                      # every line in the middle of its station, one step from line to line
            for t in name:
                t.paint(pen, lines, x - t.width // 2, base - t.first_baseline, "emphasis" if tone else "ink")
                base += 104
            for t in more:
                t.paint(pen, lines, x - t.width // 2, base - 8 - t.first_baseline, "body")
                base += 88
            marks.append(dict(name=card["stations"][i]["name"], box=[x - r, axis - r, x + r, axis + r]))
    else:
        widths, last = WIDTHS[len(card["steps"])], len(card["steps"]) - 1

        def column(i, x, w, y, paint):
            """The words of a step under its board: the day, the number as wide as there is room, the words, who said them. Gives back where they end."""
            s = card["steps"][i]
            left, room, ink, soft = (x + 134, w - 134, "emphasis", "emphasis") if i == last else (x + 2, w - 46, "ink", "body")
            px = 190
            while s["number"] and serif(px).getlength(s["number"]) > room:
                px -= 2
            large = 97 if i == last else 82
            while max(sans(large, "bold").getlength(q) for q in s["words"].split()) > room:          # the longest word sets the size
                large -= 1
            for words, face, color, limit, gap in ((s["when"], sans(64, "medium"), soft, 1, 0), (s["number"], serif(px), ink, 1, 24), (s["words"], sans(large, "bold"), ink, 5, 28), (s["who"], sans(66, "medium"), soft, 5, 28)):
                if words:
                    b = _Text(words, face, room, "a step", limit)
                    if paint:
                        b.paint(pen, lines, left, y + gap, color)
                    y += gap + b.height
            return y
        floor = min(1720, low - (90 if "cut" in card else 0) - 120 - max(column(i, 0, w, 0, False) for i, w in enumerate(widths)))
        if floor < top + (560 if "cut" in card else 900):
            raise _DoesNotFit("the steps have too many words")
        x = MARGIN
        for i, w in enumerate(widths):
            s = card["steps"][i]
            column(i, x, w, floor + 120, True)
            if i == last:
                pen.rectangle((x, floor, x + 89, low - 40), fill=STYLE["accent"])                    # the door hangs down, dashes show where the floor was
                for a in range(x + 122, x + w, 100):
                    pen.rectangle((a, floor + 33, min(a + 59, x + w - 1), floor + 56), fill=STYLE["accent"])
                marks.append(dict(name="the open door", box=[x, floor, x + 89, low - 40]))
            else:
                pen.rectangle((x, floor, x + w - 15, floor + 89), fill=STYLE["ink"])
                marks.append(dict(name=s["when"], box=[x, floor, x + w - 15, floor + 89]))
            if i == last - 1:
                marks.append(dict(name="the person", box=person(pen, x + w * .58, floor, floor - top - (90 if "cut" in card else 190))))
            x += w
    return image, dict(lines=lines, marks=marks, size=1)
