"""Mutation tests for the article-116 verifier.

Each mutation breaks one claim and requires the verifier to reject it. A SKIP is
not a pass: an anchor that could not be found counts as a miss, exactly like one
the verifier wrongly accepted.

Article 116's failure modes are its own, because it is the first guide on this
site built from a single retailer's product-variant data rather than from a
listing page:

  * **The price floor is the whole finding.** If a conversion kit counts as an
    exhaust, every "from" price in the article silently becomes $225 and the
    ranking collapses while still reading perfectly. So the kit/cat-back split is
    mutated directly, in both directions.

  * **The gains are a transcription, and transcription drifts.** Swapping the
    FK8's 5 hp for the FL5's 14 hp would reverse the article's spine -- that the
    older Type R gains least -- without changing a single word of prose. Every
    gain digit is mutated.

  * **The "dyno-proven" split is a claim about the pages, not about the parts.**
    An earlier draft of the article said "all four pages say max gains or
    dyno-proven max gains", which was false for two of them. The verifier now
    pins which two carry the word, so that sentence cannot come back.

  * **The FL5's "(stock downpipe)" qualifier is the only stated test condition.**
    Dropping it would present an unqualified 14 hp. It is mutated in place.

Run: python3 verify116_mutations.py
"""
import re
import subprocess
import sys

from mutate_helper import apply, locate

A = 'content/articles/116-civic-exhaust-dyno-comparison.md'
V = 'content/data/awe-civic-count-2026-12-11.py'
CAP = 'content/data/awe-civic-exhaust-2026-12-11.json'

FILE = open(A, encoding='utf-8').read()
CAPTURE = open(CAP, encoding='utf-8').read()
VERIFIER = open(V, encoding='utf-8').read()
# Which snapshot belongs to which path. Mutations target all three files: the
# article, the capture it is built from, and the verifier's own expectations.
# An earlier version of this harness only snapshotted the first two, so every
# mutation aimed at the verifier reported ANCHOR ABSENT while mutating a JSON
# file it had mistaken for Python.
SNAP = {A: FILE, CAP: CAPTURE, V: VERIFIER}

