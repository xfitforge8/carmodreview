"""Mutation tests for verify111.py.

Each mutation breaks one claim in the article, or one fact in the capture, runs the
verifier, and requires it to fail. A SKIP is not a pass: an anchor that could not be
found counts as a miss, exactly like one the verifier wrongly accepted.

This article's shape invites five kinds of blind spot, and each gets its own mutations:

  * "five of ten groups sum to 832" is a set claim, so a group is moved into the quiet
    set and one is moved out, in separate mutations - a verifier that checks the five
    by name but never checks that no sixth joins them passes the first and misses the
    second;

  * the Price reconciliation is 3 + 2 = 5 surplus slots over an 836 union. Each term is
    mutated alone, because four terms that are each checked against a constant would
    still pass if one constant were derived from another;

  * "Loudness adds to 838" and "the listing is 838" are the same string and different
    facts. The Power Packs are added to the loudness walk, and the loudness identity is
    broken, in separate mutations;

  * the zero band is a claim about an absence (no counter) and a coincidence (the same
    eight cards). The counter is restored and the card set is changed, separately;

  * the same figures are printed in prose, in three tables and in the data, so each is
    mutated where a reader would see it, not only in the JSON.

Run: python3 verify111_mutations.py
"""
import re
import subprocess
import sys

from mutate_helper import apply, locate

A = 'content/articles/111-five-facets-sum-to-832.md'
D = 'content/data/silverado-exhaust-rail-2026-12-06.json'
L = 'content/data/silverado-exhaust-loudness-2026-12-06.json'
A109 = 'content/articles/109-material-filter-sums-to-836.md'

FILES = {p: open(p, encoding='utf-8').read() for p in (A, D, L, A109)}


def T(*a):
    return a


