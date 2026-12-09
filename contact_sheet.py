"""One contact sheet per article, so candidates can be reviewed by eye in one look.

The rule this serves is content/photos/README.md's first one: a caption must
describe what is actually in frame, and the way that goes wrong is a caption
written from a filename or a memory of a thumbnail. Reviewing a grid of
numbered frames rather than a list of descriptions is the difference between
seeing the photograph and trusting a sentence about it.

Candidates are lettered A, B, C... in the order they appear in candidates.json,
and the letter is what `fetch_pexels.py fetch --id` is then pointed at.

Run: python3 contact_sheet.py <slug>
"""
import json
import os
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.abspath(__file__))
STAGE = os.path.join(ROOT, 'out', 'pexels')

CELL_W, CELL_H = 340, 230
COLS = 4


def main(slug):
    d = os.path.join(STAGE, slug)
    cand = json.load(open(os.path.join(d, 'candidates.json'), encoding='utf-8'))
    prev = os.path.join(d, 'preview')
    have = []
    for c in cand:
        p = os.path.join(prev, f"{c['id']}.jpg")
        if os.path.exists(p):
            have.append((c, p))
    if not have:
        print('no previews downloaded')
        return 1

    rows = (len(have) + COLS - 1) // COLS
    sheet = Image.new('RGB', (COLS * CELL_W, rows * CELL_H), (240, 240, 240))
    dr = ImageDraw.Draw(sheet)
    for i, (c, p) in enumerate(have):
        im = Image.open(p).convert('RGB')
        im.thumbnail((CELL_W - 8, CELL_H - 30))
        x = (i % COLS) * CELL_W + (CELL_W - im.width) // 2
        y = (i // COLS) * CELL_H + 22
        sheet.paste(im, (x, y))
        # The id, not just the letter: the letter is presentation, the id is what
        # ends up in the filename and is how the file stays traceable.
        dr.text(((i % COLS) * CELL_W + 6, (i // COLS) * CELL_H + 5),
                f'{chr(65 + i)}  {c["id"]}', fill=(0, 0, 0))
    out = os.path.join(d, 'sheet.jpg')
    sheet.save(out, quality=82)
    print(out)
    for i, (c, p) in enumerate(have):
        print(f'  {chr(65 + i)}  {c["id"]:<10} {c["alt"][:70]}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
