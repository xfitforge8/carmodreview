"""Mutation tests for verify101.py.

Each mutation breaks one claim in the article, or one fact in the capture, runs the
verifier, and requires it to fail. A SKIP is not a pass: an assertion that could not be
evaluated counts as a miss, exactly like one that wrongly accepted the mutation.

Mutations name a short anchor plus a 0-based occurrence, so a repeated string can be
mutated deliberately rather than implicitly. Anchors are checked for existence before
they run, and a wrong occurrence raises rather than silently changing another record.

Run: python3 verify101_mutations.py
"""
import re
import subprocess
import sys

from mutate_helper import apply, locate

A = 'content/articles/101-charger-intake-reviews-pooled.md'
CAT = 'content/data/charger-intakes-2026-12-02.json'
REV = 'content/data/charger-intakes-reviews-2026-12-02.json'

FILES = {A: open(A, encoding='utf-8').read(),
         CAT: open(CAT, encoding='utf-8').read(),
         REV: open(REV, encoding='utf-8').read()}

# (name, path, anchor, occurrence, replacement)
MUTATIONS = [
    # ---- frontmatter and metadata ------------------------------------------
    ('status flipped to published',
     A, 'status: draft', 0, 'status: published'),
    ('slug changed',
     A, 'slug: charger-intake-reviews-pooled', 0, 'slug: charger-intake-reviews'),
    ('vehicle moved off sedan',
     A, 'vehicle: sedan', 0, 'vehicle: sports-car'),
    ('category changed',
     A, 'category: Engine', 0, 'category: Tuning'),

    # ---- claim 1: thirty products, twelve combinations ---------------------
    ('twelve combinations becomes ten',
     A, 'only twelve distinct rating-and-count', 0, 'only ten distinct rating-and-count'),
    ('the sample is described as the whole category',
     A, 'We read the first page of the', 0, 'We read all of the'),
    ('the 688 total is deleted',
     A, '"Showing 1-30 of 688 Cold', 0, '"Showing 1-30 of 700 Cold'),
    ('the pagination note is removed',
     A, 'the first page of 688, not the whole category', 0,
     'the entire category'),
    ('the capture total drifts',
     CAT, '"listing_total": 688', 0, '"listing_total": 30'),
    ('the one-to-one sentence is broken',
     A, 'None of the 30 products shares a review count with a different rating', 0,
     'Some products may share a count with a different rating'),

    # ---- claim 2: six shared pools covering 24 -----------------------------
    ('24 products becomes 20 (key_fact)',
     A, 'those six cover 24 of the 30', 0, 'those six cover 20 of the 30'),
    ('the key_fact 24 drifts',
     A, 'those six cover 24 of the 30 products.**', 0,
     'those six cover 20 of the 30 products.**'),
    ('six shared pools becomes five',
     A, 'Six of those twelve are each shared', 0, 'Five of those twelve are each shared'),
    ('the closing "and those six" drifts',
     A, 'and those six cover', 0, 'and those five cover'),
    ('a pool row part-count drifts',
     A, '| **227 / 4.8** | **9** |', 0, '| **227 / 4.8** | **7** |'),
    ('a pool row engine split drifts',
     A, '3.6L ×3, 5.7L ×3, 6.4L ×3', 0, '3.6L ×3, 5.7L ×4, 6.4L ×2'),

    # ---- claim 3: the nine-part pool ---------------------------------------
    ('nine-part pool becomes eight',
     A, 'nine separate AFE part numbers', 0, 'eight separate AFE part numbers'),
    ('the displacement split changes',
     A, 'three for the 3.6L, three for the 5.7L, three for the 6.4L', 0,
     'three for the 3.6L, four for the 5.7L, two for the 6.4L'),
    ('a nine-part pool price drifts',
     A, 'price points ($405.90, $415.80', 0, 'price points ($406.90, $415.80'),
    ('the last pool price drifts',
     A, '$415.80 and $469.80', 0, '$415.80 and $496.80'),

    # ---- claim 4: the 500+ ceiling -----------------------------------------
    ('eight over 500 becomes seven',
     A, 'Eight products clear 500 true reviews', 0, 'Seven products clear 500 true reviews'),
    ('a true review value drifts',
     A, '5,755, 970, 845 and 776', 0, '5,755, 970, 845 and 771'),
    ('a ceiling-table count drifts',
     A, '| 845 | **500+** |', 0, '| 845 | **100+** |'),
    ('a ceiling-table value drifts',
     A, '| 970 | **500+** |', 0, '| 970 | **970** |'),

    # ---- claim 5: identical widget text ------------------------------------
    ('the identical-widget claim is weakened',
     A, 'character-for-character identical', 0, 'broadly similar'),
    ('the 227 histogram drifts',
     A, '82% / 14% / 2% / 0% / 1%', 0, '82% / 14% / 2% / 1% / 1%'),
    ('the 5755 histogram drifts',
     A, '63% / 26% / 6% / 2% / 3%', 0, '63% / 26% / 6% / 3% / 2%'),
    ('the 198 histogram drifts',
     A, '83% / 13% / 2% / 3% / 0%', 0, '83% / 13% / 3% / 2% / 0%'),
    ('the histogram claim count drifts',
     A, 'Six independent histograms do not line up', 0,
     'Five independent histograms do not line up'),

    # ---- claim 6: percentages that do not sum to 100 -----------------------
    ('the 99% arithmetic drifts',
     A, '82 + 14 + 2 + 0 + 1 = 99', 0, '82 + 14 + 2 + 0 + 1 = 100'),
    ('the 101% arithmetic drifts',
     A, '83 + 13 + 2 + 3 + 0 = 101', 0, '83 + 13 + 2 + 3 + 0 = 100'),

    # ---- claim 7: the 182 / 183 mismatch -----------------------------------
    ('the 182 heading drifts',
     A, 'Customer Reviews (182)', 0, 'Customer Reviews (183)'),
    ('the 183 count drifts',
     A, '4.7 out of 5 / 183 customer ratings', 0, '4.7 out of 5 / 182 customer ratings'),
    ('the 183 is blamed on a carousel',
     A, 'inside a 184-character widget, so it', 0, 'elsewhere on the page, so it'),

    # ---- claim 8: the vacuous type field -----------------------------------
    ('the type-field claim is weakened',
     A, 'reads "Cold Air Intake" on all 30 products', 0,
     'reads "Cold Air Intake" on most products'),
    ('the spec-space count drifts',
     A, 'the real specification space is four', 0, 'the real specification space is five'),

    # ---- claim 9: spec row counts ------------------------------------------
    ('29 rows becomes 28',
     A, 'Twenty-nine products publish all five rows', 0,
     'Twenty-eight products publish all five rows'),
    ('the store brand is misidentified',
     A, 'it is the store-brand', 0, 'it is the Corsa'),

    # ---- claim 10: filter, tube, tuning, price -----------------------------
    ('the oiled count drifts',
     A, 'Filter type: 17 oiled, 13 dry', 0, 'Filter type: 16 oiled, 14 dry'),
    ('the oiled median drifts',
     A, '**$391.50**', 0, '**$395.10**'),
    ('the dry median drifts',
     A, '**$419.52**', 0, '**$419.25**'),
    ('the ex-SR oiled median drifts',
     A, '**$402.45**', 0, '**$420.45**'),
    ('the $17 gap drifts',
     A, 'roughly **$17**', 0, 'roughly **$27**'),
    ('an SR price drifts',
     A, '$129.99', 0, '$139.99'),
    ('the tube breakdown drifts',
     A, 'Tube material: 22 plastic, 6 aluminum, 2 carbon fibre', 0,
     'Tube material: 21 plastic, 7 aluminum, 2 carbon fibre'),
    ('the tuning counts swap',
     A, '**Tuning: 26 say', 0, '**Tuning: 25 say'),
    ('the cheapest-part claim is inverted',
     A, 'is not\none of them', 0, 'is\none of them'),
    ('the spread drifts',
     A, '**6.3× spread**', 0, '**6.4× spread**'),
    ('the median price drifts',
     A, 'with a median\nof **$405.90**', 0, 'with a median\nof **$450.90**'),
    ('a brand count drifts',
     A, 'Injen 3, JLT 2', 0, 'Injen 2, JLT 2'),
    ('the reach-back fitment drifts',
     A, '2006–2010 3.5L', 0, '2005–2010 3.5L'),

    # ---- honesty and house style -------------------------------------------
    ('the page sample is inflated',
     A, 'We opened 14 of the 30 pages, not all 30', 0, 'We opened all 30 pages'),
    ('intent is alleged',
     A, 'is a normal retail pattern', 0, 'is a deceptive practice'),
    ('the reviews are called fake',
     A, 'a shared score is not evidence that any individual review is inauthentic', 0,
     'these reviews are inauthentic'),
    ('price is read as performance',
     A, '6.3× price spread is not a performance comparison', 0,
     '6.3× price spread buys real performance'),
    ('the ampersand artifact is reported as a site defect',
     A, "It is an artifact of the\npage's HTML entities and not a finding", 0,
     "It is a defect in the\npage's brand metadata"),
    ('a data-file citation is broken',
     A, '`content/data/charger-intakes-reviews-2026-12-02.json`', 0,
     '`content/data/reviews.json`'),
    ('the capture date drifts in the body',
     A, 'category on **2 December 2026**', 0, 'category on **1 December 2026**'),
    ('commission language is added',
     A, 'No figure in this article was supplied by a retailer.', 0,
     'We may earn a commission on these links.'),
    ('a first-person test claim is added',
     A, '**We did not fit, drive or test any of these intakes.**', 0,
     '**We tested two of these intakes.**'),

    # ---- capture mutations: the verifier must catch bad data too -----------
    ('a product is deleted from the category',
     CAT, '"sr-performance-charger-cold-air-intake-cr3313.html": {', 0,
     '"_removed_": {'),
    ('a review count changes in the category capture',
     CAT, '"rating": "4.4",\n   "reviews": "5755"', 0,
     '"rating": "4.4",\n   "reviews": "5754"'),
    ('a rating changes in the category capture',
     CAT, '"rating": "4.8",\n   "reviews": "227"', 0,
     '"rating": "4.7",\n   "reviews": "227"'),
    ('a price changes in the category capture',
     CAT, '"price": "405.90"', 0, '"price": "495.90"'),
    ('a spec row is added to the capture',
     CAT, '"Cold Air Intake Type = Cold Air Intake",', 0,
     '"Cold Air Intake Type = Cold Air Intake",\n   "Extra = one",'),
    ('the widget capture loses a pool page',
     REV, '"CR1589": {', 0, '"_gone_CR1589": {'),
    ('a widget heading changes',
     REV, '"heading": "500+"', 0, '"heading": "999"'),
    ('the 183 widget count is corrected',
     REV, '"widget_count": "183"', 0, '"widget_count": "182"'),
    ('a dist_sum changes',
     REV, '"dist_sum": 99', 0, '"dist_sum": 100'),
    ('a raw widget loses its histogram',
     REV, 'Write a Review5 Stars63%4 Stars26%3 Stars6%2 Stars2%1 Stars3%', 0,
     'Write a Review'),
]


