"""Mutation tests for verify109.py.

Each mutation breaks one claim in the article, or one fact in the capture, runs the
verifier, and requires it to fail. A SKIP is not a pass: an anchor that could not be
found counts as a miss, exactly like one the verifier wrongly accepted.

This article's shape invites four kinds of blind spot, and each gets its own mutations:

  * the central claim is a *reconciliation* - 836 overage = 4 double-tagged + 2
    double-served over a union of 830. Every term is derived independently, so a
    mutation must be able to break any one of them without the others compensating.
    Both directions are tested: a term moved up and a term moved down;

  * "no Steel card names a material" is a claim over absences and passes trivially on
    an empty list. Cards are emptied, and a material word is inserted into a card;

  * the same product lives in the material walk, the full re-read and the loudness
    walk. A figure stored in more than one is mutated in each copy in turn, because a
    verifier that reads only one copy cannot see the others;

  * the article quotes the same numbers in prose and in tables. The table cells are
    moved as well as the data, since a table is the claim a reader actually sees.

Run: python3 verify109_mutations.py
"""
import re
import subprocess
import sys

from mutate_helper import apply, locate

A = 'content/articles/109-material-filter-sums-to-836.md'
D = 'content/data/silverado-exhaust-material-2026-12-06.json'
F = 'content/data/silverado-exhaust-material-full-2026-12-06.json'
L = 'content/data/silverado-exhaust-loudness-2026-12-06.json'

FILES = {p: open(p, encoding='utf-8').read() for p in (A, D, F, L)}

