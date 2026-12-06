"""Mutation tests for verify104.py.

Each mutation breaks one claim in the article, or one fact in the capture, runs the
verifier, and requires it to fail. A SKIP is not a pass: an anchor that could not be
found counts as a miss, exactly like one that wrongly accepted the mutation.

Three weak spots get their own mutations because an article of this shape invites them:

  * "all 51 returned the same set" would pass trivially if the population shrank, so the
    population guards are mutated (drop a category, drop a sibling, drop a tab);
  * "0 siblings report a smaller total" is a claim over a set that could be empty, so a
    sibling total is cut and the verifier must notice;
  * the 13/12/3/2 fitment table is derived from a second capture, so a product is moved
    into the wrong year window and the recomputed table must disagree with the prose.

Run: python3 verify104_mutations.py
"""
import re
import subprocess
import sys

from mutate_helper import apply, locate

A = 'content/articles/104-era-tabs-do-not-filter.md'
S = 'content/data/silverado-era-tabs-2026-12-06.json'
F = 'content/data/silverado-fitment-2026-12-06.json'

FILES = {A: open(A, encoding='utf-8').read(),
         S: open(S, encoding='utf-8').read(),
         F: open(F, encoding='utf-8').read()}

MUTATIONS = [
    # ---- metadata ----------------------------------------------------------
    ('status flipped to published', A, 'status: draft', 0, 'status: published'),
    ('slug changed', A, 'slug: era-tabs-do-not-filter', 0, 'slug: era-tabs'),
    ('vehicle moved off truck', A, 'vehicle: truck', 0, 'vehicle: sedan'),
    ('category changed', A, 'category: Engine', 0, 'category: Exterior'),
    ('published date drifts', A, 'published: 2026-12-06', 0, 'published: 2026-12-05'),
    ('the capture date drifts', A, '**6 December 2026**', 0, '**5 December 2026**'),

    # ---- the population guards --------------------------------------------
    ('a category is dropped from the capture', S,
     '"categories_captured": 17', 0, '"categories_captured": 16'),
    ('the sibling count drifts in the capture', S,
     '"sibling_comparisons": 51', 0, '"sibling_comparisons": 50'),
    ('the top-level count drifts in the capture', S,
     '"top_level_categories": 12', 0, '"top_level_categories": 11'),
    ('the subcategory count drifts in the capture', S,
     '"subcategories": 5', 0, '"subcategories": 4'),
    ('the article 17 becomes 16', A,
     'seventeen Silverado 1500 categories', 0, 'sixteen Silverado 1500 categories'),
    ('the article 51 becomes 50', A, '| Sibling URLs read | 51 |', 0,
     '| Sibling URLs read | 50 |'),
    ('the 12-4-36 table drifts', A, '| Top-level | 12 | 4 | 36 |', 0,
     '| Top-level | 11 | 4 | 36 |'),
    ('the 5-4-15 table drifts', A, '| Subcategory | 5 | 4 | 15 |', 0,
     '| Subcategory | 4 | 4 | 15 |'),
    ('the 51-51 total row drifts', A, '| **Total** | **17** | | **51** |', 0,
     '| **Total** | **17** | | **50** |'),

    # ---- the core 51-of-51 claim ------------------------------------------
    ('one sibling set is broken in the capture', S,
     '"same_set": true', 0, '"same_set": false'),
    ('one sibling counter is broken in the capture', S,
     '"same_counter": true', 0, '"same_counter": false'),
    ('one sibling order is broken in the capture', S,
     '"same_order": true', 0, '"same_order": false'),
    ('the identical-set total drifts in the capture', S,
     '"siblings_with_identical_product_set": 51', 0,
     '"siblings_with_identical_product_set": 50'),
    ('the identical-counter total drifts in the capture', S,
     '"siblings_with_identical_counter": 51', 0,
     '"siblings_with_identical_counter": 50'),
    ('the identical-order total drifts in the capture', S,
     '"siblings_with_identical_order": 46', 0,
     '"siblings_with_identical_order": 45'),
    ('the article says 50 identical sets', A,
     '| Returned an identical **product set** | **51** |', 0,
     '| Returned an identical **product set** | **50** |'),
    ('the article says 50 identical counters', A,
     '| Returned an identical **listing counter** | **51** |', 0,
     '| Returned an identical **listing counter** | **50** |'),
    ('the article says 47 identical orders', A,
     '| Returned an identical **product order** | 46 |', 0,
     '| Returned an identical **product order** | 47 |'),
    ('the reorder count drifts in the article', A, '| Reordered the same set | 5 |', 0,
     '| Reordered the same set | 4 |'),
    ('the headline 51 becomes 50', A,
     '**All 51 returned the same products. All 51 returned the same listing counter, total',
     0, '**All 50 returned the same products. All 50 returned the same listing counter, total'),

    # ---- an overlap is lowered so a sibling is no longer the whole page ----
    ('a sibling shares 29 of 30 in the capture', S,
     '"overlap_with_main": 30', 0, '"overlap_with_main": 29'),

    # ---- the counter never shrinks ----------------------------------------
    ('a sibling total falls below its category', S,
     '"showing": "Showing 1-30 of 3,120 Brakes"', 0,
     '"showing": "Showing 1-30 of 2,120 Brakes"'),
    ('the zero-smaller-totals claim drifts in the article', A,
     '| Reported a smaller total than their own category | **0** |', 0,
     '| Reported a smaller total than their own category | 1 |'),
    ('the zero-smaller-totals prose is dropped', A,
     '**Zero of the 51 sibling URLs reports a total smaller than its own category.**', 0,
     'Almost none of the 51 sibling URLs reports a smaller total.'),
    ('a quoted counter drifts', A, '`Showing 1-30 of 6,589 Lights`', 0,
     '`Showing 1-30 of 6,599 Lights`'),
    ('the exterior 10,000+ counter drifts', A,
     '`Showing 1-30 of 10,000+ Exterior`', 0, '`Showing 1-30 of 9,999 Exterior`'),
    ('the 6-product counter drifts', A,
     '`Showing 1-6 of 6 Cold Air Intake & Tuner Kits`', 0,
     '`Showing 1-7 of 7 Cold Air Intake & Tuner Kits`'),
    ('the 6-product category size drifts', S,
     '"category": "Cold Air Intake & Tuner Kits",\n   "products_on_page": 6', 0,
     '"category": "Cold Air Intake & Tuner Kits",\n   "products_on_page": 7'),

    # ---- the five reorderings ---------------------------------------------
    ('a reordering is renamed in the article', A,
     '| Brakes | `silverado-brakes-parts-2014.html` | same 30 | differs |', 0,
     '| Brakes | `silverado-brakes-parts-2007.html` | same 30 | differs |'),
    ('the exhaust reordering is dropped', A,
     '| Exhaust | `silverado-exhaust-2014.html` | same 30 | differs |', 0,
     '| Exhaust | `silverado-exhaust-2014.html` | same 30 | same |'),

    # ---- the era URL derivation -------------------------------------------
    ('the 12 becomes 13 in the article', A,
     '**Twelve of the 51 sibling URLs do not even share their category\'s slug.**', 0,
     '**Thirteen of the 51 sibling URLs do not even share their category\'s slug.**'),
    ('the key_fact says thirteen', A,
     'Twelve of the 51 sibling URLs do not share their category', 0,
     'Thirteen of the 51 sibling URLs do not share their category'),
    ('the bumpers slug is misquoted', A, '`silverado-bumper-2007.html`, singular', 0,
     '`silverado-bumpers-2007.html`, singular'),
    ('the catback slug is misquoted', A, '`silverado-catback-1999.html`, which does not', 0,
     '`silverado-exhaust-systems-1999.html`, which does not'),
    ('the intake tab is misquoted', A, '`/silverado-intake-parts-2014.html`', 0,
     '`/silverado-intake-2014.html`'),
    ('the category the 12 covers drifts', A,
     'Bed Covers, Bumpers, Exhaust Systems, Cold Air Intakes\nand Tuner Kits', 0,
     'Bed Covers, Bumpers, Exhaust Systems and Cold Air Intakes'),

    # ---- the fitment cross-check ------------------------------------------
    ('the 13 becomes 14', A, '| 2019-2026 | 30 | 13 |', 0, '| 2019-2026 | 30 | 14 |'),
    ('the 12 becomes 11', A, '| 2014-2018 | 30 | 12 |', 0, '| 2014-2018 | 30 | 11 |'),
    ('the 3 becomes 4', A, '| 2007-2013 | 30 | 3 |', 0, '| 2007-2013 | 30 | 4 |'),
    ('the bolded 2 drifts', A, '| **1999-2006** | **30** | **2** |', 0,
     '| **1999-2006** | **30** | **3** |'),
    ('the 2-of-30 prose drifts', A,
     '**Click 1999-2006 and 2 of the 30 products fit a 1999-2006 truck.**', 0,
     '**Click 1999-2006 and 5 of the 30 products fit a 1999-2006 truck.**'),
    ('the 3-of-30 prose drifts', A, 'Click 2007-2013 and 3 of 30', 0,
     'Click 2007-2013 and 8 of 30'),
    # product #1 is on the cold air intake grid; moving it to 1999-2006 must break
    # the 13/12/3/2 table, because it stops fitting 2019-2026 and starts fitting 1999-2006
    ('a grid product is moved to the wrong era in the fitment capture', F,
     'cold-air-intake-45953d.html",\n   "year_start": 2019,\n   "year_end": 2026', 0,
     'cold-air-intake-45953d.html",\n   "year_start": 1999,\n   "year_end": 2006'),

    # ---- page sizes --------------------------------------------------------
    ('the other-sixteen claim drifts', A,
     'in the grid the other sixteen use', 0, 'in the grid the other fifteen use'),
    ('the lift kits page size drifts in the capture', S,
     '"category": "Lift Kits",\n   "products_on_page": 15', 0,
     '"category": "Lift Kits",\n   "products_on_page": 16'),
    ('the lift kits caveat number drifts', A,
     'It shows 15 products in a horizontal row layout', 0,
     'It shows 16 products in a horizontal row layout'),
    ('the lift kits caveat is deleted', A,
     '**Lift Kits renders a different card layout.**', 0,
     'Lift Kits is the same as the others.'),

    # ---- honesty and provenance -------------------------------------------
    ('a test claim is added', A, '**We did not fit, drive or test any product here.**', 0,
     '**We fitted and tested several of these products.**'),
    ('the single-read method is dropped', A, '**We read each URL once.**', 0,
     '**We re-read each URL many times.**'),
    ('the fitment bound is deleted', A,
     '**The fitment cross-check covers one category, not seventeen.**', 0,
     'The fitment cross-check covers every category.'),
    ('the survey bound is deleted', A,
     '**This is seventeen categories, not a survey of the site.**', 0,
     'This is every page on the site.'),
    ('intent is alleged', A, 'we make no claim about it', 0,
     'the retailer did this to inflate the categories'),
    ('a price is quoted', A, 'Two things survive.', 0, 'Two things survive above $99.'),
    ('commission language is added', A, 'Two things survive.', 0,
     'Two things survive. We may earn a commission.'),
    ('affiliate language is added', A, 'Two things survive.', 0,
     'Two things survive. All links are affiliate links.'),
    ('the era-tabs capture citation is broken', A,
     '`content/data/silverado-era-tabs-2026-12-06.json`', 0,
     '`content/data/era-tabs.json`'),
    ('the count script citation is broken', A,
     '`content/data/count-silverado-era-tabs-2026-12-06.py`', 0,
     '`content/data/count-era-tabs.py`'),
    ('the fitment capture citation is broken', A,
     '`content/data/silverado-fitment-2026-12-06.json`', 0,
     '`content/data/fitment.json`'),
]


def run():
    r = subprocess.run([sys.executable, 'verify104.py'], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def restore():
    for path, text in FILES.items():
        open(path, 'w', encoding='utf-8').write(text)


def main():
    base_rc, base_out = run()
    if base_rc != 0:
        print('BASELINE FAILS — fix the verifier before mutating:')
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

    print()
    print(f'mutations: {len(MUTATIONS)}')
    print(f'  caught : {caught}')
    print(f'  missed : {missed}')
    print(f'  skipped: {skipped}')
    if misses:
        print()
        for label, why in misses:
            print(f'  {why}: {label}')
    return 0 if missed == 0 and skipped == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
