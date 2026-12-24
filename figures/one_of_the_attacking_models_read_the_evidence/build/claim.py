"""One short claim: its numbers from the tables, its card and its page. Everything is said in claim.json, nothing about a subject is said here.

number(settings, tables)   every number of claim.json, exact, as shown, and the rule in words
outputs(settings, tables, pictures, fonts)   CARD.png, ALT.txt, card.json, README.md, LIMITS.md, REPRODUCE.md, sources.tsv, tables/numbers.tsv

A number is one of
  {"table": T, "add": COLUMN, "where": W}       the sum of a column
  {"table": T, "count": "rows" or COLUMN}       how many rows, or how many different entries of a column
  {"table": T, "largest": COLUMN}, "smallest"   one entry
  {"table": T, "first": COLUMN}, "last"         the year of the earliest or latest date, shown as "year"
  {"plus": [a, b ...]}, {"less": [a, b ...]}    a and the others together, a without the others
  {"share": [a, b]}, {"times": [a, b]}          a as a part of b in percent, a divided by b
W names columns: "x" the same, ["x", "y"] one of them, {"from": a, "to": b} between, {"has": x} contains, {"not": x} is not, {"has not": x} does not contain.
"show" is "$", "$ million", "$0.0 million", "$0.00 million", the same with billion, all of them with £ or €, "0", "0%", "0.0%" or "0.0". "down": true cuts off instead of rounding, for "more than".
In a text {name} is the number as shown, {name:exact} every digit of it."""
import csv
from decimal import ROUND_DOWN, ROUND_HALF_UP, Decimal
from io import BytesIO, StringIO
import json
import re

import claim_art

SHOW = {"year": (1, "1", "{}"), "0": (1, "1", "{}"), "0%": (1, "1", "{}%"), "0.0%": (1, ".1", "{}%"), "0.0": (1, ".1", "{}")}
for sign in "$£€":
    SHOW[sign] = (1, "1", sign + "{}")
    for word, unit in (("million", 10**6), ("billion", 10**9)):
        for digits, step in (("", "1"), ("0.0", ".1"), ("0.00", ".01")):
            SHOW[f"{sign}{digits} {word}"] = (unit, step, sign + "{} " + word)
FILL = re.compile(r"\{([a-z][a-z0-9_]*)(:exact)?\}")


class Wrong(ValueError):
    pass


def need(ok, why):
    if not ok:
        raise Wrong(why)


def rows(data):
    csv.field_size_limit(10**9)
    return list(csv.DictReader(StringIO(data.decode("utf-8")), delimiter="\t", quoting=csv.QUOTE_NONE))


def fits(row, where):
    for column, want in where.items():
        need(column in row, f"no column {column}")
        have = row[column]
        if isinstance(want, str):
            ok = have == want
        elif isinstance(want, list):
            ok = have in want
        else:
            need(set(want) <= {"from", "to", "has", "not", "has not"} and want, f"unknown condition on {column}")
            no = want.get("not", [])
            ok = ("from" not in want or have >= want["from"]) and ("to" not in want or have[:len(want["to"])] <= want["to"]) and want.get("has", "").lower() in have.lower() \
                and have not in ([no] if isinstance(no, str) else no) and ("has not" not in want or want["has not"].lower() not in have.lower())
        if not ok:
            return False
    return True


def spoken(where):
    """A condition in words."""
    out = []
    for column, want in where.items():
        if isinstance(want, str):
            out.append(f"{column} is \"{want}\"")
        elif isinstance(want, list):
            out.append(f"{column} is one of " + ", ".join(f"\"{w}\"" for w in want))
        else:
            for k, v in want.items():
                out.append({"from": f"{column} from {v}", "to": f"{column} up to {v}", "has": f"{column} contains \"{v}\"", "has not": f"{column} does not contain \"{v}\"", "not": f"{column} is not " + (f"\"{v}\"" if isinstance(v, str) else "one of " + ", ".join(f"\"{w}\"" for w in v))}[k])
    return " and ".join(out)


