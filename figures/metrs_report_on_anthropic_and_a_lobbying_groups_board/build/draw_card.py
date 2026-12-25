#!/usr/bin/env python3
"""Draw the card of this folder again from its tables and compare it with this folder's files.

    python3 -IB build/draw_card.py [--out NEW_FOLDER]

build/card_settings.json says which cell of which table each number is and what the card says."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import claim

FOLDER = HERE.parent
CLAIM = {"CARD.png": "CARD_CLAIM.png", "ALT.txt": "ALT_CLAIM.txt", "card.json": "card_claim.json"}          # a second card, where a folder has one


def outputs(settings, tables, pictures, fonts=HERE / "fonts"):
    if "timeline" in settings or "picture" in settings:
        art = __import__("time_art" if "timeline" in settings else "field_art")
        card, alt = art.spec(settings, tables, pictures), art.alt
    else:
        art, card, alt = claim.claim_art, claim.spec(settings, claim.number(settings, tables), pictures), claim.alt
    image, record = art.draw(card, fonts, pictures)
    png = BytesIO()
    image.save(png, format="PNG")
    return {"CARD.png": png.getvalue(), "ALT.txt": alt(card).encode(), "card.json": (json.dumps(dict(card=card, **record), ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode()}


def claim_tables(settings):
    own = settings.get("timeline") or settings.get("picture")
    return own["tables"] if own else sorted({v["table"] for v in settings["numbers"].values() if "table" in v})


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path)
    a = cli.parse_args()
    for line in (FOLDER / "MANIFEST.sha256").read_text().splitlines():
        digest, name = line.split("  ", 1)
        if sha256((FOLDER / name).read_bytes()).hexdigest() != digest:
            raise SystemExit("changed file: " + name)
    pictures, made, wrong = {p.name: p.read_bytes() for p in sorted((FOLDER / "page").glob("*"))}, {}, []
    for file, names in (("card_settings.json", {}), ("card_claim_settings.json", CLAIM)):
        if (HERE / file).exists():
            settings = json.loads((HERE / file).read_text(encoding="utf-8"))
            tables = {n: (FOLDER / f"tables/{n}.tsv").read_bytes() for n in claim_tables(settings)}
            made.update({names.get(n, n): v for n, v in outputs(settings, tables, pictures).items()})
    for name, data in sorted(made.items()):
        same = (FOLDER / name).read_bytes() == data
        print("SAME " if same else "OTHER", name)
        wrong += [] if same else [name]
    if a.out:
        if a.out.resolve().is_relative_to(FOLDER):
            raise SystemExit("use a new folder outside this one")
        a.out.mkdir(parents=True, exist_ok=True)
        for name, data in made.items():
            (a.out / name).write_bytes(data)
    if wrong:
        raise SystemExit("card: DIFFERENT " + ", ".join(wrong))
    print("card: PASS")


if __name__ == "__main__":
    main()
