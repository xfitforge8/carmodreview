"""Mutation tests for verify108.py.

Each mutation breaks one claim in the article, or one fact in the capture, runs the
verifier, and requires it to fail. A SKIP is not a pass: an anchor that could not be
found counts as a miss, exactly like one the verifier wrongly accepted.

This article's shape invites five specific kinds of blind spot, so each gets its own
mutations:

  * "six products carry no loudness" is a claim over a set of *absences*. An assertion
    that six chips are None passes trivially if the cards vanished, so the cards are
    given a chip and removed, and the verifier must catch both;

  * the union arithmetic (827 reachable, 5 not) only balances if duplicates are counted
    once. Giving two duplicated URLs a distinct spelling must move both the duplicate
    count and the union;

  * the rail's sums are compared against a listing counter that two groups legitimately
    disagree with, so a mutation that makes a group agree with 838 where it should say
    832 must be caught just as firmly as the reverse;

  * the era counts depend on fitment strings recovered from a 160-character truncation,
    so the fitment map is mutated as well as the counts, and a card whose window is
    removed must fall out of the buckets;

  * every figure the article quotes is moved in the prose as well as in the data, since
    the table a reader sees is the claim.

Run: python3 verify108_mutations.py
"""
import re
import subprocess
import sys

from mutate_helper import apply, locate

A = 'content/articles/108-loudness-filter-covers-838-six-have-none.md'
D = 'content/data/silverado-exhaust-loudness-2026-12-06.json'

FILES = {A: open(A, encoding='utf-8').read(),
         D: open(D, encoding='utf-8').read()}