def shown(value, spec):
    need(spec.get("show") in SHOW, f"unknown way to show a number: {spec.get('show')}")
    unit, step, form = SHOW[spec["show"]]
    if spec["show"] == "year":
        return str(int(value))
    v = (value / unit).quantize(Decimal(step), ROUND_DOWN if spec.get("down") else ROUND_HALF_UP)
    return ("-" if v < 0 else "") + form.format(f"{abs(v):,}")


def number(settings, tables):
    out, read = {}, {n: rows(d) for n, d in tables.items()}

    def get(name):
        need(name in settings["numbers"], f"no number called {name}")
        need(out.get(name) != "open", f"the number {name} is made from itself")
        if name in out:
            return out[name]["exact"]
        out[name], spec = "open", settings["numbers"][name]
        keys = set(spec) - {"show", "down", "where", "table"}
        need(len(keys) == 1 and set(spec) >= {"show"}, f"{name}: say one way to count it and how to show it")
        [way] = keys
        if way in ("plus", "less", "share", "times"):
            parts = [get(x) for x in spec[way]]
            need(len(parts) >= 2 and (way in ("plus", "less") or len(parts) == 2 and parts[1] > 0), f"{name}: needs two numbers")
            value = {"plus": sum(parts), "less": parts[0] - sum(parts[1:])}.get(way) if way in ("plus", "less") else parts[0] / parts[1] * (100 if way == "share" else 1)
            how = {"plus": " plus ", "less": " less ", "share": " as a part of ", "times": " divided by "}[way].join(spec[way])
        else:
            need(spec.get("table") in read, f"{name}: no table {spec.get('table')}")
            need(way in ("add", "count", "largest", "smallest", "first", "last") and (way in ("first", "last")) == (spec["show"] == "year"), f"{name}: unknown way to count, {way}")
            mine, column = [r for r in read[spec["table"]] if fits(r, spec.get("where", {}))], spec[way]
            need(mine, f"{name}: no row fits")
            need(column in mine[0] or (way, column) == ("count", "rows"), f"{name}: no column {column}")
            if way in ("first", "last"):
                need(all(re.match(r"(19|20)\d\d", r[column]) for r in mine), f"{name}: {column} does not begin with a year in every row")
                value, how = Decimal((min if way == "first" else max)(r[column] for r in mine)[:4]), f"the {way} year of {column}"
            elif way == "count":
                value, how = Decimal(len(mine) if column == "rows" else len({r[column] for r in mine})), "rows" if column == "rows" else f"different entries of {column}"
            else:
                try:
                    all_ = [Decimal(r[column]) for r in mine]
                except ArithmeticError:
                    raise Wrong(f"{name}: {column} is not a number in every row") from None
                value, how = {"add": sum, "largest": max, "smallest": min}[way](all_), {"add": "sum", "largest": "largest", "smallest": "smallest"}[way] + f" of {column}, {len(mine)} row{'s' if len(mine) > 1 else ''}"
            how += f" in tables/{spec['table']}.tsv" + (", where " + spoken(spec["where"]) if spec.get("where") else "")
        out[name] = dict(exact=value, shown=shown(value, spec), how=how)
        return value

    for name in settings["numbers"]:
        get(name)
    for a, sign, b in settings.get("holds", []):
        left, right = (out[x]["exact"] if x in out else Decimal(str(x)) for x in (a, b))
        need({">": left > right, "<": left < right, "=": left == right}[sign], f"does not hold: {a} {sign} {b} ({plain(left)} and {plain(right)})")
    return out


def plain(v):
    """Every digit, with commas, cents always with two places, anything finer with at most four."""
    if v != v.to_integral_value() and v == v.quantize(Decimal(".01")):
        return f"{v.quantize(Decimal('.01')):,f}"
    v = v.quantize(Decimal(".0001")).normalize() if v != v.to_integral_value() else v.quantize(Decimal(1))
    return f"{v:,f}"


def sign_of(spec):
    return spec["show"][0] if spec["show"][0] in "$£€" else ""


