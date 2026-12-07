"""Mutation tests for verify_cold_air_intake_guide.py.

Each mutation breaks exactly one thing the guide asserts, and the verifier must
fail. SKIP is not a pass: an anchor that cannot be found counts as a miss.

The failure this suite exists to prevent is the one it just had. Before the
capture was written, the verifier's checks were presence tests -- "does 451
appear near aFe" -- and re-reading the live page changed the number to 456
while every one of those checks still passed. A value that moves is invisible
to a presence test, so every mutation below moves a value rather than deleting
a token.

The pairs worth watching:

  * **The list/sale confusion.** AIRAID is $368.00 list and $318.00 sale, and a
    careless refresh collapses them to one number. Both must survive, and the
    mutation that deletes the sale price must fail.
  * **An ended sale still claimed.** aFe's $391.50 discount is gone. A guide
    that still says "on sale at" is quoting a price that no longer exists, which
    is the aFe mutation.
  * **A distribution asserted but unreadable.** The 86% and 89% shares cannot be
    re-checked any more, so the guide must label them as earlier readings. The
    mutation strips that label and the verifier has to notice.

Run: python3 verify_09_mutations.py
"""
import json
import subprocess
import sys

from mutate_helper import apply, locate

ART = 'content/articles/09-cold-air-intake-guide.md'
ART_LEV = 'content/articles/01-leveling-kit-guide.md'
DATA = 'content/data/flagship-prices-2026-12-07.json'

ART_SRC = open(ART, encoding='utf-8').read()
DATA_SRC = open(DATA, encoding='utf-8').read()
ART_LEV_SRC = open(ART_LEV, encoding='utf-8').read()

