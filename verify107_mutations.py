"""Mutation tests for verify107.py.

A SKIP is not a pass: an anchor that could not be found counts as a miss, exactly like
one the verifier wrongly accepted.

Blind spots this article's shape invites, each with its own mutations:

  * the three-way split is the article's spine, and each class is also a summary field
    in the capture - a mutation to either the field or the products must be caught;
  * 'the three sum to 28' passes trivially if the population shrinks, so the population
    itself is mutated;
  * the exclusion is defined by the presence of 'Excluding Hybrid', so a product is moved
    between the naming and excluding classes to prove both are read;
  * the era note is read from a different capture than the products, so the note's trim
    list is mutated in its own file;
  * the article quotes the same figures in a table and in prose, so both are moved.

Run: python3 verify107_mutations.py
"""
import re
import subprocess
import sys

from mutate_helper import apply, locate

A = 'content/articles/107-era-note-advertises-the-hybrid.md'
S = 'content/data/silverado-hybrid-2026-12-06.json'
F = 'content/data/silverado-fitment-2026-12-06.json'
E = 'content/data/silverado-era-fitment-2026-12-06.json'

FILES = {A: open(A, encoding='utf-8').read(),
         S: open(S, encoding='utf-8').read(),
         F: open(F, encoding='utf-8').read(),
         E: open(E, encoding='utf-8').read()}

