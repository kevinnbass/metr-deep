"""Measurement and drawing for the supplied variable fonts."""

import re
from functools import lru_cache
from io import BytesIO

from PIL import ImageFont


# Frontier Ledger, LOOK.md, sections 1–4.
STYLE = {
    "paper": "#faf9f5", "ink": "#141413", "body": "#4a4843", "muted": "#77736a",
    "line": "#e1dcd0", "accent": "#c96442", "emphasis": "#9a3e20",
    "serif": "newsreader.woff2", "sans": "inter.woff2",
    "display_weight": 650, "regular": 400, "medium": 600, "bold": 700,
}
_USD = re.compile(r"\$(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.[0-9]{2})?")
# Keep the attribution and each full source date together at phone width.
_WORD = re.compile(
    r"Public First Action(?!\S)|\$[0-9]+ million[.,]?(?!\S)|"
    r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? +"
    r"[0-9]{1,2}(?:–[0-9]{1,2})?(?:, +[0-9]{4})?[.,:;)]*(?!\S)|\S+", re.I
)


class _DoesNotFit(ValueError):
    pass


def _fonts(folder):
    # Load each supplied variable font once, even when a compact preset is needed.
    files = {key: (folder / STYLE[key]).read_bytes() for key in ("serif", "sans")}

    @lru_cache(maxsize=None)
    def get(family, size, weight):
        face = ImageFont.truetype(BytesIO(files[family]), size)
        axes = face.get_variation_axes()
        settings = []
        for axis in axes:
            name = axis["name"]
            if isinstance(name, bytes):
                name = name.decode()
            if name.lower().startswith("weight"):
                settings.append(weight)
            elif name.lower().startswith("optical"):
                settings.append(axis["maximum"])
            else:
                settings.append(axis["default"])
        face.set_variation_by_axes(settings)
        return face

    return get


def _wrap(text, face, width, limit, field):
    """Greedy wrap with balanced final lines and no splits within a word."""
    result = []
    for paragraph in text.splitlines():
        words = _WORD.findall(paragraph)
        if not words:
            raise _DoesNotFit(f"empty line in {field}")
        lines = [[]]
        for word in words:
            if face.getlength(" ".join(lines[-1] + [word])) > width:
                if not lines[-1] or face.getlength(word) > width:
                    raise _DoesNotFit(f"a word in {field} is too wide")
                lines.append([])
            lines[-1].append(word)
            if len(result) + len(lines) > limit:
                raise _DoesNotFit(f"{field} exceeds {limit} lines")
        # Avoid a lone word at the end of a label or source.
        if len(lines) > 1:
            a, b = lines[-2:]
            while len(a) > 1 and face.getlength(" ".join(a[-1:] + b)) < face.getlength(" ".join(a)):
                b.insert(0, a.pop())
        result.extend(" ".join(line) for line in lines)
    return result


class _Text:
    """A measured block. Origin is the upper left of the block's ink box."""

    def __init__(self, text, face, width, field, limit=1, *, tracking=0, figures=False):
        self.face = face
        self.features = ["tnum"] if figures else None
        self.lines = []
        self.width = self.height = 0
        if limit == 1 and text.splitlines() != [text]:
            raise _DoesNotFit(f"{field} needs a single line")
        lines = [text] if limit == 1 else _wrap(text, face, width, limit, field)
        baseline = 0
        for line in lines:
            # Keep letter-spaced text in one measured box.
            parts = []
            x = 0
            for token in (list(line) if tracking else [line]):
                parts.append((round(x), token))
                if tracking:
                    x += face.getlength(token) + tracking
            boxes = [face.getbbox(t, anchor="ls", features=self.features) for _, t in parts]
            left = min(dx + b[0] for (dx, _), b in zip(parts, boxes))
            right = max(dx + b[2] for (dx, _), b in zip(parts, boxes))
            top, bottom = min(b[1] for b in boxes), max(b[3] for b in boxes)
            if right - left > width:
                raise _DoesNotFit(f"{field} is too wide")
            baseline = -top if not self.lines else max(
                baseline + round(1.28 * face.size), self.height + 12 - top
            )
            self.lines.append((line, parts, left, baseline, (0, baseline + top, right - left, baseline + bottom)))
            self.width = max(self.width, right - left)
            self.height = baseline + bottom
        self.first_baseline = self.lines[0][3]

    def paint(self, draw, boxes, x, y, color):
        for line, parts, left, baseline, (_, t, r, b) in self.lines:
            for dx, token in parts:
                draw.text((x + dx - left, y + baseline), token, font=self.face,
                          fill=STYLE[color], anchor="ls", features=self.features)
            boxes.append({"text": line, "box": [x, y + t, x + r, y + b]})