MUTATIONS = [
    # ---- metadata ----------------------------------------------------------
    ('status flipped to published', A, 'status: draft', 0, 'status: published'),
    ('slug changed', A, 'slug: loudness-filter-covers-838-six-have-none', 0,
     'slug: loudness-filter'),
    ('vehicle moved off truck', A, 'vehicle: truck', 0, 'vehicle: sedan'),
    ('category changed', A, 'category: Exhaust', 0, 'category: Engine'),
    ('published date drifts', A, 'published: 2026-12-06', 0, 'published: 2026-12-05'),
    ('the capture date drifts', A, '**6 December 2026**', 0, '**5 December 2026**'),

    # ---- capture completeness ---------------------------------------------
    ('the listing total drifts', D, '"listing_total": 838', 0, '"listing_total": 837'),
    ('a capture failure is recorded', D, '"fails": []', 0, '"fails": ["moderate_p19"]'),
    ('a fitment failure is recorded', D, '"fitment_fails": []', 0,
     '"fitment_fails": ["Showing 541-553"]'),
    ('a page is left with an unresolved link', D, '"pending_links": 0', 0,
     '"pending_links": 2'),
    ('a page is left still loading', D, '"ready": "complete"', 0, '"ready": "loading"'),
    ('a Mild page is dropped', D, '"Showing 91-99 of 99 Exhaust Systems"', 0,
     '"Showing 91-99 of 98 Exhaust Systems"'),
    ('the Power Packs counter drifts', D, '"Showing 1-6 of 6 Exhaust Systems"', 0,
     '"Showing 1-6 of 7 Exhaust Systems"'),

    # ---- the rail sums -----------------------------------------------------
    ('the loudness sum loses a product', D, '"count": "553"', 0, '"count": "552"'),
    ('an exhaust facet agrees with 838', D, '"count": "806"', 0, '"count": "812"'),
    ('the price sum drifts', D, '"count": "178"', 0, '"count": "175"'),
    ('the empty price bucket gains a product', D, '"count": "0"', 0, '"count": "1"'),
    ('the rail is hidden', D, '"rail_visible": true', 0, '"rail_visible": false'),
    ('a rail group loses its options', D, '"name": "Cat-Back System"', 0,
     '"name": "Cat-Back Systemz"'),

    # ---- the six power packs ----------------------------------------------
    ('a power pack gains a loudness chip', D,
     '"url": "https://www.americantrucks.com/afe-silverado1500-power-pack-stage-3-54-74110-bp.html",\n    "chip": null',
     0,
     '"url": "https://www.americantrucks.com/afe-silverado1500-power-pack-stage-3-54-74110-bp.html",\n    "chip": "Mild"'),
    ('the full re-read gives a power pack a chip', D,
     '"url": "https://www.americantrucks.com/holley-silverado1500-off-road-performance-package-60-108.html",\n    "fit": "(22-26 5.3L Silverado 1500 w/ Factory Dual Exhaust)",\n    "chip": null',
     0,
     '"url": "https://www.americantrucks.com/holley-silverado1500-off-road-performance-package-60-108.html",\n    "fit": "(22-26 5.3L Silverado 1500 w/ Factory Dual Exhaust)",\n    "chip": "Mild"'),
    ('the article says five power packs', A,
     '**Six products, six empty slots where the loudness chip would be.**', 0,
     '**Five products, five empty slots where the loudness chip would be.**'),
    ('the article counts the power packs wrong', A,
     '**Six products, six empty slots where the loudness chip would be.**', 0,
     '**Five products, five empty slots where the loudness chip would be.**'),
    ('the article drops the six-chip disclosure', A,
     '**Six products, six empty slots where the loudness chip would be.**', 0,
     '**These are bundles and packages.**'),
    ('a power pack fitment is invented', A,
     '| AFE Power Pack Stage 3 | `20-26 3.0L Duramax Silverado 1500`', 0,
     '| AFE Power Pack Stage 3 | `19-26 3.0L Duramax Silverado 1500`'),
    ('a power pack row is blanked', A,
     '| Corsa DryTech Cold Air Intake and 3-Inch Sport Dual Exhaust Power Bundle '
     '| `19-26 5.3L Silverado 1500 w/ Factory Dual Exhaust` | **none** |', 0,
     '| Corsa DryTech Cold Air Intake and 3-Inch Sport Dual Exhaust Power Bundle '
     '| — | **none** |'),
    ('the capture loses a power pack fitment', D,
     '"fit": "(20-26 3.0L Duramax Silverado 1500)"', 0,
     '"fit": "(20-26 2.7L Silverado 1500)"'),
    ('a power pack fitment drifts in the map', D,
     '"https://www.americantrucks.com/afe-silverado1500-power-pack-stage-3-50-70121tbp.html": '
     '"(20-26 3.0L Duramax Silverado 1500)"', 0,
     '"https://www.americantrucks.com/afe-silverado1500-power-pack-stage-3-50-70121tbp.html": '
     '"(19-26 3.0L Duramax Silverado 1500)"'),

    # ---- what each filter returns -----------------------------------------
    ('a filter counter drifts', D, '"Showing 61-90 of 99 Exhaust Systems"', 0,
     '"Showing 61-90 of 98 Exhaust Systems"'),
    ('the article Mild figure drifts', A, '| Mild | 99 | 99 | 99 | 6 labelled **Aggressive** |',
     0, '| Mild | 99 | 99 | 98 | 6 labelled **Aggressive** |'),
    ('the article Moderate figure drifts', A, '| Moderate | 553 | 553 | 549 | 0 |', 0,
     '| Moderate | 553 | 553 | 553 | 0 |'),
    ('the article totals row drifts', A, '| **Total** | **838** | **838** | **827** |', 0,
     '| **Total** | **838** | **838** | **828** |'),
    ('a card count drifts', D, '"i": 30,', 0, '"i": 31,'),

    # ---- duplicates and cross-listing -------------------------------------
    ('a duplicate URL is made distinct', D,
     '"url": "https://www.americantrucks.com/ppe-silverado1500-dualexhaust-system-raw-tubes-polished-tips-rear-exit-117060030.html"',
     1,
     '"url": "https://www.americantrucks.com/ppe-silverado1500-dualexhaust-system-raw-tubes-polished-tips-rear-exit-117060030b.html"'),
    ('the five duplicates are called four', A, 'Five cards are the same product served twice.', 0,
     'Four cards are the same product served twice.'),
    ('the six cross-listed are called five', A,
     'six of them the same product under two different labels', 0,
     'five of them the same product under two different labels'),
    ('a Mild card loses its Aggressive chip', D, '"chip": "Aggressive"', 0, '"chip": "Mild"'),
    ('a Magnaflow card is renamed off the line', A,
     'Magnaflow Street Series Dual Exhaust System; Rear Exit', 0,
     'Magnaflow Street Series Cat-Back System; Rear Exit'),
    ('a cross-listed fitment drifts', A, '(07-08, 10-13 4.3L)', 0, '(07-09, 10-13 4.3L)'),

    # ---- the union --------------------------------------------------------
    ('the five unreachable become four', A,
     '**827 of 832 leaves five exhaust system products that no loudness value will '
     'return.**', 0,
     '**828 of 832 leaves four exhaust system products that no loudness value will '
     'return.**'),
    ('the union claim is dropped', A,
     '**But they describe 827 distinct exhaust products**', 0,
     '**But they describe 838 distinct exhaust products**'),
    ('the power packs are said to appear', A,
     '**None of the six appears under\nMild, Aggressive or Moderate.**', 0,
     '**Some of the six appear under\nMild, Aggressive or Moderate.**'),

    # ---- the price group --------------------------------------------------
    ('the zero bucket is given stock', A, '| $100.00 & Under | 0 |', 0,
     '| $100.00 & Under | 1 |'),
    ('the price sum is denied', A, '**841**', 0, '**838**'),
    ('the overage is called two', A, '**Price sums to 841 against a\nlisting counter of 838.**',
     0, '**Price sums to 840 against a\nlisting counter of 838.**'),
    ('a price bucket count drifts', A, '| $500.00 - $750.00 | 230 |', 0,
     '| $500.00 - $750.00 | 231 |'),

    # ---- the fitment reality ----------------------------------------------
    ('the Mild wholly-inside count drifts', A, '| Wholly inside 2007-2013 | 20 |', 0,
     '| Wholly inside 2007-2013 | 21 |'),
    ('the Mild before-2007 count drifts', A, '| Ends before 2007 | 25 |', 0,
     '| Ends before 2007 | 24 |'),
    ('the Mild after-2013 count drifts', A, '| Starts after 2013 | 45 |', 0,
     '| Starts after 2013 | 44 |'),
    ('the straddle count drifts', A, '| Straddles 2007-2013 | 9 |', 0,
     '| Straddles 2007-2013 | 10 |'),
    ('the 20-of-99 claim drifts', A,
     '99 products, and 20 of them\nname a window wholly inside their own era.**', 0,
     '99 products, and 30 of them\nname a window wholly inside their own era.**'),
    ('the Aggressive wholly-inside drifts', A,
     'The Aggressive filter is no better: 18 wholly inside', 0,
     'The Aggressive filter is no better: 28 wholly inside'),
    ('the truncation disclosure is deleted', A,
     'so a loading state could not be mistaken for a missing product', 0,
     'and the pages were read once'),
    # the same fact lives in the card text and in fitment_by_url, so both copies are
    # moved. Occurrence 0 falls inside a card's stored text; the map's copy is a
    # later occurrence. A verifier that read only one of them would miss half of this.
    ('a fitment window is moved a year in a card text', D,
     '(09-13 5.3L Silverado 1500)', 0, '(10-13 5.3L Silverado 1500)'),
    ('a fitment window is moved a year in the map', D,
     '(09-13 5.3L Silverado 1500)', 20, '(10-13 5.3L Silverado 1500)'),
    ('the fit field loses its fitment', D,
     '"fit": "(20-26 3.0L Duramax Silverado 1500)"', 0,
     '"fit": "(20-26 2.7L Duramax Silverado 1500)"'),
    ('the sliced Power Packs text contradicts the full read', D,
     'Save AFE Power Pack Stage 3 (14-18 V8 Silverado 1500)', 0,
     'Save AFE Power Pack Stage 3 (19-18 V8 Silverado 1500)'),
    ('a power pack card text loses its fitment', D,
     'Save AFE Power Pack Stage 3 (20-26 3.0L Duramax Silverado 1500)',
     0, 'Save AFE Power Pack Stage 3'),

    # ---- honesty and provenance -------------------------------------------
    ('a test claim is added', A, '**We did not fit, drive or listen to any product here.**',
     0, '**We fitted and listened to several of these products.**'),
    ('the category bound is deleted', A, '**This is one category, not the site.**', 0,
     'This is every category on the site.'),
    ('the loudness-is-a-label bound is deleted', A,
     '**Loudness is the listing\'s own label, not a measurement.**', 0,
     'Loudness is a measured decibel figure.'),
    ('the unnamed-five disclosure is deleted', A,
     '**The five unreachable products are counted, not named.**', 0,
     'Every product is named in this article.'),
    ('intent is alleged', A, 'we make no claim about it', 0,
     'the retailer built it this way deliberately'),
    ('commission language is added', A, '## Sources', 0,
     'We may earn a commission on these links.\n\n## Sources'),
    ('affiliate language is added', A, '## Sources', 0,
     'These are affiliate links.\n\n## Sources'),
    ('the capture citation is broken', A,
     '`content/data/silverado-exhaust-loudness-2026-12-06.json`', 0,
     '`content/data/exhaust-loudness.json`'),
    ('the count script citation is broken', A,
     '`content/data/count-silverado-exhaust-loudness-2026-12-06.py`', 0,
     '`content/data/count-exhaust.py`'),
    ('the truncation disclosure is deleted', A,
     'so a loading state could not be mistaken for a missing product', 0,
     'which was not necessary'),
]


def run():
    r = subprocess.run([sys.executable, 'verify108.py'], capture_output=True, text=True)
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