MUTATIONS = [
    # ---- metadata ---------------------------------------------------------
    ('status flipped to published', A, 'status: draft', 0, 'status: published'),
    ('slug changed', A, 'slug: material-filter-sums-to-836', 0, 'slug: material-filter'),
    ('vehicle moved off truck', A, 'vehicle: truck', 0, 'vehicle: sedan'),
    ('category changed', A, 'category: Exhaust', 0, 'category: Engine'),
    ('published date drifts', A, 'published: 2026-12-06', 0, 'published: 2026-12-05'),
    ('a read date drifts', A, '**6 December 2026**', 0, '**5 December 2026**'),

    # ---- capture completeness ---------------------------------------------
    ('the capture records a failure', D, '"fails": []', 0, '"fails": ["steel"]'),
    ('the full re-read records a failure', F, '"fails": []', 0,
     '"fails": ["stainless_p13"]'),
    ('a page is left with an unresolved link', D, '"pending_links": 0', 0,
     '"pending_links": 1'),
    ('a page is left still loading', D, '"ready": "complete"', 0, '"ready": "loading"'),
    ('a Steel page counter drifts', D, '"Showing 1-7 of 7 Exhaust Systems"', 0,
     '"Showing 1-7 of 8 Exhaust Systems"'),
    ('a Stainless page counter drifts', D, '"Showing 601-630 of 652 Exhaust Systems"', 0,
     '"Showing 601-630 of 651 Exhaust Systems"'),
    ('the listing counter drifts', D, '"listing_total": 838', 0, '"listing_total": 837'),
    ('the capture date drifts', D, '"captured": "2026-12-06"', 0,
     '"captured": "2026-12-05"'),
    ('a card ordinal is duplicated', D, '"i": 30,', 0, '"i": 31,'),
    # a card with its text blanked must fail the per-card completeness check, not
    # simply shrink a string nobody asserts the length of
    ('a card loses its text', D,
     '"text": "Save (5) Customer Photos (5) Borla S-Type True Dual Exhaust System with '
     'Quad Black Chrome; Rear Exit (19-23 6.2', 0, '"text": ""'),

    # ---- the facet's own totals -------------------------------------------
    ('the rail count for Steel drifts', D, '"expected": 7,', 0, '"expected": 6,'),
    ('a Stainless card is dropped', D,
     '"Showing 601-630 of 652 Exhaust Systems"', 0,
     '"Showing 601-630 of 651 Exhaust Systems"'),
    ('the walk target is changed', D, '"target": "ta$189=Steel"', 0,
     '"target": "ta$189=Stainless%20Steel"'),

    # ---- where the six extra matches come from ----------------------------
    ('the four double-tagged become three', A,
     '**Four products are claimed by both Steel and Aluminized Steel.**', 0,
     '**Three products are claimed by both Steel and Aluminized Steel.**'),
    ('the four double-tagged become five', A,
     '| Aluminized Steel | 177 | 177 | 177 |', 0,
     '| Aluminized Steel | 177 | 177 | 176 |'),
    ('the two double-served become three', A,
     '**Two products are served twice inside the Stainless Steel listing.**', 0,
     '**Three products are served twice inside the Stainless Steel listing.**'),
    ('the union is called 831', A,
     'across the three options is 830 distinct products.', 0,
     'across the three options is 831 distinct products.'),
    ('the union is called 829', A,
     'across the three options is 830 distinct products.', 0,
     'across the three options is 829 distinct products.'),
    ('the overage is called five', A,
     '**Six extra matches, six accounted for:** 4 double-tagged + 2 double-served.', 0,
     '**Five extra matches, five accounted for:** 3 double-tagged + 2 double-served.'),
    ('the six are called seven', A,
     '**Six extra matches, six accounted for:** 4 double-tagged + 2 double-served.', 0,
     '**Seven extra matches, seven accounted for:** 5 double-tagged + 2 double-served.'),

    # ---- the reconciliation table -----------------------------------------
    ('the Stainless distinct count drifts', A, '| Stainless Steel | 652 | 652 | 650 |', 0,
     '| Stainless Steel | 652 | 652 | 652 |'),
    ('the Sum row distinct drifts', A, '| **Sum** | **836** | **836** | **834** |', 0,
     '| **Sum** | **836** | **836** | **830** |'),
    ('the Sum row cards drift', A, '| **Sum** | **836** | **836** | **834** |', 0,
     '| **Sum** | **834** | **836** | **834** |'),
    ('the rail count row drifts', A, '| Aluminized Steel | 177 | 177 | 177 |', 0,
     '| Aluminized Steel | 172 | 177 | 177 |'),

    # ---- the four ---------------------------------------------------------
    ('a Flowmaster becomes a Dynomax in the prose', A,
     'All four are\nFlowmaster American Thunder dual exhaust systems.', 0,
     'All four are\nDynomax Ultra Flo dual exhaust systems.'),
    ('the four are said to be three brands', A,
     'The other three Steel products are Dynomax Ultra Flo singles', 0,
     'The other three Steel products are Flowmaster singles'),
    ('a Steel card text is emptied in the full read', F,
     '"Save (5) Dynomax Ultra Flo Welded Single Exhaust System with Polished Tip; '
     'Side Exit (99-06 5.3L Silverado 1500)', 0, '"Save (5) Dynomax Ultra Flo"'),
    ('a material word is inserted into a Steel card', F,
     'Dynomax Ultra Flo Welded Single Exhaust System with Polished Tip', 0,
     'Aluminized Steel Dynomax Ultra Flo Welded Single Exhaust System with Polished Tip'),
    ('the full Steel read drops a card', F, '"n": 7,', 0, '"n": 6,'),

    # ---- the two that carry no material -----------------------------------
    ('the union of the two facets is called 831', A,
     '**Either** | **832** | **0**', 0,
     '**Either** | **831** | **1**'),
    ('loudness is said to reach 826', A,
     'Walking the Exhaust Loudness filter — all 30 pages of it — returns 827 distinct '
     'exhaust\nproducts.', 0,
     'Walking the Exhaust Loudness filter — all 30 pages of it — returns 826 distinct '
     'exhaust\nproducts.'),
    ('material is said to reach 829', A,
     '| Exhaust Material | 830 | 2 |', 0, '| Exhaust Material | 829 | 3 |'),
    ('the shared count drifts', A, '| Exhaust Loudness | 827 | 5 |', 0,
     '| Exhaust Loudness | 827 | 4 |'),
    ('a no-material product is given a Mild chip', A,
     'Pure Thunder dual (chip **Aggressive**)', 0,
     'Pure Thunder dual (chip **Moderate**)'),

    # ---- the five that display a chip and cannot be reached by it ---------
    ('the five become four', A,
     '**Those five cards each display a loudness chip — one Aggressive and four '
     'Moderate —\nand no loudness filter will return them.**', 0,
     '**Those four cards each display a loudness chip — one Aggressive and three '
     'Moderate —\nand no loudness filter will return them.**'),
    ('the chip split is changed', A,
     'one Aggressive and four Moderate', 0, 'two Aggressive and three Moderate'),
    ('a chip is moved in the material walk', D, '"chip": "Aggressive"', 0,
     '"chip": "Mild"'),
    ('a loudness page loses a card', L, '"i": 30,', 0, '"i": 29,'),

    # ---- the page counts --------------------------------------------------
    ('the Stainless page count drifts', A,
     '22 pages of Stainless Steel, 6 of Aluminized Steel, 1 of Steel', 0,
     '21 pages of Stainless Steel, 6 of Aluminized Steel, 1 of Steel'),
    ('the total page count drifts', A, 'all 29 pages of all three material values', 0,
     'all 28 pages of all three material values'),
    ('a Stainless page is dropped', D,
     '"Showing 601-630 of 652 Exhaust Systems"', 0,
     '"Showing 601-630 of 650 Exhaust Systems"'),

    # ---- honesty and provenance -------------------------------------------
    ('a test claim is added', A, '**We did not fit, drive or listen to any product here.**',
     0, '**We fitted and listened to several of these products.**'),
    ('the category bound is deleted', A, '**This is one category, not the site.**', 0,
     'This is every category on the site.'),
    ('the material claim is promoted to fact', A,
     'not something this article determines', 0,
     'confirmed by our own inspection'),
    ('the no-diagnosis bound is deleted', A, 'counted, not diagnosed', 0,
     'counted and diagnosed'),
    ('intent is alleged', A, 'we make no claim about it', 0,
     'the retailer built it this way deliberately'),
    ('commission language is added', A, '## Sources', 0,
     'We may earn a commission on these links.\n\n## Sources'),
    ('affiliate language is added', A, '## Sources', 0,
     'These are affiliate links.\n\n## Sources'),
    ('the capture citation is broken', A,
     '`content/data/silverado-exhaust-material-2026-12-06.json`', 0,
     '`content/data/material.json`'),
    ('the full-read citation is broken', A,
     '`content/data/silverado-exhaust-material-full-2026-12-06.json`', 0,
     '`content/data/material-full.json`'),
    ('the count script citation is broken', A,
     '`content/data/count-silverado-exhaust-material-2026-12-06.py`', 0,
     '`content/data/count-material.py`'),
]


