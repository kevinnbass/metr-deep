"""Draw a card of one short claim: a title, one or two very large numbers, up to three bars on one scale, a cut from a page, one line, a note, one foot.

draw(card, fonts, pictures) returns an RGB image 3000 px wide and, for the tests, every line and every bar with its [left, top, right, bottom] box.
Two numbers stand side by side, or one over the other with each bar right under its number when they would get too small side by side.
All type grows and shrinks together: the largest size that still fits a square is taken. Only a card with a cut may get taller, at most 1.25 times its width.
Layout only: every word, value and sum comes from the caller."""
from decimal import Decimal
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _WORD, _fonts

SIZE, MARGIN, GAP, LEAST = 3000, 130, 150, 2250
SPAN, HALF = SIZE - 2 * MARGIN, (SIZE - 2 * MARGIN - GAP) // 2
BAR = {"accent": STYLE["accent"], "ink": STYLE["ink"], "grey": "#a29c8e"}
WORD = {"accent": "emphasis", "ink": "ink", "grey": "body"}
TINT = (246, 206, 186)


def marked(data, marks, width, height):
    """The page's own pixels, no wider and no taller than asked, a tint under the marked words."""
    im = Image.open(BytesIO(data)).convert("RGB")
    under = Image.new("RGB", im.size, "white")
    for box in marks:
        ImageDraw.Draw(under).rectangle(box, fill=TINT)
    im, k = ImageChops.multiply(im, under), min(width / im.width, height / im.height)
    return im.resize((round(im.width * k), round(im.height * k)), Image.Resampling.LANCZOS)


def _raise(why):
    raise _DoesNotFit(why)


def broken(words, face, width, lines):
    """As few lines as fit, then the narrowest block of that many lines, so that no line is much shorter than the others. Two sentences that fit a line each get a line each."""
    parts = _WORD.findall(words)

    def greedy(most):
        out = [[]]
        for part in parts:
            if out[-1] and face.getlength(" ".join(out[-1] + [part])) > most:
                out.append([])
            out[-1].append(part)
        return [" ".join(x) for x in out]
    best = greedy(width)
    if len(best) > lines or max(map(face.getlength, best)) > width:
        raise _DoesNotFit("a text is too long")
    low, high = 1, width
    while high - low > 4:
        middle = (low + high) // 2
        if len(greedy(middle)) == len(best) and max(map(face.getlength, greedy(middle))) <= middle:
            high = middle
        else:
            low = middle
    return greedy(high)