MUTATIONS = [
    # ---- metadata ---------------------------------------------------------
    ('status flipped to published', A, 'status: draft', 0, 'status: published'),
    ('slug changed', A, 'slug: five-facets-sum-to-832', 0, 'slug: five-facets'),
    ('vehicle moved off truck', A, 'vehicle: truck', 0, 'vehicle: sedan'),
    ('category changed', A, 'category: Exhaust', 0, 'category: Engine'),
    ('published date drifts', A, 'published: 2026-12-06', 0, 'published: 2026-12-05'),
    ('a read date drifts', A, '**6 December 2026**', 0, '**5 December 2026**'),

    # ---- capture completeness ---------------------------------------------
    ('the listing counter drifts', D, '"listing_showing": "Showing 1-30 of 838 Exhaust Systems"',
     0, '"listing_showing": "Showing 1-30 of 837 Exhaust Systems"'),
    ('the capture date drifts', D, '"captured": "2026-12-06"', 0,
     '"captured": "2026-12-05"'),
    ('the facet node total drifts', D, '"facet_nodes": 101', 0, '"facet_nodes": 100'),
    ('the expander is dropped', D, '"Show 22 More"', 0, '"Show 32 More"'),

    # ---- the ten groups and the five that reconcile -----------------------
    ('a quiet group drifts off 832 in the data', D, '"name": "No Tips",\n      "count": "101"',
     0, '"name": "No Tips",\n      "count": "102"'),
    ('a quiet group is moved into the deviant set', D, '"name": "Raw",\n      "count": "1"', 0,
     '"name": "Raw",\n      "count": "2"'),
    ('a group count in the table drifts', A,
     '| Exhaust Tip Finish | 6 | 832 | 0 |', 0, '| Exhaust Tip Finish | 6 | 833 | 0 |'),
    ('a group delta in the table drifts', A,
     '| Exhaust Material | 3 | 836 | +4 |', 0, '| Exhaust Material | 3 | 836 | +5 |'),
    ('a group option count drifts', A,
     '| Price | 8 | 841 | +9 |', 0, '| Price | 7 | 841 | +9 |'),
    ('a group is dropped from the table', A, '| Exhaust Tip Outlet Style | 4 | 832 | 0 |\n',
     0, ''),
    ('the group table total drifts', A,
     '| Brand | 60 | 1462 | +630 |', 0, '| Brand | 60 | 1462 | +631 |'),
    ('the article says nine groups again', A, 'has ten facet groups with counts.', 0,
     'has nine facet groups with counts.'),
    ('the heading count drifts', A, 'across ten headings', 0, 'across eleven headings'),

    # ---- Category ---------------------------------------------------------
    ('the Power Packs count drifts', D, '"name": "Power Packs",\n      "count": "6"', 0,
     '"name": "Power Packs",\n      "count": "7"'),
    ('the Power Packs filter announces five', L,
     '"showing": "Showing 1-6 of 6 Exhaust Systems",\n  "n": 6', 0,
     '"showing": "Showing 1-5 of 5 Exhaust Systems",\n  "n": 6'),
    ('the Power Packs lose a card', L,
     '"showing": "Showing 1-6 of 6 Exhaust Systems",\n  "n": 6', 0,
     '"showing": "Showing 1-6 of 6 Exhaust Systems",\n  "n": 5'),

    # ---- Loudness ---------------------------------------------------------
    ('the loudness rail count drifts', D, '"name": "Moderate",\n      "count": "553"', 0,
     '"name": "Moderate",\n      "count": "552"'),
    ('a loudness page loses a card', L, '"n": 30,', 0, '"n": 29,'),
    ('a loudness page is left loading', L, '"ready": "complete"', 0,
     '"ready": "loading"'),
    ('a loudness page keeps a pending link', L, '"pending_links": 0', 0,
     '"pending_links": 1'),
    ('a loudness page counter drifts', L,
     '"showing": "Showing 1-30 of 99 Exhaust Systems"', 0,
     '"showing": "Showing 1-30 of 98 Exhaust Systems"'),
    ('the loudness distinct count drifts in the table', A,
     '| **Sum** | **838** | **838** | **827** |', 0,
     '| **Sum** | **838** | **838** | **828** |'),
    ('the loudness cards served drift in the table', A,
     '| **Sum** | **838** | **838** | **827** |', 0,
     '| **Sum** | **838** | **837** | **827** |'),
    ('a loudness option card count drifts', A, '| Mild | 99 | 99 | 99 |', 0,
     '| Mild | 99 | 98 | 99 |'),
    ('a loudness option distinct count drifts', A, '| Aggressive | 186 | 186 | 185 |', 0,
     '| Aggressive | 186 | 186 | 184 |'),
    ('the eleven duplicates become ten', A,
     'eleven cards are the same product', 0,
     'ten cards are the same product'),
    ('the five missing exhaust products drift', A,
     'five exhaust products are simply not\nin it', 0,
     'four exhaust products are simply not\nin it'),

    # ---- Price ------------------------------------------------------------
    ('the zero band gains a count', D, '"name": "$100.00 & Under",\n      "count": "0"', 0,
     '"name": "$100.00 & Under",\n      "count": "1"'),
    ('a price band count drifts', D, '"name": "$1,500.00 & Up",\n      "count": "178"', 0,
     '"name": "$1,500.00 & Up",\n      "count": "179"'),
    ('a price table row drifts', A, '| $1,500.00 & Up | 178 | 178 |', 0,
     '| $1,500.00 & Up | 178 | 179 |'),
    ('the price table Sum drifts', A, '| **Sum** | **841** | **841** |', 0,
     '| **Sum** | **841** | **840** |'),
    ('the price union drifts', D, '"union": 836', 0, '"union": 837'),
    ('the price card total drifts', D, '"total_cards": 841', 0, '"total_cards": 840'),
    ('the shared pair drifts to two', D, '"n": 3,', 0, '"n": 2,'),
    ('the shared boundary moves', D, '"a": "$750.00 - $1,000.00"', 0,
     '"a": "$500.00 - $750.00"'),
    ('a within-band duplicate is dropped', D,
     '"$1,500.00 & Up": [\n    "https://www.americantrucks.com/afe-43silverado1500-gemini-xv',
     0, '"$1,500.00 & Up": [\n    "https://www.americantrucks.com/REMOVED-gemini-xv'),
    ('the three shared become four in the prose', A,
     '**Three products are in two bands at once.**', 0,
     '**Four products are in two bands at once.**'),
    ('the two duplicates become three in the prose', A,
     '**Two products are served twice inside a single band**', 0,
     '**Three products are served twice inside a single band**'),
    ('the two unpriced products drift', A,
     'Two products in the category land in no', 0,
     'Three products in the category land in no'),
    ('the article claims the bands do not overlap', A,
     'The bands overlap at their\nboundaries exactly where the notation says they do.', 0,
     'The bands do not\noverlap anywhere.'),

    # ---- the zero band ----------------------------------------------------
    ('the zero band gains a counter', D, '"showing": "",\n  "cards": 8', 0,
     '"showing": "Showing 1-8 of 8 Exhaust Systems",\n  "cards": 8'),
    ('the zero band serves seven cards', D, '"cards": 8,\n  "grids": 1', 0,
     '"cards": 7,\n  "grids": 1'),
    ('the zero band grid class changes', D,
     '"grid_cls": "col_9 image_grid results"', 0, '"grid_cls": "col_9 image_grid"'),
    ('the zero band card set changes', D,
     'rough-country-53silverado1500-cold-air-intake-10543.html', 0,
     'rough-country-53silverado1500-cold-air-intake-99999.html'),
    ('the article says the fallback differs', A,
     'identical, card for card', 0, 'similar but not identical'),

    # ---- the correction to 109 -------------------------------------------
    ('the correction drops the finding', A,
     'five exhaust facet groups sum to 832', 0,
     'several exhaust facet groups sum to 832'),
    ('the correction heading is removed', A, '## Correction to article 109', 0,
     '## A note'),
    ('the article stops citing the rail capture', A,
     '`content/data/silverado-exhaust-rail-2026-12-06.json`', 0,
     '`content/data/rail.json`'),
    ('the article stops citing the count script', A,
     '`content/data/count-silverado-exhaust-rail-2026-12-06.py`', 0,
     '`content/data/count-rail.py`'),

    # ---- honesty and provenance -------------------------------------------
    ('a test claim is added', A, '**We did not fit, drive or listen to any product here.**',
     0, '**We fitted and listened to several of these products.**'),
    ('the category bound is deleted', A, '**This is one category, not the site.**', 0,
     'This is every category on the site.'),
    ('intent is alleged', A, 'we make no claim\nabout it', 0,
     'the retailer built it this way\ndeliberately'),
    ('the reconciliation bound is deleted', A, 'reconciled, not audited', 0,
     'reconciled and audited'),
    ('commission language is added', A, '## Sources', 0,
     'We may earn a commission on these links.\n\n## Sources'),
    ('affiliate language is added', A, '## Sources', 0,
     'These are affiliate links.\n\n## Sources'),

    # ---- 109 was corrected, so a regression there must fail this verifier too --
    ('109 reverts to a seven-facet claim', A109,
     'listing, five exhaust facet groups each add', 0,
     'listing, seven exhaust facet groups each add'),
    ('109 keeps seven facets in its verdict', A109,
     'the other five exhaust facet groups report', 0,
     'the other seven exhaust facet groups report'),
    ('109 loses its correction note', A109,
     '**Correction, 6 December 2026.**', 0, '**A note.**'),
    ('109 stops citing the rail read', A109,
     '`content/data/silverado-exhaust-rail-2026-12-06.json`', 0,
     '`content/data/rail.json`'),
    ('109 restores the seven-facet phrase outside the correction', A109,
     '## Sources', 0,
     'seven exhaust facets each add up to 832 in the rail.\n\n## Sources'),
]

# The "survives only once" assertion in verify111.py is meaningless against a file that
# never carried the phrase, so the count is proven here rather than assumed.
assert FILES[A109].count('seven exhaust facets each add up to 832') == 1, \
    'the seven-facet phrase must appear exactly once in 109, inside the correction note'


def run():
    r = subprocess.run([sys.executable, 'verify111.py'], capture_output=True, text=True)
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