def run():
    r = subprocess.run([sys.executable, 'verify101.py'], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def restore():
    for path, text in FILES.items():
        open(path, 'w', encoding='utf-8').write(text)


def main():
    base_rc, base_out = run()
    if base_rc != 0:
        print('BASELINE FAILS — fix the verifier before mutating:')
        print(base_out[-2000:])
        return 2
    m = re.search(r'assertions checked: (\d+)', base_out)
    print(f'baseline: clean ({m.group(1) if m else "?"} assertions)')

    misses, caught, skipped = [], 0, 0
    try:
        for name, path, anchor, occ, repl in MUTATIONS:
            original = FILES[path]
            if locate(original, anchor) == 0:
                misses.append((name, f'ANCHOR ABSENT — {anchor[:50]!r}'))
                skipped += 1
                continue
            try:
                mutated = apply(original, anchor, occ, repl)
            except ValueError as e:
                misses.append((name, f'ANCHOR OUT OF RANGE — {e}'))
                skipped += 1
                continue
            if mutated == original:
                misses.append((name, 'MUTATION WAS A NO-OP'))
                skipped += 1
                continue
            open(path, 'w', encoding='utf-8').write(mutated)
            try:
                rc, out = run()
            finally:
                open(path, 'w', encoding='utf-8').write(original)
            if rc == 0:
                misses.append((name, 'NOT CAUGHT — verifier still passed'))
            elif 'assertions checked' not in out:
                misses.append((name, 'SKIP — verifier crashed instead of asserting'))
                skipped += 1
            else:
                caught += 1
    finally:
        restore()

    print(f'mutations: {len(MUTATIONS)}   caught: {caught}   '
          f'missed/skipped: {len(misses)}')
    for name, why in misses:
        print(f'  MISS  {name}: {why}')
    rc, _ = run()
    print(f'restored baseline: {"clean" if rc == 0 else "BROKEN"}')
    return 0 if (not misses and rc == 0) else 1


if __name__ == '__main__':
    raise SystemExit(main())