def layout(card, font, pictures, s):
    """A list of pieces (height, gap before, whether the gap may grow, what to draw at a given top) for one size of type."""
    sans = lambda px, weight="regular": font("sans", max(66, round(px)), STYLE[weight])
    serif = lambda px: font("serif", px, STYLE["display_weight"])
    pieces, bars = [], []

    def text(words, face, width, lines, gap, loose, color="ink", x=MARGIN):
        two = words.replace(". ", ".\n", 1).split("\n") if words == card["foot"] and words.count(". ") else []
        whole = broken(words, face, width, lines)
        block = _Text("\n".join(two if len(whole) == len(two) == 2 and all(face.getlength(x) <= width for x in two) else whole), face, width, "text", max(2, lines))
        pieces.append((block.height, gap, loose, [("text", block, x, 0, color)]))

    for i, part in enumerate(card["title"].split("\n")):                                    # a break that the settings ask for
        text(part, sans(132 * s, "bold"), SPAN, 3, 34 * s if i else 0, False)
    big, stack = card["big"], card["stack"]
    leads = lambda size, least: size >= least * 132 * s or _raise("the number would not be the largest thing on the card")
    if stack:                                                                             # two numbers one over the other, each over its own bar
        size = next((px for px in range(round(min(520, 380 * s)), 219, -4) if all(_Text(b["value"], serif(px), 10**6, "number").width <= SPAN for b in big)), None)
        if size is None:
            raise _DoesNotFit("the large numbers are too long")
        leads(size, 1.9)
        full = max((Decimal(b["sum"]) for b in card["bars"]), default=1)
        for i, b in enumerate(big):
            text(b["name"], sans(108 * s, "bold"), SPAN, 2, (110 if i else 90) * s, True, WORD[b["tone"]])
            text(b["value"], serif(size), SPAN, 1, 40 * s, False, WORD[b["tone"]])
            if card["bars"]:
                long, high = max(1, round(SPAN * Decimal(card["bars"][i]["sum"]) / full)), round(130 * s)
                pieces.append((high, round(44 * s), False, [("bar", (MARGIN, 0, MARGIN + long - 1, high - 1), BAR[b["tone"]], card["bars"][i]["name"])]))
            if b["under"]:
                text(b["under"], sans(84 * s), SPAN, 2, 40 * s, False, "body")
    elif len(big) == 1:
        [b] = big
        if b["name"]:
            text(b["name"], sans(104 * s, "bold"), SPAN, 2, 90 * s, True, WORD[b["tone"]])
        size = next((px for px in range(round(min(620, 470 * s)), 259, -4) if _Text(b["value"], serif(px), 10**6, "number").width <= SPAN), None)
        if size is None:
            raise _DoesNotFit("the large number is too long")
        leads(size, 2)
        text(b["value"], serif(size), SPAN, 1, (40 if b["name"] else 90) * s, not b["name"], WORD[b["tone"]])
        if b["under"]:
            text(b["under"], sans(96 * s), SPAN, 3, 50 * s, False, "body")
    else:
        names = [_Text("\n".join(broken(b["name"], sans(108 * s, "bold"), HALF, 3)), sans(108 * s, "bold"), HALF, "name", 3) for b in big]
        size = next((px for px in range(round(min(600, 540 * s)), 199, -4) if all(_Text(b["value"], serif(px), 10**6, "number").width <= HALF for b in big)), None)
        if size is None:
            raise _DoesNotFit("the two large numbers are too long")
        leads(size, 1.9)
        numbers, unders = [_Text(b["value"], serif(size), HALF, "number") for b in big], [_Text("\n".join(broken(b["under"], sans(84 * s), HALF, 3)), sans(84 * s), HALF, "under", 3) if b["under"] else None for b in big]
        foot, ink = max(n.lines[-1][3] for n in names), max(n.lines[0][3] for n in numbers)
        base, ops = round(foot + 60 * s + ink), []
        low = base + max(n.height - n.first_baseline for n in numbers)
        tall = low
        for i, (b, n, v, u) in enumerate(zip(big, names, numbers, unders)):
            x = MARGIN + i * (HALF + GAP)
            ops += [("text", n, x, foot - n.lines[-1][3], WORD[b["tone"]]), ("text", v, x, base - v.first_baseline, WORD[b["tone"]])]
            if u:
                ops.append(("text", u, x, round(low + 44 * s), "body"))
                tall = max(tall, round(low + 44 * s) + u.height)
        pieces.append((tall, 110 * s, True, ops + [("rect", (SIZE // 2 - 3, 0, SIZE // 2 + 2, tall - 1), STYLE["muted"])]))
    if card["bars"] and not stack:
        high, step, ops = round(150 * s), round(46 * s), []
        names = [_Text(b["name"], sans(92 * s, "bold"), SPAN, "bar name", 2) for b in card["bars"]]
        values = [_Text(b["value"], sans(96 * s, "bold"), SPAN, "bar value", figures=True) if b["value"] else None for b in card["bars"]]
        beside = max(n.width for n in names) <= 860
        left = max(n.width for n in names) + 56 if beside else 0
        room, full = SPAN - left - max((v.width + 40 for v in values if v), default=0), max(Decimal(b["sum"]) for b in card["bars"])
        if room < 1100:
            raise _DoesNotFit("the bars get too short")
        y = 0
        for b, n, v in zip(card["bars"], names, values):
            if not beside:
                ops.append(("text", n, MARGIN, y, WORD[b["tone"]]))
                y += n.height + round(26 * s)
            long = max(1, round(room * Decimal(b["sum"]) / full))
            ops.append(("bar", (MARGIN + left, y, MARGIN + left + long - 1, y + high - 1), BAR[b["tone"]], b["name"]))
            if beside:
                ops.append(("text", n, MARGIN, y + (high - n.height) // 2, WORD[b["tone"]]))
            if v:
                ops.append(("text", v, MARGIN + left + long + 40, y + (high - v.height) // 2, WORD[b["tone"]]))
            y += high + step
        pieces.append((y - step, 120 * s, True, ops))
    if card["line"]:
        text(card["line"], next((f for f in (sans(k * s) for k in (92, 88, 84, 80)) if f.getlength(card["line"]) <= SPAN), sans(92 * s)), SPAN, 2, 90 * s, True)
    if card["cut"]:
        for i, part in enumerate(card["cut"]["caption"].split("\n")):
            text(part, sans(min(84, 78 * s)), SPAN, 2, 26 * s if i else 100 * s, not i, "body")
        im = marked(pictures["CUT.png"], card["cut"]["marks"], (card.get("cut_width") or SPAN) - 8, 1500)
        pieces.append((im.height + 8, 34, False, [("rect", (MARGIN, 0, MARGIN + im.width + 7, im.height + 7), "#d8d3c6"), ("paste", im, MARGIN + 4, 4)]))
    if card.get("steps"):                                                                  # a thin line with one dot a step, the time over it and the words under it
        n, r, face, bold = len(card["steps"]), 20, sans(76 * s), sans(92 * s, "bold")
        shares = [max(1.0, len(b) / 16) ** .75 for _, b in card["steps"]]
        gap = 70
        wide = [round((SPAN - gap * (n - 1)) * q / sum(shares)) for q in shares]
        x = [MARGIN + sum(wide[:i]) + gap * i for i in range(n)]
        whens, whats = [_Text(a, bold, w, "time of a step") for (a, _), w in zip(card["steps"], wide)], [_Text("\n".join(broken(b, face, w, 3)), face, w, "words of a step", 3) for (_, b), w in zip(card["steps"], wide)]
        up, low = max(t.first_baseline for t in whens), max(t.first_baseline for t in whats)                      # on one baseline, whatever letters rise
        line = up + 34 + r
        ops = [("rect", (MARGIN, line - 2, MARGIN + SPAN - 1, line + 2), STYLE["muted"])]
        for i, (a, b) in enumerate(zip(whens, whats)):
            last = i == n - 1
            ops += [("rect", (x[i], line - r, x[i] + 2 * r, line + r), BAR["accent"] if last else STYLE["ink"]), ("text", a, x[i], up - a.first_baseline, "emphasis" if last else "ink"), ("text", b, x[i], line + r + 34 + low - b.first_baseline, "ink" if last else "body")]
        pieces.append((line + r + 34 + max(low - t.first_baseline + t.height for t in whats), 100 * s, True, ops))
    if card["note"]:
        text(card["note"], sans(min(92, 76 * s)), SPAN, 2, 80 * s, True, "body")
    text(card["foot"], sans(min(92, 76 * s)), SPAN, 2, (30 if card["note"] else 80) * s, not card["note"], "body")
    return [(h, round(g), loose, ops) for h, g, loose, ops in pieces]


def draw(card, fonts, pictures):
    font, reason = _fonts(Path(fonts)), "?"
    if card["stack"] is None:
        side = font("serif", 320, STYLE["display_weight"])
        card = dict(card, stack=len(card["big"]) == 2 and all(not b["value"] for b in card["bars"]) and any(_Text(b["value"], side, 10**6, "number").width > HALF for b in card["big"]))
    sizes = [x / 100 for x in range(160, 81 if card["cut"] else 87, -6)]
    for most, least in ((SIZE, .94), (3300, .94), (SIZE * 5 // 4, 0)) if card["cut"] else ((SIZE, 0), (3300, 0)):      # with a cut rather a taller card than small type
        for s in (x for x in sizes if x >= least):
            try:
                pieces = layout(card, font, pictures, s)
            except _DoesNotFit as exc:
                reason = str(exc)
                continue
            height = 250 + sum(h + g for h, g, _, _ in pieces)
            if height <= most:
                return paint(card, pieces, height, s)
            reason = f"{height} px high"
    raise ValueError(f"shorten the text of the card ({reason})")


def paint(card, pieces, height, s):
    loose, spare = [i for i, p in enumerate(pieces) if p[2]], max(0, SIZE - height)
    grow = {i: min(spare // len(loose), pieces[i][1]) for i in loose}                     # the room that is left goes between the groups, never inside one
    total = height + sum(grow.values())
    image = Image.new("RGB", (SIZE, max(total, LEAST)), STYLE["paper"])
    pen, y, lines, bars = ImageDraw.Draw(image), 125 + max(0, LEAST - total) // 2, [], []
    for i, (h, g, _, ops) in enumerate(pieces):
        y += g + grow.get(i, 0)
        for op in ops:
            if op[0] == "text":
                op[1].paint(pen, lines, op[2], y + op[3], op[4])
            elif op[0] == "paste":
                image.paste(op[1], (op[2], y + op[3]))
            else:
                l, t, r, z = op[1]
                pen.rectangle((l, y + t, r, y + z), fill=op[2])
                if op[0] == "bar":
                    bars.append(dict(name=op[3], box=[l, y + t, r, y + z], color=op[2]))
        y += h
    return image, dict(lines=lines, bars=bars, size=s)
