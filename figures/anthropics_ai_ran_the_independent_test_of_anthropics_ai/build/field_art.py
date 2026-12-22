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
"pipe": stations on one pipe with a number at each, over a cut from the page where it ends.
Every count, date and word of a step comes from the tables."""
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from io import BytesIO
import json
import re
from pathlib import Path

from PIL import Image, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _fonts
from claim import curl, need, rows
from claim_art import marked

SIZE, MARGIN = 3000, 130
SPAN = SIZE - 2 * MARGIN
PALE = "#d9d3c5"
BAR = {"accent": STYLE["accent"], "ink": STYLE["ink"]}
WORD = {"accent": "emphasis", "ink": "ink"}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
WIDTHS = {5: (455, 520, 520, 560, 685)}


def spec(settings, tables, pictures):
    c, p = settings["card"], settings["picture"]
    need(bool(pictures) == ("cut" in c or p["kind"] in ("switches", "halves", "pairs")), "this card has no cut" if pictures else "the cut is missing")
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
    elif card["kind"] == "ledger":
        out += [f"{a}: {b}." for a, b in card["rows"]] + [card["cut"]["caption"] + ": “" + card["cut"]["reads"] + "”"]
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


def person(pen, x, floor, h):
    r, w = h * .13, h * .17
    pen.ellipse((x - r, floor - h, x + r, floor - h + 2 * r), fill=STYLE["ink"])
    pen.rounded_rectangle((x - w, floor - h * .70, x + w, floor - h * .30), radius=w * .8, fill=STYLE["ink"])
    for s in (-1, 1):
        pen.rounded_rectangle((x + s * w * .52 - w * .42, floor - h * .42, x + s * w * .52 + w * .42, floor), radius=w * .3, fill=STYLE["ink"])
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

    y, size = 125, 140
    while size > 130 and any(sans(size, "bold").getlength(x) > SPAN - 4 for x in card["title"]):      # a title a few letters too long gets a slightly smaller letter
        size -= 1
    for line in card["title"]:
        y = put(line, sans(size, "bold"), MARGIN, y) + 34
    if card["under"]:
        y = put(card["under"], sans(104), MARGIN, y + 14, "body")
    top = y
    y = HIGH - 115
    for line in reversed(card["foot"]):
        t = _Text(line, sans(72), SPAN, "foot")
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