def fill(text, numbers, settings):
    def one(m):
        need(m[1] in numbers, f"no number called {m[1]}")
        n = numbers[m[1]]
        return sign_of(settings["numbers"][m[1]]) + plain(n["exact"]) if m[2] else n["shown"]
    return FILL.sub(one, text)


def curl(text):
    """Printed quotation marks, for the card only."""
    text = re.sub(r'(^|[\s(\[])"', r"\1“", text).replace('"', "”")
    return re.sub(r"(^|[\s(\[“])'", r"\1‘", text).replace("'", "’")


def spec(settings, numbers, pictures):
    """The card as names, words and sums."""
    c, say = settings["card"], lambda t: curl(fill(t, numbers, settings))
    need(1 <= len(c["big"]) <= 2 and len(c.get("bars", [])) <= 3 and len(c.get("bars", [])) != 1, "one or two large numbers, and two or three bars or none")
    need(bool(c.get("cut")) == bool(pictures), "a cut needs its picture and its caption")
    big = [dict(name=say(b.get("name", "")), value=numbers[b["number"]]["shown"], under=say(b.get("under", "")), tone=b.get("tone", tone)) for b, tone in zip(c["big"], ("accent", "ink"))]
    need(len(big) == 1 or all(b["name"] for b in big), "each of two numbers needs its name")
    repeated = [b["number"] for b in c.get("bars", [])] == [b["number"] for b in c["big"]]            # the two large numbers drawn: no need to print them twice
    bars = [dict(name=say(b["name"]), value="" if repeated else numbers[b["number"]]["shown"], sum=str(numbers[b["number"]]["exact"]), tone=b.get("tone", "accent" if i == 0 else "ink")) for i, b in enumerate(c.get("bars", []))]
    need(all(Decimal(b["sum"]) > 0 for b in bars), "a bar needs a sum above zero")
    need(len({settings["numbers"][b["number"]]["show"].split()[0][0] for b in c.get("bars", [])}) <= 1, "bars of different kinds on one scale")
    stack = c.get("stack")                                                                # not said: side by side when both numbers stay very large that way, else one over the other
    need(not stack or len(big) == 2 and (not bars or repeated), "stack is for two large numbers, with the bars of the same two or none")
    if repeated and len(big) == 2:
        for bar, b in zip(bars, big):
            bar["tone"] = b["tone"]
    need({x["tone"] for x in big + bars} <= {"accent", "ink", "grey"}, "tone is accent, ink or grey")
    cut = None
    if pictures:
        info = json.loads(pictures["CUT.json"])
        cut = dict(caption=say(c["cut"]), marks=info["marks"], words=curl(info["marked_words"]).replace(" ... ", "” and “"))
    return dict(title=say(c["title"]), stack=stack, big=big, bars=bars, cut=cut, cut_width=c.get("cut_width", 0), steps=[[say(a), say(b)] for a, b in c.get("steps", [])], line=say(c.get("line", "")), note=say(c.get("note", "")), foot=say(c["foot"]))


def alt(card):
    out = [f"{b['name'] + ': ' if b['name'] else ''}{b['value']}{(' ' if b['under'].startswith('grants') else ', ') + b['under'] if b['under'] else ''}" for b in card["big"]]
    if card["bars"]:
        out.append(f"{'Two' if len(card['bars']) == 2 else 'Three'} bars on one scale: " + "; ".join(b["name"] + (", " + b["value"] if b["value"] else "") for b in card["bars"]) + ".")
    if card["line"]:
        out.append(card["line"])
    if card["cut"]:
        out.append(f"{card['cut']['caption'].replace(chr(10), '. ')}: a cut from the page, with these words marked: “{card['cut']['words']}”")
    if card["steps"]:
        out.append("Four steps on a line: " + "; ".join(f"{a}, {b}" for a, b in card["steps"]) + ".")
    return "\n".join(x for x in [card["title"].replace("\n", " "), *out, card["note"], card["foot"]] if x) + "\n"