MUTATIONS = [
    # ---- metadata ----------------------------------------------------------
    ('status flipped to published', A, 'status: draft', 0, 'status: published'),
    ('slug changed', A, 'slug: era-note-advertises-the-hybrid', 0, 'slug: era-note'),
    ('vehicle moved off truck', A, 'vehicle: truck', 0, 'vehicle: sedan'),
    ('category changed', A, 'category: Engine', 0, 'category: Exterior'),
    ('published date drifts', A, 'published: 2026-12-06', 0, 'published: 2026-12-05'),
    ('the capture date drifts', A, '**6 December 2026**', 1, '**5 December 2026**'),

    # ---- population guards -------------------------------------------------
    ('the product total drifts', S, '"products_total": 516', 0, '"products_total": 515'),
    ('the labelled total drifts', S,
     '"products_with_a_year_window": 512', 0, '"products_with_a_year_window": 511'),
    ('the page count drifts', S, '"pages_read": 18', 0, '"pages_read": 17'),
    ('the article 18 pages drifts', A, 'All **18 listing pages**', 0, 'All **17 listing pages**'),
    ('the listing total drifts', S, '"listing_total": 516', 0, '"listing_total": 515'),
    ('a live page loses its counter', S, '"lo": 31,', 0, '"lo": 32,'),
    ('the article 516 drifts', A, '**516 products**', 0, '**515 products**'),
    ('the live paren count drifts', S,
     '"distinct_parentheticals_live": 86', 0, '"distinct_parentheticals_live": 85'),

    # ---- the three-way split ----------------------------------------------
    ('the 28 drifts', S,
     '"products_covering_2009_and_naming_6_0L": 28', 0,
     '"products_covering_2009_and_naming_6_0L": 27'),
    ('the article 28 drifts', A,
     'cover model year 2009 and name the\n6.0L. **Eleven', 0,
     'cover model year 2009 and name the\n6.0L. **Twelve'),
    ('the names count drifts', S,
     '"of_those_naming_the_hybrid": 4', 0, '"of_those_naming_the_hybrid": 5'),
    ('the excludes count drifts', S,
     '"of_those_excluding_the_hybrid": 11', 0, '"of_those_excluding_the_hybrid": 10'),
    ('the silent count drifts', S,
     '"of_those_silent_on_the_hybrid": 13', 0, '"of_those_silent_on_the_hybrid": 12'),
    ('the article names row drifts', A, '| Names the Hybrid | **4** |', 0,
     '| Names the Hybrid | **5** |'),
    ('the article excludes row drifts', A, '| Explicitly excludes the Hybrid | **11** |', 0,
     '| Explicitly excludes the Hybrid | **10** |'),
    ('the article silent row drifts', A, '| Silent on the Hybrid | 13 |', 0,
     '| Silent on the Hybrid | 12 |'),

    # ---- a product moved between classes ----------------------------------
    ('a naming product loses its hybrid mention', F,
     '(2009 6.0L Hybrid Silverado 1500)', 0, '(2009 6.0L Silverado 1500)'),
    ('an excluding product loses its exclusion', F,
     '(2009 6.0L Silverado 1500, Excluding Hybrid)', 0,
     '(2009 6.0L Silverado 1500)'),
    ('an excluding product claims to include instead', F,
     '(2009 6.0L Silverado 1500, Excluding Hybrid)', 0,
     '(2009 6.0L Hybrid Silverado 1500)'),

    # ---- the wider year population ----------------------------------------
    ('the 134 drifts', S, '"products_covering_2009": 134', 0,
     '"products_covering_2009": 133'),
    ('the article 134 drifts', A, 'you get **134 products**', 0, 'you get **133 products**'),
    ('the silent share block drifts', S,
     '"covering_2009_by_class": {\n  "silent": 119,', 0,
     '"covering_2009_by_class": {\n  "silent": 118,'),
    ('the article silent row (wide table) drifts', A,
     '| Silent on the Hybrid | 119 | 89% |', 0,
     '| Silent on the Hybrid | 118 | 89% |'),
    ('the article names row (wide table) drifts', A,
     '| Names the Hybrid | **4** | **3%** |', 0,
     '| Names the Hybrid | **5** | **3%** |'),
    ('the 4-of-134 prose drifts', A, 'Four products out of 134.', 0,
     'Five products out of 134.'),

    # ---- the era note -----------------------------------------------------
    ('the hybrid is removed from the trim list', E,
     'LS, WT, LT, LTZ, Hybrid, XFE', 0, 'LS, WT, LT, LTZ, XFE'),
    ('the advertising-category count drifts', S,
     '"categories_advertising_hybrid_in_their_2007_2013_note": 17', 0,
     '"categories_advertising_hybrid_in_their_2007_2013_note": 16'),
    ('the captured trim list drifts', S,
     '"the_shared_trim_list": "LS, WT, LT, LTZ, Hybrid, XFE"', 0,
     '"the_shared_trim_list": "LS, WT, LT, LTZ, XFE"'),
    ('the article trim list drifts', A,
     '**LS, WT, LT, LTZ, Hybrid, XFE**', 0, '**LS, WT, LT, LTZ, XFE**'),
    ('the 17-of-17 prose drifts', A, 'Seventeen of seventeen categories', 0,
     'Sixteen of seventeen categories'),
    ('the lede stops naming the hybrid', A,
     'names "Hybrid" in its trim', 0, 'names no trims at all.** RESIDUAL:'),

    # ---- the exclusion syntax ---------------------------------------------
    ('the majority claim is inverted', A,
     'the exclusion is the *majority* statement', 0,
     'the mention is the *majority* statement'),
    ('the quoted exclusion drifts', A,
     '(2009 6.0L Silverado 1500, Excluding Hybrid)', 0,
     '(2009 6.0L Silverado 1500 Including Hybrid)'),
    ('the two-engine comparison is dropped', A,
     '`19-26 5.3L, 6.2L Silverado 1500`', 0, '`19-26 5.3L Silverado 1500`'),

    # ---- the both-sides observation ---------------------------------------
    ('the Airaid row drifts', A, '| Airaid | 2 products | 3 products |', 0,
     '| Airaid | 3 products | 2 products |'),
    ('the Corsa row drifts', A, '| Corsa Performance | 1 product | 1 product |', 0,
     '| Corsa Performance | 2 products | 1 product |'),
    ('a naming product is re-branded', S, '"brand": "Flowmaster"', 0,
     '"brand": "Airaid"'),
    ('a naming record is duplicated', S, '"parenthetical": "2009 6.0L Hybrid Silverado 1500 w/ Electric Cooling Fan",\n   "url": "',
     0, '"parenthetical": "2009 6.0L Silverado 1500, Excluding Hybrid",\n   "url": "'),

    # ---- the shared review counts -----------------------------------------
    ('the article 138 drifts', A, 'both display 138', 0, 'both display 139'),
    ('the article 232 drifts', A, 'both display 232', 0, 'both display 233'),

    # ---- the cooling-fan axis ---------------------------------------------
    ('the electric-fan count drifts', S,
     '"electric": 41,', 0, '"electric": 40,'),
    ('the mechanical count drifts', S, '"mechanical": 3,', 0, '"mechanical": 2,'),
    ('the unstated count drifts', S, '"unstated": 468', 0, '"unstated": 467'),
    ('the silent-on-hybrid count drifts', S,
     '"electric_fan_products_silent_on_hybrid": 36', 0,
     '"electric_fan_products_silent_on_hybrid": 35'),
    ('the article fan table drifts', A, '| `w/ Electric Cooling Fan` | 41 |', 0,
     '| `w/ Electric Cooling Fan` | 40 |'),
    ('the article 36-of-41 drifts', A, '**36 say nothing about the hybrid at all**', 0,
     '**35 say nothing about the hybrid at all**'),
    ('the 36-of-41 prose drifts', A, 'Thirty-six of forty-one are unrelated.', 0,
     'Thirty-five of forty-one are unrelated.'),
    ('the fan-independence sentence is inverted', A,
     'The fan\nrequirement and the hybrid exclusion are independent conditions', 0,
     'The fan\nrequirement and the hybrid exclusion are the same condition'),

    # ---- honesty and provenance -------------------------------------------
    ('a test claim is added', A, '**We did not fit, drive or test any product here.**', 0,
     '**We fitted and tested several of these products.**'),
    ('the engine-assignment bound is deleted', A,
     '**We did not verify that the 2009 Silverado Hybrid used the 6.0L from a manufacturer',
     0, '**We confirmed from GM that the 2009 Silverado Hybrid used the 6.0L'),
    ('the fitment bound is deleted', A,
     "**A parenthetical is the listing's claim, not a guarantee.**", 0,
     'A parenthetical is a guarantee of fitment.'),
    ('the scope bound is deleted', A,
     '**This is one category on one era URL.**', 0,
     'This is every category on every era URL.'),
    ('intent is alleged', A, 'we make no claim about\nit', 0,
     'the retailer built it this way deliberately'),
    ('a price is quoted', A,
     'Four products, four distinct URLs.', 0,
     'Four products, four distinct URLs, from $249.'),
    ('commission language is added', A,
     'Four products, four distinct URLs.', 0,
     'Four products, four distinct URLs. We may earn a commission.'),
    ('affiliate language is added', A,
     'Four products, four distinct URLs.', 0,
     'Four products, four distinct URLs. These are affiliate links.'),
    ('the hybrid capture citation is broken', A,
     '`content/data/silverado-hybrid-2026-12-06.json`', 0,
     '`content/data/hybrid.json`'),
    ('the count script citation is broken', A,
     '`content/data/count-silverado-hybrid-2026-12-06.py`', 0,
     '`content/data/count-hybrid.py`'),
    ('the era capture citation is broken', A,
     '`content/data/silverado-era-fitment-2026-12-06.json`', 0,
     '`content/data/era-fitment.json`'),
]


def run():
    r = subprocess.run([sys.executable, 'verify107.py'], capture_output=True, text=True)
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
