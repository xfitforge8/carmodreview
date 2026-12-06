"""Mutation tests for verify110.py.

Each mutation breaks one claim in the article, or one fact in the capture, runs the
verifier, and requires it to fail. A SKIP is not a pass: an anchor that could not be
found counts as a miss, exactly like one the verifier wrongly accepted.

This article's shape invites five kinds of blind spot, and each gets its own mutations:

  * "the group is rendered twice" is a claim about two blocks agreeing. A field is
    mutated in each block in turn, so a verifier that compares only names, or only
    counts, is caught;

  * "an unmatched brand serves eight cards and no counter" is a claim about an absence.
    Both halves are mutated separately - the counter is restored, and the card count is
    moved - because a verifier that checks only one cannot see the other;

  * the brand table is 30 rows and no aggregate notices a single wrong cell, so cells
    are mutated in the top, the middle and the bottom of the ranking;

  * the XForce pair is two facts that agree by coincidence of arithmetic (5 + 1 = 6).
    The split is moved and the URL results are made to disagree, in separate mutations;

  * the same figure is stated in prose, in a table and in the data, so a number the
    article quotes is mutated wherever a reader could see it.

Run: python3 verify110_mutations.py
"""
import re
import subprocess
import sys

from mutate_helper import apply, locate

A = 'content/articles/110-brand-filter-731-of-838.md'
D = 'content/data/silverado-exhaust-brand-facet-2026-12-06.json'

FILES = {p: open(p, encoding='utf-8').read() for p in (A, D)}

