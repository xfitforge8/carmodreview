"""Mutation tests for verify102.py.

Each mutation breaks one claim in the article, or one fact in the capture, runs the
verifier, and requires it to fail. A SKIP is not a pass: an anchor that could not be
found counts as a miss, exactly like one that wrongly accepted the mutation.

The spec-field block is mutated especially hard, because that is where this article
was wrong on its first draft: it claimed four informative spec fields when two of the
five are constants.

Run: python3 verify102_mutations.py
"""
import re
import subprocess
import sys

from mutate_helper import apply, locate

A = 'content/articles/102-silverado-intake-500-plus-ceiling.md'
S = 'content/data/silverado-intakes-2026-12-06.json'
C = 'content/data/charger-intakes-2026-12-02.json'

FILES = {A: open(A, encoding='utf-8').read(),
         S: open(S, encoding='utf-8').read(),
         C: open(C, encoding='utf-8').read()}

MUTATIONS = [
    # ---- metadata ----------------------------------------------------------
    ('status flipped to published', A, 'status: draft', 0, 'status: published'),
    ('slug changed', A, 'slug: silverado-intake-500-plus-ceiling', 0,
     'slug: silverado-intake-reviews'),
    ('vehicle moved off truck', A, 'vehicle: truck', 0, 'vehicle: sedan'),
    ('category changed', A, 'category: Engine', 0, 'category: Exhaust'),

    # ---- claim 1: the sample is one page of 516 ----------------------------
    ('the 516 total drifts', A, 'Showing 1-30 of 516', 0, 'Showing 1-30 of 512'),
    ('the pagination honesty line is weakened', A,
     '"Showing 1-30 of 516 Cold Air Intakes"', 0, '"Showing 1-30 of 30 Cold Air Intakes"'),
    ('the article claims the whole category', A, 'every card on the first page of the', 0,
     'every one of the 516 intakes in the'),
    ('the capture total drifts', S, '"listing_total": 516', 0, '"listing_total": 30'),
    ('the top card loses its review count', S, '"reviews": 2820', 0, '"reviews": 2810'),

    # ---- claims 2-4: seventeen over 500, six values ------------------------
    ('seventeen becomes sixteen', A, '17 products clear 500 reviews', 0,
     '16 products clear 500 reviews'),
    ('the key_fact count drifts', A, '**Seventeen of the 30', 0, '**Fifteen of the 30'),
    ('a true value in the table drifts', A, '| **2,820** | **500+** | 3 |', 0,
     '| **2,830** | **500+** | 3 |'),
    ('a table part-count drifts', A, '| **2,817** | **500+** | 5 |', 0,
     '| **2,817** | **500+** | 4 |'),
    ('a table brand drifts', A, '| **2,158** | **500+** | 1 | K&N |', 0,
     '| **2,158** | **500+** | 1 | S&B |'),
    ('the span drifts', A, 'a **3.2×**', 0, 'a **3.5×**'),
    ('the understatement drifts', A, 'understated by **5.6×**', 0,
     'understated by **5.4×**'),
    ("the capture review count drifts", S, '"reviews": 2820', 0,
     '"reviews": 2810'),

    # ---- claim 5: the S&B three-review split -------------------------------
    ('the S&B split drifts in prose', A, '- 2,819 — one kit', 0, '- 2,819 — two kits'),
    ('the reload count drifts', A, 'all 30 cards: every one returned', 0,
     'all 30 cards: most returned'),
    ('the reload evidence is deleted from the capture', S, '"reloads": 3', 0,
     '"reloads": 1'),
    ('the eight-of-nine coverage becomes nine', A,
     'eight of those nine S&B pages', 0, 'all nine S&B pages'),
    ('the BFB value drifts', A, 'Bang For Your Buck, 4.5 against 4.6', 0,
     'Bang For Your Buck, 4.5 against 4.7'),
    ('the 4.5 kit is misattributed', A, '**19-26 6.2L** kit scores 4.5', 0,
     '**14-16 5.3L** kit scores 4.5'),
    ('the BFB probe is claimed unstable', S, '"stable": true', 0, '"stable": false'),
    ('the BFB probe loses a page', S, '"per_page": {', 0, '"_per_page": {'),

    # ---- claim 6: nine distinct widgets across 25 pages --------------------
    ('the heading says eight distinct widgets', A, 'nine distinct widget', 0,
     'eight distinct widget'),
    ('the prose says eight distinct widget texts', A, 'nine distinct widget', 1,
     'eight distinct widget'),
    ('the 25-page sample becomes 24', A, 'Across the 25 product pages we re-read', 0,
     'Across the 24 product pages we re-read'),
    ('a widget-table row drifts', A, '| 2,817 | 4 | 1 |', 0, '| 2,817 | 4 | 2 |'),
    ('a widget-table page count drifts', A, '| 883 | 3 | 1 |', 0, '| 883 | 4 | 1 |'),
    ('the single-text claim is broken', A,
     'Ten of the eleven count pools render one text apiece', 0,
     'Every count pool renders one text apiece'),
    ('a widget is removed from the capture', S, '"widget_raw": "Review Summary4.5 out of 5500+', 0,
     '"_widget_raw": "Review Summary4.5 out of 5500+'),

    # ---- claim 7: the bars and their sums ----------------------------------
    ('sixteen becomes fifteen', A, '**Sixteen of the 25 widgets', 0,
     '**Fifteen of the 25 widgets'),
    ('the 101 group gains a count', A, '| **101%** | 16 |', 0, '| **101%** | 18 |'),
    ('the RedRock bars drift', A, '`68 / 20 / 7 / 2 / 4`', 0, '`68 / 20 / 7 / 3 / 4`'),
    ('the 99% count drifts', A, '| **99%** | 2 |', 0, '| **99%** | 3 |'),

    # ---- claim 8: the average the bars cannot produce ----------------------
    ('the recomputed mean drifts', A, 'the mean is 4.446', 0, 'the mean is 4.4466'),
    ('the printed average drifts', A, 'The page prints **4.5**', 0,
     'The page prints **4.4**'),
    ('the seven-page count drifts', A, 'seven of those pages', 0,
     'nine of those pages'),
    ('the S&B reconciliation drifts', A, '86/11/2/1/1 gives 4.782', 0,
     '86/11/2/1/1 gives 4.872'),

    # ---- claim 9: photo counts -------------------------------------------
    ('the correlation drifts', A, '**r = 0.28**', 0, '**r = 0.42**'),
    ('the 500+ photo range drifts', A, '**4 to 468**', 0, '**5 to 468**'),
    ('the sub-500 photo range drifts', A, 'from **10 to 236**', 0,
     'from **11 to 236**'),
    ('the most-photographed card is misidentified', A,
     'the K&N kit at 2,158 reviews and 468', 0, 'the S&B kit at 2,820 reviews and 468'),
    ('a photo count drifts in the capture', S, '"photos": "468"', 0, '"photos": "486"'),

    # ---- claim 10: the sister-site comparison -----------------------------
    ('the charger count drifts', A, '**8 of 30 products clear 500', 0,
     '**9 of 30 products clear 500'),
    ('a charger value drifts', A, '776, 845, 970 and 5,755', 0,
     '776, 845, 960 and 5,755'),
    ('the 17-against-8 comparison drifts', A, '(17 against 8)', 0, '(16 against 8)'),
    ('the 6-against-4 comparison drifts', A, '(6 against 4)', 0, '(5 against 4)'),
    ('the charger capture total drifts', C, '"listing_total": 688', 0,
     '"listing_total": 30'),

    # ---- claim 11: spec fields -------------------------------------------
    ('the article returns to four informative fields', A,
     'three spec fields that carry information', 0,
     'four spec fields that carry information'),
    ('the constant type field is called variable', A,
     '`Cold Air Intake Type` reads "Cold Air Intake" on\n   all 30 products', 0,
     '`Cold Air Intake Type` varies by kit'),
    ('the constant tuning field is called variable', A,
     '`Tuning Requirements` reads "No Tune Required" on all 30', 0,
     '`Tuning Requirements` varies by kit'),
    ('the oiled/dry split drifts', A, '19 oiled, 11\n   dry', 0, '18 oiled, 12\n   dry'),
    ('the plastic/aluminum split drifts', A, '21 plastic, 9 aluminum', 0,
     '20 plastic, 10 aluminum'),
    ('a spec row is corrupted in the capture', S, '"Tuning Requirements"', 0,
     '"Tune Requirements"'),
    ('a spec brand disagrees with its json-ld', S, '"S&B"\n    ],\n    [\n     "Cold Air Intake Type"', 0,
     '"AFE"\n    ],\n    [\n     "Cold Air Intake Type"'),
    ('the constant type field is changed in the capture', S,
     '"Cold Air Intake Type",\n     "Cold Air Intake"', 0,
     '"Cold Air Intake Type",\n     "Ram Air"'),

    # ---- the blank brand --------------------------------------------------
    ('the blank brand is attributed', A,
     'It is counted separately and not attributed to any manufacturer', 0,
     'It is an HPS product and we have attributed it as such'),
    ('the blank brand is filled in the capture', S, '"brand": null', 0,
     '"brand": "HPS"'),

    # ---- honesty and house style -----------------------------------------
    ('a test claim is added', A, '**We did not fit, drive or test any of these intakes.**', 0,
     '**We fitted and tested four of these intakes.**'),
    ('intent is alleged', A, 'is a normal retail pattern', 0,
     'is a deliberately deceptive practice'),
    ('the reviews are called fake', A,
     'is evidence that any individual review\nis inauthentic', 0,
     'proves these reviews are fake'),
    ('the star-bar finding is called proof', A,
     'arithmetic, not proof of manipulation', 0, 'proof of manipulation'),
    ('the discarded capture is hidden', A,
     'One of our\ncaptures landed on a different product', 0,
     'Every capture landed on the right product'),
    ('the 25-of-30 caveat is deleted', A, '**We opened 25 of the 30 pages, not all 30.**', 0,
     '**We opened all 30 pages.**'),
    ('a data-file citation is broken', A,
     '`content/data/silverado-intakes-2026-12-06.json`', 0,
     '`content/data/intakes.json`'),
    ('the capture date drifts in the body', A, 'on **6 December 2026**', 0,
     'on **5 December 2026**'),
    ('commission language is added', A,
     'No figure in this article was supplied by a retailer.', 0,
     'We may earn a commission on these links.'),
    ('affiliate language is added', A,
     'No figure in this article was supplied by a retailer.', 0,
     'Prices are affiliate links and we are paid for them.'),
]


