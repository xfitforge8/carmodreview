"""Put several articles' candidates on one tall sheet, with the slug on each row.

The per-article contact sheet is the right tool when you are choosing carefully
for one page. When you are choosing across twenty, it is the wrong one: it means
opening twenty files to make twenty small decisions.

This makes the decision cheap enough to do in one look -- every candidate for
several slugs, labelled with the slug and the id, on one image. What it does not
do is caption: a photograph at this size can be selected but not described, and
that distinction is the reason install_photos.py insists every id be marked
viewed separately.

Run: python3 batch_sheet.py slug1 slug2 slug3 ...
"""
import json
import os
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.abspath(__file__))
STAGE = os.path.join(ROOT, 'out', 'pexels')

CELL_W, CELL_H = 300, 210
COLS = 4
PER_SLUG = 8


def main(slugs):
    rows = []
    for s in slugs:
        d = os.path.join(STAGE, s)
        cj = os.path.join(d, 'candidates.json')
        if not os.path.exists(cj):
            continue
        cand = json.load(open(cj, encoding='utf-8'))
        prev = os.path.join(d, 'preview')
        taken = 0
        for c in cand:
            p = os.path.join(prev, f"{c['id']}.jpg")
            if os.path.exists(p):
                rows.append((s, c['id'], p))
                taken += 1
                if taken >= PER_SLUG:
                    break
    if not rows:
        print('nothing to show')
        return 1
    n = len(rows)
    sheet = Image.new('RGB', (COLS * CELL_W, n // COLS * CELL_H + COLS * CELL_H),
                      (248, 248, 248))
    dr = ImageDraw.Draw(sheet)
    for i, (s, pid, p) in enumerate(rows):
        im = Image.open(p).convert('RGB')
        im.thumbnail((CELL_W - 8, CELL_H - 32))
        x = (i % COLS) * CELL_W + (CELL_W - im.width) // 2
        y = (i // COLS) * CELL_H + 26
        sheet.paste(im, (x, y))
        dr.text(((i % COLS) * CELL_W + 4, (i // COLS) * CELL_H + 3),
                f'{chr(65 + i % COLS)} {s[:22]}', fill=(0, 0, 0))
        dr.text(((i % COLS) * CELL_W + 4, (i // COLS) * CELL_H + 14),
                str(pid), fill=(110, 110, 110))
    out = os.path.join(STAGE, 'batch-sheet.jpg')
    sheet.save(out, quality=80)
    print(out)
    for i, (s, pid, _) in enumerate(rows):
        print(f'  {i // COLS:>2d}{chr(65 + i % COLS)}  {s}  {pid}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