MUTATIONS = [
    # ---- metadata ---------------------------------------------------------
    (A, 'status: published', 0, 'status: draft'),
    (A, 'slug: civic-exhaust-dyno-comparison', 0, 'slug: civic-exhaust-dyno'),
    (A, 'category: Exhaust', 0, 'category: Engine'),
    (A, 'vehicle: compact', 0, 'vehicle: coupe'),
    (A, 'vehicle_also: [mid-size]', 0, 'vehicle_also: []'),
    (A, 'published: 2026-12-11', 0, 'published: 2026-12-04'),
    (A, 'last_updated: 2026-12-11', 0, 'last_updated: 2026-12-04'),

    # ---- the four gain claims --------------------------------------------
    ('', '| FE1 | Si | 11th | **+10 hp** | +7 lb-ft |', 0,
     '| FE1 | Si | 11th | **+14 hp** | +7 lb-ft |'),
    ('', '| FK8 | Type R | 10th | **+5 hp** | +9 lb-ft |', 0,
     '| FK8 | Type R | 10th | **+14 hp** | +9 lb-ft |'),
    ('', '| FL5 | Type R | 11th | **+14 hp** | +13 lb-ft |', 0,
     '| FL5 | Type R | 11th | **+5 hp** | +13 lb-ft |'),
    ('', '| FC1/FC3 | Si | 10th | **+6 hp** | +1 lb-ft |', 0,
     '| FC1/FC3 | Si | 10th | **+10 hp** | +1 lb-ft |'),

    # ---- the price floor: the article's spine ---------------------------
    ('', '| FC1/FC3 | $225.00 | Touring-to-Track conversion kit | $1,225.00 |', 0,
     '| FC1/FC3 | $225.00 | cat-back | $1,225.00 |'),
    ('', '| FL5 | $415.00 | Touring-to-Track conversion kit | $1,345.00 |', 0,
     '| FL5 | $415.00 | cat-back | $415.00 |'),
    ('', 'On the FL5 that gap is **$930**', 0, 'On the FL5 that gap is **$80**'),
    ('', '| Condition attached | none | **"(stock downpipe)"** |', 0,
     '| Condition attached | none | none |'),
    ('', 'a "from" price is the cheapest thing in the drop-down', 0,
     'a "from" price is the price of the exhaust'),

    # ---- gain per dollar -------------------------------------------------
    ('', '| FL5 Type R | $1,345 | +14 hp | **$96** |', 0,
     '| FL5 Type R | $1,345 | +14 hp | **$277** |'),
    ('', '| FK8 Type R | $1,385 | +5 hp | **$277** |', 0,
     '| FK8 Type R | $1,385 | +5 hp | **$96** |'),
    ('', 'The FK8 is **2.9× more expensive per claimed horsepower** than the FL5.', 0,
     'The FK8 is **1.2× more expensive per claimed horsepower** than the FL5.'),
    ('', 'a 2.9× spread across four suites', 0, 'a 1.2× spread across four suites'),

    # ---- the dyno-proven split ------------------------------------------
    ('', '**Only the two 11th-generation pages use the word "dyno-proven."**', 0,
     'All four pages use the word "dyno-proven."'),
    ('', 'The two 10th-generation pages state a number with no method attached at all',
     0, 'The two 10th-generation pages state a dyno-tested number'),
    (V, "'FC1/FC3': False, 'FE1': True, 'FK8': False, 'FL5': True", 0,
     "'FC1/FC3': True, 'FE1': True, 'FK8': True, 'FL5': True"),

    # ---- the FL5 qualifier ----------------------------------------------
    ('', '**"(stock downpipe)" is the most important four words in this article.**',
     0, '**"(full exhaust)" is the most important four words in this article.**'),
    ('', '| Condition attached | none | **"(stock downpipe)"** |', 0,
     '| Condition attached | none | none |'),
    ('', 'It also creates an asymmetry you should hold onto', 0,
     'The other three figures were measured on modified cars.'),

    # ---- the absence claims ---------------------------------------------
    ('', '**AWE does not publish the curve for any of the four.**', 0,
     '**AWE publishes a dyno curve for each of the four.**'),
    ('', '**No sound figure is published on any of the four pages.**', 0,
     '**Each page publishes a sound figure.**'),
    ('', 'Zero decibel measurements, on all four suites.', 0,
     'Two decibel measurements, on the Touring suites.'),
    ('', '**No model year appears on any of the four pages.**', 0,
     '**Each page lists its model years.**'),
    ('', '**No CARB Executive Order number appears on any of the four pages.**', 0,
     '**Each page states a CARB Executive Order number.**'),

    # ---- the chassis mapping (the only thing Wikipedia is used for) ------
    ('', 'the sedan (FC1) and the coupe (FC3)', 0,
     'the coupe (FC1) and the sedan (FC3)'),
    ('content/data/awe-civic-count-2026-12-11.py',
     "'FC1/FC3': (6, 1),", 0, "'FC1/FC3': (6, 7),"),
    ('content/data/awe-civic-count-2026-12-11.py',
     "'FK8': (5, 9),", 0, "'FK8': (14, 9),"),

    # ---- the priced expectations the verifier pins -----------------------
    (V, "'FE1': 132_500,", 0, "'FE1': 122_500,"),
    (V, "'FL5': 134_500,", 0, "'FL5': 138_500,"),
    (V, "CATBACK_FLOOR = 100_000", 0, "CATBACK_FLOOR = 10_000"),

    # ---- provenance and site rules --------------------------------------
    ('', 'what those four pages said on 11 December 2026.', 0, 'what those four pages said recently.'),
    ('', 'Sale prices move.', 0, 'The price is fixed.'),
    ('', '### What we did not verify', 0,
     '### What we did not verify\n\nWe may earn a commission on these links.'),
    ('', '### What we did not verify', 0,
     '### What we did not verify\n\nThese are affiliate links.'),
    ('', '### What we did not verify', 0,
     '### What we did not verify\n\nWe tested all four on our own car.'),
    ('', '### What we did not verify', 0,
     '### What we did not verify\n\nSee our /posts/civic-exhaust guide.'),

    # ---- structure -------------------------------------------------------
    ('', '# Every Civic Exhaust AWE Publishes a Dyno Claim For, Ranked by Gain Per Dollar',
     0, '# A Different Headline Entirely.'),
    ('', '## Sources', 0, '## Links'),
]


def run():
    r = subprocess.run([sys.executable, V], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def restore():
    for path, body in SNAP.items():
        open(path, 'w', encoding='utf-8').write(body)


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
    for target, anchor, occurrence, replacement in MUTATIONS:
        path = target or A
        live = SNAP[path]
        if locate(live, anchor) <= occurrence:
            skipped += 1
            misses.append((anchor[:60], 'ANCHOR ABSENT'))
            print(f'  SKIP    {anchor[:60]}')
            continue
        mutated = apply(live, anchor, occurrence, replacement)
        open(path, 'w', encoding='utf-8').write(mutated)
        try:
            rc, out = run()
        finally:
            restore()
        label = f'{path.split("/")[-1]}: {anchor[:55]}'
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