def run():
    r = subprocess.run([sys.executable, 'verify102.py'], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def restore():
    for path, text in FILES.items():
        open(path, 'w', encoding='utf-8').write(text)


def main():
    base_rc, base_out = run()
    if base_rc != 0:
        print('BASELINE FAILS — fix the verifier before mutating:')
        print(base_out[-2500:])
        return 2
    m = re.search(r'assertions checked: (\d+)', base_out)
    print(f'baseline: clean ({m.group(1) if m else "?"} assertions)')

    misses, caught, skipped = [], 0, 0
    try:
        for name, path, anchor, occ, repl in MUTATIONS:
            original = FILES[path]
            if locate(original, anchor) == 0:
                misses.append((name, f'ANCHOR ABSENT — {anchor[:48]!r}'))
                skipped += 1
                continue
            try:
                mutated = apply(original, anchor, occ, repl)
            except ValueError as e:
                misses.append((name, f'ANCHOR OUT OF RANGE — {e}'))
                skipped += 1
                continue
            if mutated == original:
                misses.append((name, 'MUTATION WAS A NO-OP'))
                skipped += 1
                continue
            open(path, 'w', encoding='utf-8').write(mutated)
            try:
                rc, out = run()
            finally:
                open(path, 'w', encoding='utf-8').write(original)
            if rc == 0:
                misses.append((name, 'NOT CAUGHT — verifier still passed'))
            elif 'assertions checked' not in out:
                misses.append((name, 'SKIP — verifier crashed instead of asserting'))
                skipped += 1
            else:
                caught += 1
    finally:
        restore()

    print(f'mutations: {len(MUTATIONS)}   caught: {caught}   '
          f'missed/skipped: {len(misses)}')
    for name, why in misses:
        print(f'  MISS  {name}: {why}')
    rc, _ = run()
    print(f'restored baseline: {"clean" if rc == 0 else "BROKEN"}')
    return 0 if (not misses and rc == 0) else 1


if __name__ == '__main__':
    raise SystemExit(main())