def table(settings, numbers, read):
    """The table of the page: lines of numbers, or rows of a table."""
    t = settings["page"]["table"]
    cell = lambda v: str(v).replace("|", "\\|")
    if "lines" in t:
        body = [[fill(x, numbers, settings) for x in line] for line in t["lines"]]
        right = [i > 0 for i in range(len(t["heads"]))]
    else:
        mine = [r for r in read[t["from"]] if fits(r, t.get("where", {}))]
        if t.get("sort"):
            mine.sort(key=lambda r: Decimal(r[t["sort"]]), reverse=True)
        need(mine, "the page's table is empty")
        dollars = set(t.get("dollars", []))
        body = [[f"${plain(Decimal(r[c]))}" if c in dollars else r[c] for c in t["columns"]] for r in mine[:t.get("top", 40)]]
        right = [c in dollars for c in t["columns"]]
    need(body and all(len(b) == len(t["heads"]) for b in body), "a line of the page's table has another number of cells than its head")
    return "\n".join(["| " + " | ".join(t["heads"]) + " |", "| " + " | ".join("---:" if r else "---" for r in right) + " |"] + ["| " + " | ".join(map(cell, b)) + " |" for b in body])


def outputs(settings, tables, pictures, fonts):
    numbers, read = number(settings, tables), {n: rows(d) for n, d in tables.items()}
    say, p = lambda t: fill(t, numbers, settings), settings["page"]
    card = spec(settings, numbers, pictures)
    image, record = claim_art.draw(card, fonts, pictures)
    png = BytesIO()
    image.save(png, format="PNG")
    where = "\n".join(f"  - [{n}.tsv](tables/{n}.tsv): {say(w)}" for n, w in {**p["tables"], "numbers": "every number of this page with the rule that makes it"}.items())
    source = "\n".join(f"  - {s['what']}: {s['address']}" for s in p["sources"])
    readme = f"""# {say(settings['finding'])}

![{say(p['picture'])}](CARD.png)

{(chr(10) * 2).join(map(say, p['text']))}

{table(settings, numbers, read)}

- **The tables behind the card:**
{where}
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
{source}
- **What it does not show:** {say(p['not_shown'])} See [LIMITS.md](LIMITS.md).

## Check it

```sh
python3 -IB build/count.py --check
```

It counts every number of this page again from the tables, apart from the program that drew the card. The last line is `count: PASS`. It needs nothing but Python.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, makes the numbers, the card and this page again and compares them. The last line is `redraw: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The rules behind every number are in [REPRODUCE.md](REPRODUCE.md).
"""
    lines = [f"- {n['shown']}: {n['how']}." + ("" if settings['numbers'][k]['show'] == "year" else f" Exactly {sign_of(settings['numbers'][k]) + plain(n['exact'])}.") for k, n in numbers.items()]
    cut = ""
    if pictures:
        info = json.loads(pictures["CUT.json"])
        cut = f"\n- `page/CUT.png` is a cut from {info['document']}, {info['address']}. {info['how']} The tint marks: {' and '.join(chr(34) + w + chr(34) for w in info['marked_words'].split(' ... '))}. The hash of the page and the place of the cut are in `page/CUT.json`."
    bars = "\n- The bars stand on one scale that begins at zero. No bar is drawn longer than its sum." if card["bars"] else ""
    reproduce = f"""# The rules behind the card

{chr(10).join(lines)}{bars}{cut}

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
"""
    listing = "what\tshown\texact\trule\n" + "".join(f"{k}\t{n['shown']}\t{plain(n['exact']).replace(',', '')}\t{n['how']}\n" for k, n in numbers.items())
    sources = "what\taddress\tsha256\n" + "".join(f"{s['what']}\t{s['address']}\t{s.get('sha256', '')}\n" for s in p["sources"])
    return {"CARD.png": png.getvalue(), "ALT.txt": alt(card).encode(), "card.json": (json.dumps(dict(card=card, **record), ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode(), "README.md": readme.encode(),
            "LIMITS.md": ("# Limits\n\n" + "".join(f"- {say(x)}\n" for x in p["limits"])).encode(), "REPRODUCE.md": reproduce.encode(), "tables/numbers.tsv": listing.encode(), "sources.tsv": sources.encode()}