def run():
    r = subprocess.run([sys.executable, 'verify109.py'], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def restore():
    for path, text in FILES.items():
        open(path, 'w', encoding='utf-8').write(text)


def main():
    base_rc, base_out = run()
    if base_rc != 0:
        print('BASELINE FAILS - fix the verifier before mutating:')
        print(base_out[-3000:])
        return 2
    m = re.search(r'assertions checked: (\d+)', base_out)
    print(f'baseline: clean ({m.group(1) if m else "?"} assertions)')

    caught = missed = skipped = 0
    misses = []
    for label, path, anchor, occurrence, replacement in MUTATIONS:
        text = FILES[path]
        if locate(text, anchor) <= occurrence:
            skipped += 1
            misses.append((label, 'ANCHOR ABSENT'))
            print(f'  SKIP    {label}')
            continue
        mutated = apply(text, anchor, occurrence, replacement)
        open(path, 'w', encoding='utf-8').write(mutated)
        try:
            rc, out = run()
        finally:
            restore()
        if rc != 0:
            caught += 1
            print(f'  CAUGHT  {label}')
        else:
            missed += 1
            misses.append((label, 'VERIFIER ACCEPTED THE MUTATION'))
            print(f'  MISSED  {label}')

    restore()
    print()
    print(f'mutations: {len(MUTATIONS)}   caught: {caught}   missed: {missed}   '
          f'skipped: {skipped}')
    if misses:
        print()
        for label, why in misses:
            print(f'  {why}: {label}')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
