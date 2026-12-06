"""Mutation tests for verify103.py.

Each mutation breaks one claim in the article, or one fact in the capture, runs the
verifier, and requires it to fail. A SKIP is not a pass: an anchor that could not be
found counts as a miss, exactly like one that wrongly accepted the mutation.

The verifier for this article had three weak spots when it was first written and each
one gets mutated specifically:

  * a claim about a share of 512 that would still pass if the population changed, so the
    population guards get their own mutations;
  * a per-page claim over pages that could be empty, so page 11 and page 12 are forced
    non-empty and the verifier must notice;
  * the era-tab block, where "same 30 products" would pass trivially if the lists were
    empty, so a mutation strips the card count and another strips a tab.

Run: python3 verify103_mutations.py
"""
import re
import subprocess
import sys

from mutate_helper import apply, locate

A = 'content/articles/103-intake-fitment-coverage-2019-2026.md'
S = 'content/data/silverado-fitment-2026-12-06.json'

FILES = {A: open(A, encoding='utf-8').read(),
         S: open(S, encoding='utf-8').read()}

MUTATIONS = [
    # ---- metadata ----------------------------------------------------------
    ('status flipped to published', A, 'status: draft', 0, 'status: published'),
    ('slug changed', A, 'slug: intake-fitment-coverage-2019-2026', 0,
     'slug: intake-fitment-coverage'),
    ('vehicle moved off truck', A, 'vehicle: truck', 0, 'vehicle: sedan'),
    ('category changed', A, 'category: Engine', 0, 'category: Exhaust'),
    ('published date drifts', A, 'published: 2026-12-06', 0, 'published: 2026-12-05'),

    # ---- the headline 102 / 512 -------------------------------------------
    ('102 of 512 becomes 103 of 512', A, '**102 of those 512 fit inside 2019-2026', 0,
     '**103 of those 512 fit inside 2019-2026'),
    ('the 410 becomes 409', A, 'The other 410 do', 0, 'The other 409 do'),
    ('the key_fact ratio drifts', A, '410 of its 512 fitment-labelled products', 0,
     '400 of its 512 fitment-labelled products'),
    ('the population in the key_fact drifts', A, '410 of its 512 fitment-labelled', 0,
     '410 of its 516 fitment-labelled'),
    ('the era table row drifts', A, '| 2019-2026 | 102 | 19.9% |', 0,
     '| 2019-2026 | 103 | 19.9% |'),
    ('the 2007-2013 era count drifts', A, '| **2007-2013** | **203** | **39.6%** |', 0,
     '| **2007-2013** | **202** | **39.6%** |'),
    ('the 2014-2018 era count drifts', A, '| 2014-2018 | 133 | 26.0% |', 0,
     '| 2014-2018 | 132 | 26.0% |'),
    ('the 1999-2006 era count drifts', A, '| 1999-2006 | 74 | 14.5% |', 0,
     '| 1999-2006 | 73 | 14.5% |'),
    ('the era shares drift', A, '**39.6%**', 0, '**39.7%**'),
    ('the twice-the-size claim drifts', A, 'almost exactly twice its size — 203', 0,
     'almost exactly three times its size — 203'),
    ('the second-smallest claim is dropped', A,
     '**2019-2026 is the second-smallest of the site\'s own four segments', 0,
     '**2019-2026 is the smallest of the site\'s own four segments'),
    ('the capture total drifts', S, '"listing_total": 516', 0, '"listing_total": 515'),
    ('the capture H1 drifts', S,
     '"category_h1": "2019-2026 Chevy Silverado Cold Air Intakes"', 0,
     '"category_h1": "2019-2026 Chevy Silverado 1500 Cold Air Intakes"'),
    ('the listing text drifts', S, '"Showing 1-30 of 516 Cold Air Intakes"', 0,
     '"Showing 1-30 of 512 Cold Air Intakes"'),

    # ---- the universal four ------------------------------------------------
    ('the universal count drifts', A, 'one AEM intake and three BLOX Racing velocity stacks', 0,
     'one AEM intake and two BLOX Racing velocity stacks'),
    ('the universal quote drifts', A, 'Universal; Some Adaptation May Be Required', 0,
     'Universal Fitment'),
    ('a universal card gains a year in the capture', S,
     '"year_start": null,\n   "year_end": null', 0,
     '"year_start": 2019,\n   "year_end": null'),

    # ---- windows and straddles --------------------------------------------
    ('26 windows becomes 25', A, '**26 distinct year windows.**', 0,
     '**25 distinct year windows.**'),
    ('the seven-window claim drifts', A, 'into seven windows and 2014-2018 into five', 0,
     'into six windows and 2014-2018 into five'),
    ('the 2008/2009 bridge count drifts', A, '| 2008 → 2009 | **9** |', 0,
     '| 2008 → 2009 | **8** |'),
    ('the 2006/2007 zero becomes one', A, '| 2006 → 2007 | **0** |', 0,
     '| 2006 → 2007 | **1** |'),
    ('the 2013/2014 zero becomes one', A, '| 2013 → 2014 | **0** |', 0,
     '| 2013 → 2014 | **1** |'),
    ('the 2018/2019 zero becomes one', A, '| 2018 → 2019 | **0** |', 0,
     '| 2018 → 2019 | **1** |'),
    ('the bridge is attributed to the wrong brand', A,
     'The nine exceptions are all Airaid modular intake\ntubes', 0,
     'The nine exceptions are all K&N intake\ntubes'),
    ('the bridge is claimed to cover two brands', A,
     'Airaid modular intake\ntubes and kits badged 07-13 or 07-09', 0,
     'Airaid and K&N intake\ntubes and kits badged 07-13 or 07-09'),
    ('the zero-bridge consequence is deleted', A,
     'A 2013 truck and a 2014 truck have literally no shared product', 0,
     'A 2013 truck and a 2014 truck share most products'),
    ('a straddling window is introduced in the capture', S,
     '/airaid-jr-synthamax-0713-48.html",\n   "year_start": 2007,\n   "year_end": 2013,', 0,
     '/airaid-jr-synthamax-0713-48.html",\n   "year_start": 2013,\n   "year_end": 2015,'),

    # ---- per-model-year coverage ------------------------------------------
    ('the 2009 figure drifts', A, '| **2009** | **134** |', 0, '| **2009** | **144** |'),
    ('the 2019 figure drifts', A, 'can use 90 of the 516', 0, 'can use 96 of the 516'),
    ('the 2026 figure drifts', A, '| 2026 | 96 |', 0, '| 2026 | 98 |'),
    ('the 49 row drifts', A, '| 1999-2002 | **49** each |', 0,
     '| 1999-2002 | **59** each |'),
    ('the best-year claim drifts', A,
     'The best-served model year in this category is 2009, with 134 products.', 0,
     'The best-served model year in this category is 2014, with 134 products.'),
    ('the spread ratio drifts', A, 'That is a 2.73× spread', 0, 'That is a 3.73× spread'),
    ('the worst-year figure drifts', A, 'The worst is 1999\nwith 49', 0,
     'The worst is 1999\nwith 40'),
    ('a coverage number drifts in the capture', S, '"2009": 134', 0, '"2009": 143'),

    # ---- page-level in-era counts -----------------------------------------
    ('page 1 count drifts', A, '| 2019-2026 | 13 |', 0, '| 2019-2026 | 14 |'),
    ('page 1 era row for 2014-2018 drifts', A, '| 2014-2018 | 12 |', 0,
     '| 2014-2018 | 11 |'),
    ('page 1 era row for 2007-2013 drifts', A, '| 2007-2013 | 3 |', 0,
     '| 2007-2013 | 4 |'),
    ('page 1 era row for 1999-2006 drifts', A, '| 1999-2006 | 2 |', 0,
     '| 1999-2006 | 3 |'),
    ('the 43 percent claim drifts', A, 'Thirteen of thirty, or 43%', 0,
     'Thirteen of thirty, or 53%'),
    ('page two is misnumbered', A, 'page two is 15 of', 0, 'page two is 13 of'),
    ('page four is misnumbered', A, '30, page four is 14', 0, '30, page four is 12'),
    ('pages 9 and 10 lose their product', A, 'Page 9 and page 10 have one apiece', 0,
     'Page 9 and page 10 have two apiece'),
    ('page 11 is claimed non-empty', A,
     '**Page 11 has zero products that fit a 2019-2026 truck.**', 0,
     '**Page 11 has two products that fit a 2019-2026 truck.**'),
    ('page 12 is claimed non-empty', A, 'Page 12 also has zero', 0,
     'Page 12 also has one'),
    ('an in-era product is moved onto page 11 in the capture', S,
     '/airaid-jr-synthamax-0713-48.html",\n   "year_start": 2007,\n   "year_end": 2013,', 0,
     '/airaid-jr-synthamax-0713-48.html",\n   "year_start": 2019,\n   "year_end": 2026,'),
    ('the 07-08 count drifts', A, 'the category contains 69 of them', 0,
     'the category contains 68 of them'),
    ('the 07-08 count drifts in the capture note', S,
     '69 of the 516 cards are 07-08 kits', 0,
     '59 of the 516 cards are 07-08 kits'),
    ('the first 07-08 product number drifts', A, 'product number **46**, on page two', 0,
     'product number **36**, on page two'),

    # ---- the era tabs ------------------------------------------------------
    ('a tab H1 drifts in the tab listing', S, '"h1": "2007-2013 Chevy Silverado Cold Air Intakes"', 0,
     '"h1": "2007-2013 Chevy Silverado 1500 Cold Air Intakes"'),
    ('a tab chip drifts', S, '"chip": "1999-2006 Selected"', 0,
     '"chip": "1999-2006 selected"'),
    ('a tab stops showing 516', S,
     '"showing": "Showing 1-30 of 516 Cold Air Intakes",\n    "cards": 30', 0,
     '"showing": "Showing 1-30 of 210 Cold Air Intakes",\n    "cards": 30'),
    ('a tab H1 drifts in the loading test', S,
     '"h1": "2014-2018 Chevy Silverado Cold Air Intakes"', 1,
     '"h1": "2014-2018 Chevy Silverado 1500 Cold Air Intakes"'),
    ('the same-products flag is flipped', S,
     '"intake_same_30_products_on_every_tab": true', 0,
     '"intake_same_30_products_on_every_tab": false'),
    ('the article says the tabs do filter', A,
     '**Every one returned the same 30 products, in the same order, and the\nsame total: "Showing 1-30 of 516".**', 0,
     '**Every one returned a different set of 30 products.**'),
    ('the exhaust counter drifts', S, '"Showing 1-30 of 2,262 Exhaust"', 0,
     '"Showing 1-30 of 2,262 Exhausts"'),
    ('the exhaust overlap claim drifts', S, '"30 of 30 on all three era URLs"', 0,
     '"28 of 30 on all three era URLs"'),
    ('the swapped positions drift', A, 'positions 22 and 23', 0, 'positions 12 and 13'),
    ('the intake-only caveat is deleted', A,
     '**This is not an intake quirk.**', 0, 'This may be an intake quirk.'),
    ('the exhaust H1 is misquoted', A, '`2007-2013 Chevy Silverado Exhaust`', 0,
     '`2007-2013 Silverado Exhaust`'),

    # ---- brands and reviews ------------------------------------------------
    ('the unbranded count drifts', A, '73 of the 516 products publish no brand', 0,
     '83 of the 516 products publish no brand'),
    ('the hps slug count drifts', A, '36 of the 73 have', 0, '46 of the 73 have'),
    ('the branded count drifts', A, 'the other 443 name their', 0,
     'the other 433 name their'),
    ('the unreviewed count drifts', A, '26 of the 516 publish no review count', 0,
     '36 of the 516 publish no review count'),
    ('the review total drifts', A, '334,719', 0, '344,719'),
    ('the review total drifts in the capture', S, '"reviews": 2820', 0,
     '"reviews": 2819'),

    # ---- engine tokens -----------------------------------------------------
    ('the bare V8 count drifts', A, '39 cards are like that', 0, '49 cards are like that'),
    ('the hybrid count drifts', A, 'plus 4 labelled `6.0L Hybrid`', 0,
     'plus 5 labelled `6.0L Hybrid`'),

    # ---- the correction ----------------------------------------------------
    ('the correction is hidden', A,
     'read page one and concluded there were no 2007-2008 kits at', 0,
     'read the whole category and never saw a 2007-2008 kit'),
    ('the correction note is stripped from the capture', S, '"correction":', 0,
     '"_correction":'),

    # ---- honesty and house style ------------------------------------------
    ('a test claim is added', A, '**We did not fit, drive or test any of these intakes.**', 0,
     '**We fitted and tested six of these intakes.**'),
    ('the fitment is claimed independently verified', A,
     'We did not open 516 product\npages to check it against the detailed fitment panel', 0,
     'We opened all 516 product pages and confirmed every fitment panel'),
    ('a price is quoted', A,
     '**No price is quoted here**, and none could be', 0,
     'The cheapest kit here is $109.99, and'),
    ('intent is alleged', A, 'Why they are built that way is\nnot something we can show', 0,
     'The retailer built them that way to inflate the category'),
    ('commission language is added', A,
     'No figure in this article was supplied by a retailer.', 0,
     'We may earn a commission on these links.'),
    ('affiliate language is added', A,
     'all are as displayed on the cards.', 0,
     'All prices are affiliate links.'),
    ('a data-file citation is broken', A,
     '`content/data/silverado-fitment-2026-12-06.json`', 0,
     '`content/data/fitment.json`'),
    ('the count script citation is broken', A,
     '`content/data/count-silverado-fitment-2026-12-06.py`', 0,
     '`content/data/count-fitment.py`'),
    ('the capture date drifts in the body', A, '**6 December 2026**', 0,
     '**5 December 2026**'),
]


def run():
    r = subprocess.run([sys.executable, 'verify103.py'], capture_output=True, text=True)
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