MUTATIONS = [
    # ---- the counts that actually drifted ---------------------------------
    ('aFe review count reverts to the stale 451',
     ART, '456 reviews', 0, '451 reviews'),
    ('aFe spec row reverts to the stale 451',
     ART, '<dt>Owner reviews</dt><dd>456</dd>', 0,
     '<dt>Owner reviews</dt><dd>451</dd>'),
    ('S&B review count reverts to the stale 2,814',
     ART, '2,817 reviews', 0, '2,814 reviews'),
    ('S&B spec row reverts to the stale 2,814',
     ART, '<dt>Owner reviews</dt><dd>2,817</dd>', 0,
     '<dt>Owner reviews</dt><dd>2,814</dd>'),
    ('S&B prose figure reverts to the stale 2,814',
     ART, 'Those 2,817 ratings are pooled', 0,
     'Those 2,814 ratings are pooled'),
    ('AIRAID count drifts off its captured 36',
     ART, '<dt>Owner reviews</dt><dd>36</dd>', 0,
     '<dt>Owner reviews</dt><dd>34</dd>'),

    # ---- prices ------------------------------------------------------------
    ('aFe price drifts by five dollars',
     ART, '$435.00 &middot; 456 reviews', 0, '$430.00 &middot; 456 reviews'),
    ('the ended aFe sale is claimed again',
     ART, 'checked 7 Dec 2026</span></p>\n  <p class="buy-note"><strong>Not CARB',
     0,
     'on sale at $391.50, checked 7 Dec 2026</span></p>\n  <p class="buy-note"><strong>Not CARB'),
    ('the AIRAID sale price is deleted',
     ART, 'list $368.00, on sale at $318.00', 0, 'list $368.00'),
    ('the AIRAID list price is deleted',
     ART, 'list $368.00, on sale at $318.00', 0, 'on sale at $318.00'),
    ('the S&B price drifts',
     ART, '$399.00 &middot; 2,817 reviews', 0, '$395.00 &middot; 2,817 reviews'),
    ('the S&B spec row price drifts',
     ART, '<dt>Price</dt><dd>$399.00</dd>', 0,
     '<dt>Price</dt><dd>$395.00</dd>'),

    # ---- availability ------------------------------------------------------
    ('S&B is described as in stock when the capture says otherwise',
     ART, 'Out of stock at AmericanTrucks, checked 7 Dec 2026', 0,
     'In stock at AmericanTrucks, checked 7 Dec 2026'),
    ('aFe is described as out of stock when the capture says in stock',
     ART, 'is in stock (checked 7 Dec 2026)', 0,
     'is out of stock (checked 7 Dec 2026)'),

    # ---- unreadable distributions must stay labelled ----------------------
    ('the 86% share loses its earlier-reading label',
     ART, 'when we last\n  read the distribution; it now reports only the average',
     0, 'and the listing reports'),
    ('the 89% share loses its past-tense label',
     ART, 'when we last read the\n  distribution, 89% of the ratings were four or five stars.',
     0, '89% of the ratings are four or five stars.'),

    # ---- provenance --------------------------------------------------------
    ('a stale 27 November date survives',
     ART, '7 December 2026', 0, '27 November 2026'),
    ('the frontmatter date is not updated',
     ART, 'last_updated: 2026-12-07', 0, 'last_updated: 2026-11-05'),
    ('the S&B product URL is removed entirely',
     ART, 'https://www.americantrucks.com/sb-silverado1500-cold-air-intake-dry-extendable-filter-75-5138d.html',
     0, 'https://www.americantrucks.com/removed'),
    ('a CARB ban is softened',
     ART, 'Not CARB legal in California.</strong> The listing states plainly', 0,
     'CARB status unclear.</strong> The listing states plainly'),
    ('the absence-is-not-clearance caveat is deleted',
     ART, 'Absence\n  of an EO number is not proof of illegality on its own',
     0, ''),
    ('the S&B CARB silence is turned into a clearance',
     ART, 'listing says nothing about CARB at all', 0,
     'listing confirms CARB compliance'),

    # ---- site rules --------------------------------------------------------
    ('commission language is added',
     ART, '## Sources', 0, 'We may earn a commission.\n\n## Sources'),
    ('a /posts/ URL is added',
     ART, '## Sources', 0, 'See /posts/air-intakes.\n\n## Sources'),

    # ---- the leveling kit guide, same capture, same day -------------------
    ('leveling: the Supreme spacer price drifts',
     ART_LEV, '<dt>Price</dt><dd>$49.95</dd>', 0,
     '<dt>Price</dt><dd>$45.95</dd>'),
    ('leveling: the ReadyLIFT 1.50 price drifts',
     ART_LEV, '<dt>Price</dt><dd>$149.95</dd>', 0,
     '<dt>Price</dt><dd>$145.95</dd>'),
    ('leveling: the ReadyLIFT 1.75 price drifts',
     ART_LEV, '<dt>Price</dt><dd>$529.95</dd>', 0,
     '<dt>Price</dt><dd>$525.95</dd>'),
    ('leveling: a review count drifts',
     ART_LEV, '<dt>Owner reviews</dt><dd>17</dd>', 0,
     '<dt>Owner reviews</dt><dd>16</dd>'),
    ('leveling: unsupported two-decimal precision returns',
     ART_LEV, '17 reviews at 4.9,', 0, '17 reviews at 4.94,'),
    ('leveling: the 88% share loses its earlier-reading label',
     ART_LEV, 'When we last read the distribution, 88% were five stars',
     0, '88% are five stars'),
    ('leveling: a stale November date survives',
     ART_LEV, '7 December 2026', 0, '27 November 2026'),
    ('leveling: the open-box figure is dropped',
     ART_LEV, 'open box from $317.97', 0, 'open box available'),

    # ---- the capture is the thing being trusted ---------------------------
    # Anchored to the aFe record, not the first gate_ok in the file -- that one
    # belongs to a leveling-kit product this verifier does not read, so flipping
    # it was a mutation to a value nothing here checks.
    ('a capture this verifier reads is marked as having failed its gate',
     DATA, '"reviews": "456",\n  "attempt": 2,\n  "gate_ok": true', 0,
     '"reviews": "456",\n  "attempt": 2,\n  "gate_ok": false'),
    ('the captured aFe count is wrong',
     DATA, '"rev": "456"', 0, '"rev": "451"'),
    ('the captured aFe price is wrong',
     DATA, '"price": "435.00"', 0, '"price": "430.00"'),
    ('the captured S&B availability is wrong',
     DATA, '"avail": "http://schema.org/OutOfStock"', 0,
     '"avail": "http://schema.org/InStock"'),
]


def run():
    r = subprocess.run([sys.executable, 'verify_cold_air_intake_guide.py'],
                       capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def restore():
    open(ART, 'w', encoding='utf-8').write(ART_SRC)
    open(DATA, 'w', encoding='utf-8').write(DATA_SRC)
    open(ART_LEV, 'w', encoding='utf-8').write(ART_LEV_SRC)


def main():
    rc, out = run()
    if rc != 0:
        print('BASELINE FAILS - fix the verifier first:')
        print(out[-2000:])
        return 2
    print('baseline: clean')

    caught = missed = skipped = 0
    misses = []
    for label, path, anchor, occ, repl in MUTATIONS:
        src = {ART: ART_SRC, DATA: DATA_SRC, ART_LEV: ART_LEV_SRC}[path]
        if locate(src, anchor) <= occ:
            skipped += 1
            misses.append((label, 'ANCHOR ABSENT'))
            print(f'  SKIP    {label}')
            continue
        mutated = apply(src, anchor, occ, repl)
        open(path, 'w', encoding='utf-8').write(mutated)
        try:
            rc, _ = run()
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
