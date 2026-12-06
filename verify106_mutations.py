"""Mutation tests for verify106.py.

Each mutation breaks one claim in the article, or one fact in the capture, runs the
verifier, and requires it to fail. A SKIP is not a pass: an anchor that could not be
found counts as a miss, exactly like one the verifier wrongly accepted.

This article's shape invites five specific kinds of blind spot, so each gets its own
mutations:

  * "the best engine never reaches half a year" is a claim over 28 years; a mutation
    that nudges one year's share, or the year it lives in, must be caught. The grid and
    the year totals can each be moved to produce the same wrong number, so both are hit;
  * the capture states the same fact twice - a per-year share object beside the grid it
    is computed from, a summary total beside the array it summarises - so a mutation
    landing in one is invisible to a check on the other unless both are read;
  * "two engines appear in no era but the newest" is a claim over a set of *zeros*, and
    an assertion that a count is zero passes trivially if the row vanished; the rows are
    mutated to prove the verifier reads them;
  * the multi-engine arithmetic (530 across 512) only balances if the products are
    counted, not the columns, so a product's engine list is mutated;
  * the article's own tables are the claim a reader sees, so each quoted figure is
    moved in the prose as well as in the data.

Run: python3 verify106_mutations.py
"""
import re
import subprocess
import sys

from mutate_helper import apply, locate

A = 'content/articles/106-year-is-half-the-question.md'
S = 'content/data/silverado-two-axis-2026-12-06.json'
F = 'content/data/silverado-fitment-2026-12-06.json'
E = 'content/data/silverado-era-fitment-2026-12-06.json'

FILES = {A: open(A, encoding='utf-8').read(),
         S: open(S, encoding='utf-8').read(),
         F: open(F, encoding='utf-8').read(),
         E: open(E, encoding='utf-8').read()}

