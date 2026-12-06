"""Mutation tests for verify105.py.

Each mutation breaks one claim in the article, or one fact in the capture, runs the
verifier, and requires it to fail. A SKIP is not a pass: an anchor that could not be
found counts as a miss, exactly like one the verifier wrongly accepted.

Four weak spots get their own mutations because an article of this shape invites them:

  * "all 51 returned the same grid" passes trivially if the population shrank, so the
    population guards are mutated (drop a category, drop a sibling, drop a reading);
  * "the note names its own era" is a claim over readings that could be empty, so a
    note is made to name a different era;
  * the 98/96 product-side figures come from a second capture, so a product is moved
    out of 2025 and the recomputed coverage must disagree with the prose;
  * the capture carries summary totals beside the array they summarise, so each is
    mutated to prove the verifier reads both.

Run: python3 verify105_mutations.py
"""
import re
import subprocess
import sys

from mutate_helper import apply, locate

A = 'content/articles/105-era-tabs-change-the-note-not-the-parts.md'
S = 'content/data/silverado-era-fitment-2026-12-06.json'
F = 'content/data/silverado-fitment-2026-12-06.json'

FILES = {A: open(A, encoding='utf-8').read(),
         S: open(S, encoding='utf-8').read(),
         F: open(F, encoding='utf-8').read()}

