"""Mutation tests for verify112.py.

Each mutation breaks one claim, runs the verifier, and requires it to fail. A SKIP is not
a pass: an anchor that could not be found counts as a miss, exactly like one the verifier
wrongly accepted.

Article 112 makes two claims that sound contradictory and must both survive:

  * every read is internally clean, and
  * the reads disagree with each other.

A verifier that checks only the second would accept an article built on broken pages.
So duplicates are injected into a read, links are nulled out, and card counts are shorted
- each must fail on its own.

The other blind spots this shape invites:

  * "six of twelve" is a count over a grid of twelve cells. A total of six is reachable by
    several wrong grids, so individual cells are mutated too.

  * the table bolds exactly the changed cells. A verifier that strips the bold before
    comparing cannot see a table that has gone visually wrong, so bold is mutated in both
    directions.

  * "the same products move" is a set claim naming products on both sides. Each named
    product is removed from the prose, separately.

  * the article's whole value is its honesty about scope. Every disclaimer is deleted or
    inverted, one at a time.

Run: python3 verify112_mutations.py
"""
import re
import subprocess
import sys

from mutate_helper import apply, locate

A = 'content/articles/112-same-url-different-products.md'
D = 'content/data/silverado-exhaust-listing-stability-2026-12-06.json'

FILES = {p: open(p, encoding='utf-8').read() for p in (A, D)}

MUTATIONS = [
    # ---- metadata ---------------------------------------------------------
    ('status flipped to published', A, 'status: draft', 0, 'status: published'),
    ('slug changed', A, 'slug: same-url-different-products', 0, 'slug: same-url'),
    ('vehicle moved off truck', A, 'vehicle: truck', 0, 'vehicle: sedan'),
    ('category changed', A, 'category: Exhaust', 0, 'category: Engine'),
    ('the read date drifts', A, '**6 December 2026**', 0, '**5 December 2026**'),

    # ---- every read is internally clean ----------------------------------
    ('a read gains a card', D, '"https://www.americantrucks.com/afe-silverado1500-gemini-xv',
     1, '"a-third-read-card'),
    ('a card count drops to 29', A, '| 18 | 30 of 30 |', 0, '| 18 | 29 of 30 |'),
    ('the sixteen-read total drifts', A, 'sixteen reads in total', 0,
     'fifteen reads in total'),

    # ---- the disagreement ------------------------------------------------
    ('a disagreeing cell is claimed clean', A, '**27 of 30**', 0, '27 of 30'),
    ('a clean cell is claimed changed', A, '| 18 | 30 of 30 |', 0,
     '| 18 | **30 of 30** |'),
    ('the overlap table number drifts', A, '**25 of 30**', 0, '**24 of 30**'),
    ('the lowest overlap drifts in prose', A, 'as low as 25 of 30', 0,
     'as low as 24 of 30'),
    ('six of twelve becomes seven', A, 'Six of the\ntwelve', 0, 'Seven of the\ntwelve'),

    # ---- what moves ------------------------------------------------------
    ('BRExhaust is removed from the prose', A, '**BRExhaust Direct-Fit Single**', 0,
     '**BRExhaust Direct-Fit**'),
    ('JBA is removed from the prose', A, '**JBA Single**', 0, '**JBA**'),
    ('MPI is removed from the prose', A, '**MPI Performance Series Dual**', 0,
     '**Performance Series Dual**'),
    ('HVS is removed from the prose', A, '**HVS 2.50-Inch Stainless Dual**', 0,
     '**HVS Stainless Dual**'),
    ('the Gemini XV is renamed', A, '**AFE Gemini XV**', 0, '**AFE Gemini**'),
    ('the S-Type is renamed', A, '**Borla S-Type Dual**', 0, '**Borla Dual**'),
    ('the five HVS losses become four', A, 'loses five\n**HVS', 0, 'loses four\n**HVS'),

    # ---- the earlier walk ------------------------------------------------
    ('the 825 becomes 826', A, 'only 825 distinct products', 0,
     'only 826 distinct products'),
    ('the seven double-served drifts', A, 'seven products served twice', 0,
     'six products served twice'),
    ('the 832 total drifts', A, 'stable at\n832.', 0, 'stable at\n833.'),

    # ---- attributing the 825 to the walk, not the category ---------------
    ('the 825 is attributed to the category', A,
     'That 825 is not a property of the category. It is a property of walking it.', 0,
     'That 825 is a property of the category.'),
    ('the walk-property disclaimer is softened', A,
     'It is a property of walking it.', 0,
     'It is partly a property of walking it.'),

    # ---- what is and is not invalidated ----------------------------------
    ('the single-page guarantee is deleted', A,
     '**It does not invalidate a count read from a single page.**', 0,
     '**Nothing is reliable.**'),
    ('the counter is claimed useless', A,
     'Trust the counter, not the pages.', 0,
     'Distrust the counter as well as the pages.'),
    ('the rail protection is deleted', A,
     '**It does not invalidate the filter rail.**', 0, '**The rail is also suspect.**'),
    ('the untested-rail admission is deleted', A, 'did not test it', 0, 'tested it'),

    # ---- honesty ---------------------------------------------------------
    ('a test claim is added', A, '**We did not fit, drive or listen to any product here.**',
     0, '**We fitted and listened to several of these products.**'),
    ('the page-coverage bound is deleted', A, '**We read four pages, not 28.**', 0,
     '**We read every page.**'),
    ('the sample-size bound is deleted', A,
     '**Sixteen reads is a small sample.**', 0, '**Sixteen reads settles it.**'),
    ('the listing bound is deleted', A, '**This is one listing.**', 0,
     '**This is every listing on the site.**'),
    ('the shopper clause is deleted', A, '**We did not measure what a shopper sees.**', 0,
     '**Shoppers see exactly this.**'),
    ('a cause is alleged', A, 'we do not guess at them', 0,
     'it is a deliberate cache optimisation'),
    ('commission language is added', A, '## Sources', 0,
     'We may earn a commission on these links.\n\n## Sources'),
    ('affiliate language is added', A, '## Sources', 0,
     'These are affiliate links.\n\n## Sources'),

    # ---- provenance ------------------------------------------------------
    ('the capture citation is broken', A,
     '`content/data/silverado-exhaust-listing-stability-2026-12-06.json`', 0,
     '`content/data/stability.json`'),
    ('the count script citation is broken', A,
     '`content/data/count-silverado-exhaust-listing-stability-2026-12-06.py`', 0,
     '`content/data/count.py`'),
]


def run():
    r = subprocess.run([sys.executable, 'verify112.py'], capture_output=True, text=True)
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