MUTATIONS = [
    # ---- metadata ----------------------------------------------------------
    ('status flipped to published', A, 'status: draft', 0, 'status: published'),
    ('slug changed', A, 'slug: year-is-half-the-question', 0, 'slug: year-is-half'),
    ('vehicle moved off truck', A, 'vehicle: truck', 0, 'vehicle: sedan'),
    ('category changed', A, 'category: Engine', 0, 'category: Exterior'),
    ('published date drifts', A, 'published: 2026-12-06', 0, 'published: 2026-12-05'),
    ('the capture date drifts', A, '**6 December 2026**', 1, '**5 December 2026**'),

    # ---- population guards -------------------------------------------------
    ('the product total drifts', S, '"products_total": 516', 0, '"products_total": 515'),
    ('the labelled total drifts', S,
     '"products_with_a_year_window": 512', 0, '"products_with_a_year_window": 511'),
    ('the engine set loses the 3.0L', S,
     '"engines_named": [\n  "2.7L",\n  "3.0L",', 0,
     '"engines_named": [\n  "2.7L",'),
    ('the article 516 becomes 515', A, '**516 products**', 0, '**515 products**'),
    ('the article 512 becomes 511', A,
     '**All 512 products that carry a year window', 0,
     '**All 511 products that carry a year window'),
    ('the parenthetical count drifts', A, '516 of 516', 0, '515 of 516'),

    # ---- the year axis -----------------------------------------------------
    ('2009 loses a product in by_year', S, '"2009": 134', 0, '"2009": 133'),
    ('1999 loses a product in by_year', S, '"1999": 49', 0, '"1999": 48'),
    ('the article 2009 figure drifts', A, '| 2009 | 134 |', 0, '| 2009 | 133 |'),
    ('the article 1999 figure drifts', A, '| 1999 | 49 |', 0, '| 1999 | 48 |'),
    ('the widest-year prose drifts', A,
     '2009 is the widest year in the category at 134', 0,
     '2009 is the widest year in the category at 135'),
    ('the 2025 year total drifts in prose', A,
     'A 2025 truck has 98 intakes that will fit it.', 0,
     'A 2025 truck has 97 intakes that will fit it.'),

    # ---- the engine axis ---------------------------------------------------
    ('the 5.3L column drifts', S, '"5.3L": 170', 0, '"5.3L": 169'),
    ('the 2.7L column drifts', S, '"2.7L": 12', 0, '"2.7L": 11'),
    ('the article 5.3L figure drifts', A, '| 5.3L | 170 |', 0, '| 5.3L | 169 |'),
    ('the article 2.7L figure drifts', A, '| 2.7L | 12 |', 0, '| 2.7L | 11 |'),

    # ---- the two axes together ---------------------------------------------
    ('the 2025 5.3L cell drifts in the grid', S,
     '"2025": 33', 0, '"2025": 34'),
    ('the 2014 6.2L cell drifts in the grid', S,
     '"2014": 55', 0, '"2014": 54'),
    ('the article 2025/5.3L table cell drifts', A, '| 2025 | 98 | 5.3L | 33 |', 0,
     '| 2025 | 98 | 5.3L | 34 |'),
    ('the article 2014/6.2L table cell drifts', A, '| 2014 | 126 | 6.2L | 55 |', 0,
     '| 2014 | 126 | 6.2L | 54 |'),
    ('a named configuration drifts', S,
     '"engine": "2.7L",\n   "count": 12', 0, '"engine": "2.7L",\n   "count": 13'),
    ('the configuration table drifts', A, '| 2025, 2.7L | **12** |', 0,
     '| 2025, 2.7L | **13** |'),

    # ---- the under-half share claim ---------------------------------------
    ('one year\'s share drifts', S, '"best_pct": 23', 0, '"best_pct": 33'),
    ('the max-share summary drifts', S,
     '"max_best_engine_share": 45', 0, '"max_best_engine_share": 55'),
    ('the article 45 bound drifts', A,
     'The highest is 2014-2018 at 45%; the lowest is 2009-2013 at 23%.', 0,
     'The highest is 2014-2018 at 55%; the lowest is 2009-2013 at 23%.'),
    ('the article 23 bound drifts', A,
     'The highest is 2014-2018 at 45%; the lowest is 2009-2013 at 23%.', 0,
     'The highest is 2014-2018 at 45%; the lowest is 2009-2013 at 13%.'),
    ('the under-half claim is inverted', A,
     'In no model year does the best-covered engine account for even half of that year',
     0,
     'In every model year the best-covered engine accounts for over half of that year'),
    ('the 33-not-98 comparison drifts', A,
     'looking at 33 intakes, not 98', 0,
     'looking at 43 intakes, not 98'),

    # ---- the engines that vanish ------------------------------------------
    ('4.8L is given a product in 2019-2026', S,
     '"2019-2026": {\n   "products": 102,', 0,
     '"2019-2026": {\n   "products": 103,'),
    ('the era product count drifts', S, '"products": 102', 0, '"products": 101'),
    ('the article 102 figure drifts', A,
     'as one undifferentiated block of 102', 0,
     'as one undifferentiated block of 101'),
    ('the era table 2019-2026 row drifts', A, '| 2019-2026 | 0 | 0 | 12 | 9 |', 0,
     '| 2019-2026 | 0 | 0 | 12 | 8 |'),
    ('the era table 2014-2018 row drifts', A, '| 2014-2018 | **0** | **0** | 0 | 0 |', 0,
     '| 2014-2018 | 3 | **0** | 0 | 0 |'),
    ('the article 12-and-9 prose drifts', A,
     'with **12 and 9 products** respectively', 0,
     'with **12 and 8 products** respectively'),
    ('the 4.8L all-year total drifts in prose', A,
     'have 76 and 72 products named for their engine', 0,
     'have 76 and 71 products named for their engine'),
    ('the zero-in-two-eras claim is weakened', A,
     '**zero of them are in the 2014-2018 or 2019-2026 eras.**', 0,
     '**few of them are in the 2014-2018 or 2019-2026 eras.**'),

    # ---- the multi-engine arithmetic --------------------------------------
    ('the article 530 sum drifts', A,
     'Those columns sum to 530 across 512 products', 0,
     'Those columns sum to 520 across 512 products'),
    ('the 15-and-1 split drifts', A, 'fifteen name two, and one names four', 0,
     'sixteen name two, and none names four'),
    ('a product loses an engine', F,
     '(19-26 5.3L, 6.2L Silverado 1500)', 0, '(19-26 5.3L Silverado 1500)'),
    ('the four-engine product loses an engine', F,
     '(07-08 4.8L, 5.3L, 6.0L, 6.2L Silverado 1500 w/ Electric Fan)', 0,
     '(07-08 4.8L, 5.3L, 6.0L Silverado 1500 w/ Electric Fan)'),

    # ---- the listing controls ---------------------------------------------
    ('the sort dropdown is denied', A, '**sort** dropdown', 0, '**filter** dropdown'),
    ('an engine filter is claimed to exist', A,
     'There is no displacement filter in that rail, and no year filter either.',
     0,
     'There is a displacement filter in that rail, and a year filter too.'),
    ('a group is dropped from the rail list', A,
     'California Emissions, Brand, Price, Customer\nReviews.',
     0,
     'California Emissions, Brand, Customer\nReviews.'),
    ('the Engine link explanation is inverted', A,
     'as a link to the Engine *category*', 0, 'as an engine filter'),

    # ---- the era notes -----------------------------------------------------
    ('the 2019-2026 note gains an engines line', E,
     'Fitment Includes 2019, 2020, 2021, 2022, 2023, 2024, & 2026 Chevrolet Silverado 1500',
     0,
     'Fitment Includes 2019, 2020, 2021, 2022, 2023, 2024, & 2026 Chevrolet Silverado 1500 Engines: 2.7L'),
    ('the no-engines claim is dropped', A, 'the note lists **no engines at all**', 0,
     'the note lists every engine'),
    ('the quoted Vortec list drifts', A,
     '`4.3L Vortec V6, 4.8L Vortec V8, 5.3L Vortec V8, 6.0L Vortec V8`', 0,
     '`4.3L Vortec V6, 5.3L Vortec V8, 6.0L Vortec V8`'),
    ('the quoted EcoTec3 list drifts', A,
     '`4.3L EcoTec3 V6, 5.3L EcoTec3 V8, 6.2L EcoTec3 V8`', 0,
     '`4.3L EcoTec3 V6, 5.3L EcoTec3 V8`'),
    ('the Flex-Fuel engine is dropped from the quote', A,
     '5.3L Flex-Fuel Vortec V8', 0, '5.3L Vortec V8'),
    ('the 2007-2013 note loses its Flex-Fuel engine', E,
     '5.3L Flex-Fuel Vortec V8', 0, '5.3L Vortec V8'),

    # ---- honesty and provenance -------------------------------------------
    ('a test claim is added', A, '**We did not fit, drive or test any product here.**', 0,
     '**We fitted and tested several of these products.**'),
    ('the category bound is deleted', A, '**This is one category, not the site.**', 0,
     'This is every category on the site.'),
    ('the fitment-guarantee bound is deleted', A,
     '**A named engine is a claim by the listing, not a guarantee.**', 0,
     'A named engine is a guarantee of fitment.'),
    ('the excluded-parts disclosure is deleted', A,
     '**The four universal parts are excluded from every count.**', 0,
     'Every product is counted.'),
    ('intent is alleged', A, 'and we make no claim\nabout it', 0,
     'and the retailer chose this to hide the gap'),
    ('a price is quoted', A,
     'The word "Engine" does appear on the page', 0,
     'The word "Engine" does appear on the page, on parts from $249.'),
    ('commission language is added', A,
     'The word "Engine" does appear on the page', 0,
     'The word "Engine" does appear on the page. We may earn a commission.'),
    ('affiliate language is added', A,
     'The word "Engine" does appear on the page', 0,
     'The word "Engine" does appear on the page. These are affiliate links.'),
    ('the two-axis capture citation is broken', A,
     '`content/data/silverado-two-axis-2026-12-06.json`', 0,
     '`content/data/two-axis.json`'),
    ('the count script citation is broken', A,
     '`content/data/count-silverado-two-axis-2026-12-06.py`', 0,
     '`content/data/count-two-axis.py`'),
    ('the fitment capture citation is broken', A,
     '`content/data/silverado-fitment-2026-12-06.json`', 0,
     '`content/data/fitment.json`'),
]


def run():
    r = subprocess.run([sys.executable, 'verify106.py'], capture_output=True, text=True)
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
    print(f'mutations: {len(MUTATIONS)}   caught: {caught}   missed: {missed}   skipped: {skipped}')
    if misses:
        print()
        for label, why in misses:
            print(f'  {why}: {label}')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