MUTATIONS = [
    # ---- metadata ----------------------------------------------------------
    ('status flipped to published', A, 'status: draft', 0, 'status: published'),
    ('slug changed', A, 'slug: era-tabs-change-the-note-not-the-parts', 0, 'slug: era-tabs'),
    ('vehicle moved off truck', A, 'vehicle: truck', 0, 'vehicle: sedan'),
    ('category changed', A, 'category: Engine', 0, 'category: Exterior'),
    ('published date drifts', A, 'published: 2026-12-06', 0, 'published: 2026-12-05'),
    ('the capture date drifts', A, '**6 December 2026**', 1, '**5 December 2026**'),

    # ---- the population guards --------------------------------------------
    ('a category is dropped from the capture', S,
     '"categories_captured": 17', 0, '"categories_captured": 16'),
    ('the era-reading count drifts', S,
     '"era_readings": 68', 0, '"era_readings": 67'),
    ('the sibling count drifts', S,
     '"sibling_readings": 51', 0, '"sibling_readings": 50'),
    ('the article 51 becomes 50', A, '| Era URLs read | 51 |', 0,
     '| Era URLs read | 50 |'),
    ('the article 68 becomes 67', A, '| H1 names its own era | 68 of 68 |', 0,
     '| H1 names its own era | 67 of 68 |'),

    # ---- the core 51-of-51 claim ------------------------------------------
    ('one sibling grid is broken in the capture', S,
     '"same_grid_as_default": true', 1, '"same_grid_as_default": false'),
    ('one sibling counter is broken in the capture', S,
     '"same_counter_as_default": true', 1, '"same_counter_as_default": false'),
    ('one sibling H1 stops naming its era', S,
     '"h1_mentions_era": true', 0, '"h1_mentions_era": false'),
    ('the identical-grid total drifts in the capture', S,
     '"siblings_with_identical_grid": 51', 0, '"siblings_with_identical_grid": 50'),
    ('the identical-counter total drifts in the capture', S,
     '"siblings_with_identical_counter": 51', 0,
     '"siblings_with_identical_counter": 50'),
    ('the article says 50 identical grids', A,
     '| Returned an identical **product set** | **51** |', 0,
     '| Returned an identical **product set** | **50** |'),
    ('the article says 50 identical counters', A,
     '| Returned an identical **listing counter** | **51** |', 0,
     '| Returned an identical **listing counter** | **50** |'),
    ('the prose 51-times-out-of-51 becomes 50', A,
     'identical 51 times out of 51.', 0, 'identical 50 times out of 51.'),

    # ---- the Fitment Includes note ---------------------------------------
    ('a note is made to name a different era', S,
     'Fitment Includes 2014, 2015, 2016, 2017, 2018 Chevrolet Silverado 1500 LT, WT, LS', 0,
     'Fitment Includes 2014, 2015, 2016, 2017 Chevrolet Silverado 1500 LT, WT, LS'),
    ('the note-matches-own-era total drifts', S,
     '"readings_whose_fitment_names_their_whole_era": 51', 0,
     '"readings_whose_fitment_names_their_whole_era": 50'),
    ('the sibling-note total drifts', S,
     '"sibling_readings_whose_fitment_names_their_whole_era": 51', 0,
     '"sibling_readings_whose_fitment_names_their_whole_era": 50'),
    ('the article 2019-2026 note row drifts', A,
     '| 2019-2026 | 2019, 2020, 2021, 2022, 2023, 2024, & 2026 |', 0,
     '| 2019-2026 | 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |'),
    ('the article 1999-2006 note row drifts', A,
     '| 1999-2006 | 1999, 2000, 2001, 2002, 2003, 2004, 2005, 2006 |', 0,
     '| 1999-2006 | 1999, 2000, 2001, 2002, 2003, 2004, 2005 |'),
    ('the quoted Vortec engine list drifts', A,
     '`4.3L Vortec V6, 4.8L Vortec V8,\n5.3L Vortec V8, 6.0L Vortec V8`', 0,
     '`4.3L Vortec V6,\n5.3L Vortec V8, 6.0L Vortec V8`'),
    ('the quoted EcoTec3 engine list drifts', A,
     '`4.3L EcoTec3 V6, 5.3L EcoTec3 V8,\n6.2L EcoTec3 V8`', 0,
     '`4.3L EcoTec3 V6, 5.3L EcoTec3 V8`'),

    # ---- the 2025 gap ------------------------------------------------------
    ('the 2025 omission count drifts', S,
     '"categories_whose_default_fitment_omits_2025": 17', 0,
     '"categories_whose_default_fitment_omits_2025": 16'),
    ('2025 is restored to the default note in the capture', S,
     'Fitment Includes 2019, 2020, 2021, 2022, 2023, 2024, & 2026 Chevrolet Silverado 1500', 0,
     'Fitment Includes 2019, 2020, 2021, 2022, 2023, 2024, 2025, & 2026 Chevrolet Silverado 1500'),
    ('the article claims 2025 is present', A, '**2025 is not in it.**', 0,
     '**2025 is in it.**'),

    # ---- the product side: 98 / 96 ---------------------------------------
    ('a 2025 product is moved out of its window', F,
     '"year_start": 2019,\n   "year_end": 2026', 0,
     '"year_start": 2019,\n   "year_end": 2024'),
    ('the article 98 becomes 97', A, '**98 cover model year 2025 and 96 cover 2026**', 0,
     '**97 cover model year 2025 and 96 cover 2026**'),
    ('the article 96 becomes 95', A, '**98 cover model year 2025 and 96 cover 2026**', 0,
     '**98 cover model year 2025 and 95 cover 2026**'),
    ('the 512 denominator drifts', A, '98 of 512 products cover it', 0,
     '98 of 500 products cover it'),
    ('the article drops the omitted-year point', A,
     'More of them cover the year the note omits than the year it lists.', 0,
     'The note and the products agree.'),

    # ---- the 2-of-30 cross-check -----------------------------------------
    ('the article 2 becomes 5', A,
     '2 of the 30 products shown fit a 1999-2006 truck', 0,
     '5 of the 30 products shown fit a 1999-2006 truck'),

    # ---- honesty and provenance -------------------------------------------
    ('a test claim is added', A, '**We did not fit, drive or test any product here.**', 0,
     '**We fitted and tested several of these products.**'),
    ('the single-read method is dropped', A, '**We read each URL once.**', 0,
     '**We re-read each URL many times.**'),
    ('the product-side bound is deleted', A,
     '**The 98-of-512 check covers one category, not seventeen.**', 0,
     'The 98-of-512 check covers every category.'),
    ('the survey bound is deleted', A,
     '**This is seventeen categories, not a survey of the site.**', 0,
     'This is every page on the site.'),
    ('intent is alleged', A, 'we make no claim about\nit', 0,
     'the retailer built it this way to inflate the counts'),
    ('a price is quoted', A, 'It is also the reason the widget is easy to believe.', 0,
     'It is also the reason the widget is easy to believe, at $249.'),
    ('commission language is added', A,
     'It is also the reason the widget is easy to believe.', 0,
     'It is also the reason the widget is easy to believe. We may earn a commission.'),
    ('affiliate language is added', A,
     'It is also the reason the widget is easy to believe.', 0,
     'It is also the reason the widget is easy to believe. All links are affiliate links.'),
    ('the era-fitment capture citation is broken', A,
     '`content/data/silverado-era-fitment-2026-12-06.json`', 0,
     '`content/data/era-fitment.json`'),
    ('the count script citation is broken', A,
     '`content/data/count-silverado-era-fitment-2026-12-06.py`', 0,
     '`content/data/count-era-fitment.py`'),
    ('the fitment capture citation is broken', A,
     '`content/data/silverado-fitment-2026-12-06.json`', 0,
     '`content/data/fitment.json`'),
]


def run():
    r = subprocess.run([sys.executable, 'verify105.py'], capture_output=True, text=True)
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