MUTATIONS = [
    # ---- metadata ---------------------------------------------------------
    ('status flipped to published', A, 'status: draft', 0, 'status: published'),
    ('slug changed', A, 'slug: brand-filter-731-of-838', 0, 'slug: brand-filter'),
    ('vehicle moved off truck', A, 'vehicle: truck', 0, 'vehicle: sedan'),
    ('category changed', A, 'category: Exhaust', 0, 'category: Engine'),
    ('published date drifts', A, 'published: 2026-12-06', 0, 'published: 2026-12-05'),
    ('a read date drifts', A, '**6 December 2026**', 0, '**5 December 2026**'),

    # ---- capture completeness ---------------------------------------------
    ('the capture records a failure', D, '"fails": []', 0, '"fails": ["probe"]'),
    ('the listing counter drifts', D, '"listing_total": 838', 0, '"listing_total": 837'),
    ('the capture date drifts', D, '"captured": "2026-12-06"', 0,
     '"captured": "2026-12-05"'),
    ('the rail head drifts', D, '"Showing 1-30 of 838 Exhaust Systems"', 0,
     '"Showing 1-30 of 837 Exhaust Systems"'),

    # ---- the group is rendered twice --------------------------------------
    ('a name in the first block drifts', D, '"name": "AFE",\n    "count": "108"', 0,
     '"name": "AFE Performance",\n    "count": "108"'),
    ('a count in the second block drifts', D, '"name": "MBRP",\n    "count": "89"', 0,
     '"name": "MBRP",\n    "count": "88"'),
    ('a target in the second block drifts', D, '"target": "/silverado-exhaust-systems-2007.html/f/?Brand=MBRP"', 1,
     '"target": "/silverado-exhaust-systems-2007.html/f/?Brand=MBRP%20Performance"'),
    ('a brand loses its duplicate block', D, '"name": "Pypes"', 0,
     '"name": "Pipes"'),
    ('a visible brand is hidden', D, '"hidden": false', 0, '"hidden": true'),
    ('the expander count drifts', D, '"text": "Show 22 More"', 0,
     '"text": "Show 32 More"'),
    ('the expander count drifts in the block text', D,
     'C&L 19 Show 22 More"', 0, 'C&L 19 Show 32 More"'),
    ('the rail node total drifts', D, '"facet_nodes": 101', 0, '"facet_nodes": 100'),

    # ---- what the counts add up to ----------------------------------------
    ('a top brand count drifts', D, '"name": "Borla",\n    "count": "102"', 0,
     '"name": "Borla",\n    "count": "103"'),
    ('a bottom brand count drifts', D, '"name": "Bigboz Exhaust",\n    "count": "1"', 0,
     '"name": "Bigboz Exhaust",\n    "count": "2"'),
    ('the brand sum drifts in the prose', A,
     '**The top five brands carry 425 of the 731 products, 58% of\neverything the filter '
     'can show.**', 0,
     '**The top five brands carry 425 of the 731 products, 68% of\neverything the filter '
     'can show.**'),
    ('the top-five figure drifts', A,
     '**The top five brands carry 425 of the 731 products, 58% of\neverything the filter '
     'can show.**', 0,
     '**The top five brands carry 435 of the 731 products, 58% of\neverything the filter '
     'can show.**'),
    ('the top-ten figure drifts', A, 'The top ten carry 593, or 81%.', 0,
     'The top ten carry 583, or 81%.'),
    ('the top-ten share drifts', A, 'The top ten carry 593, or 81%.', 0,
     'The top ten carry 593, or 91%.'),
    ('the naive sum drifts in the prose', A, 'gives 1462, which', 0,
     'gives 1472, which'),
    ('the false overcount drifts', A, 'looks like a 624-product', 0,
     'looks like a 634-product'),
    ('the doubled block is called triple', A,
     'It does not. It renders every brand twice.', 0,
     'It does not. It renders every brand three times.'),
    ('the doubling is dropped from the use-list', A,
     'This group renders every brand twice.', 0,
     'This group renders each brand once.'),
    ('the doubling claim is reversed', A,
     'it is\nexactly double 731', 0, 'it is\nexactly half 731'),

    # ---- the brand table --------------------------------------------------
    ('a top table row drifts', A, '| AFE | 108 |', 0, '| AFE | 118 |'),
    ('a middle table row drifts', A, '| Dynomax | 18 |', 0, '| Dynomax | 19 |'),
    ('a bottom table row drifts', A, '| Xforce | 1 |', 0, '| Xforce | 2 |'),
    ('the table Sum row drifts', A, '| **Sum** | **731** |', 0, '| **Sum** | **741** |'),
    ('a table row is reordered', A, '| Dynomax | 18 |\n| Carven Exhaust | 17 |', 0,
     '| Carven Exhaust | 17 |\n| Dynomax | 18 |'),
    ('two table rows are swapped at the top', A, '| AFE | 108 |\n| Borla | 102 |', 0,
     '| Borla | 102 |\n| AFE | 108 |'),
    ('a table row is duplicated', A, '| Pypes | 3 |', 0, '| Pypes | 3 |\n| Pypes | 3 |'),
    ('a brand is dropped from the table', A, '| Pypes | 3 |\n', 0, ''),

    # ---- XForce and Xforce ------------------------------------------------
    ('the XForce split drifts to 4 and 2', A,
     '**5 + 1 = 6, and six is what either URL\ngives you.**', 0,
     '**4 + 2 = 6, and six is what either URL\ngives you.**'),
    ('the XForce arithmetic is broken', A,
     '**5 + 1 = 6, and six is what either URL\ngives you.**', 0,
     '**5 + 1 = 7, and six is what either URL\ngives you.**'),
    ('the XForce upper result drifts', D,
     '"showing": "Showing 1-6 of 6 Exhaust Systems"', 2,
     '"showing": "Showing 1-5 of 5 Exhaust Systems"'),
    ('the third copy of the Xforce result drifts', D,
     '"showing": "Showing 1-6 of 6 Exhaust Systems"', 0,
     '"showing": "Showing 1-5 of 5 Exhaust Systems"'),
    ('the XForce card total drifts', D, '"n": 6,', 0, '"n": 5,'),
    ('the two XForce sets are made unequal', D, '"same_set": true', 0,
     '"same_set": false'),
    ('a fourth XForce card gains a capital', D, '"text": "Save Xforce Workhorse Series Dual', 0,
     '"text": "Save XForce Workhorse Series Dual'),
    ('the lowercase card becomes a different product', D,
     'Save Xforce Workhorse Series Dual Exhaust System', 0,
     'Save Xforce Outlaw Series Dual Exhaust System'),
    # ---- the card names ---------------------------------------------------
    ('the named count drifts', A,
     '| Card names one of the 30 brands | 721 |', 0,
     '| Card names one of the 30 brands | 722 |'),
    ('the unbranded count drifts', A,
     '| Card names none of them | **106** |', 0,
     '| Card names none of them | **107** |'),
    ('the product total drifts', A,
     '| **Distinct exhaust products** | **827** |', 0,
     '| **Distinct exhaust products** | **828** |'),
    ('the distinct-name count drifts', A,
     'Thirty-six distinct names across 106 products.', 0,
     'Thirty-five distinct names across 106 products.'),
    ('a quoted unbranded name is altered', A,
     'Mach 40 Dual Exhaust System with Black Tips; Side Exit', 0,
     'Mach 41 Dual Exhaust System with Black Tips; Side Exit'),
    ('an unbranded name gains a brand', D,
     'Mach 44 Dual Exhaust System with Polished Tips', 0,
     'Borla Mach 44 Dual Exhaust System with Polished Tips'),

    # ---- what an unknown brand does ---------------------------------------
    ('an unmatched brand gains a counter', D,
     '"showing": "",\n   "results_n": 8', 0,
     '"showing": "Showing 1-8 of 8 Exhaust Systems",\n   "results_n": 8'),
    ('the second unmatched brand gains a counter', D,
     '"showing": "",\n   "results_n": 8', 1,
     '"showing": "Showing 1-8 of 8 Exhaust Systems",\n   "results_n": 8'),
    ('the fallback card count drifts', D, '"results_n": 8', 0, '"results_n": 7'),
    ('a listed brand loses its counter', D,
     '"showing": "Showing 1-30 of 102 Exhaust Systems"', 0,
     '"showing": "Showing 1-30 of 101 Exhaust Systems"'),
    ('the Corsa counter drifts', D,
     '"showing": "Showing 1-30 of 46 Exhaust Systems"', 0,
     '"showing": "Showing 1-30 of 45 Exhaust Systems"'),
    ('the empty filter stops being the category', D,
     '"showing": "Showing 1-30 of 838 Exhaust Systems"', 2,
     '"showing": "Showing 1-30 of 837 Exhaust Systems"'),
    ('the probe table drops a row', A, '| `Brand=` (empty) |', 0, '| `Brand=empty` |'),
    ("the probe table's typo row is renamed", A,
     '`Brand=Magnaflo` (not listed, typo)', 0, '`Brand=Magnaflow` (not listed, typo)'),
    ('a fallback card is made an exhaust system', A,
     'They are whatever the page has to hand: a cold air intake, a throttle body spacer, a set\n'
     'of LED tail lights, a tuner.', 0,
     'They are all exhaust systems from other categories.'),
    ('the fallback grid is given a different class', D,
     '"cls": "col_9 image_grid results"', 0, '"cls": "col_9 image_grid"'),

    # ---- honesty and provenance -------------------------------------------
    ('a test claim is added', A, '**We did not fit, drive or listen to any product here.**',
     0, '**We fitted and listened to several of these products.**'),
    ('the category bound is deleted', A, '**This is one category, not the site.**', 0,
     'This is every category on the site.'),
    ('the name-not-maker bound is deleted', A,
     '**"No brand in the name" is not "no manufacturer".**', 0,
     '**An unbranded product has no manufacturer.**'),
    ('the unmeasured bound is deleted', A,
     'was not measured', 0, 'was fully characterised'),
    ('intent is alleged', A, 'we make no claim about it', 0,
     'the retailer built it this way deliberately'),
    ('commission language is added', A, '## Sources', 0,
     'We may earn a commission on these links.\n\n## Sources'),
    ('affiliate language is added', A, '## Sources', 0,
     'These are affiliate links.\n\n## Sources'),
    ('the capture citation is broken', A,
     '`content/data/silverado-exhaust-brand-facet-2026-12-06.json`', 0,
     '`content/data/brand-facet.json`'),
    ('the count script citation is broken', A,
     '`content/data/count-silverado-exhaust-brand-2026-12-06.py`', 0,
     '`content/data/count-brand.py`'),
]


def run():
    r = subprocess.run([sys.executable, 'verify110.py'], capture_output=True, text=True)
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
