"""Mutation tests for verify115.py.

Every mutation breaks exactly one thing the article asserts. SKIP is not a pass:
an anchor that cannot be found counts as a miss, so a mutation whose anchor has
silently disappeared is reported rather than skipped -- that is how the capture
for this article lost two rows without anything failing.

The pairs worth watching, all of them things this article got wrong before the
verifier existed:

  * **A 0-60 figure that moves by a tenth.** 5.6 and 5.4 differ only in value.
    Every figure in the table is asserted against the capture's own arithmetic.
  * **A tuned car folded into the factory set.** Deleting the apostrophe-level
    distinction between "the quickest BRZ" and "the quickest BRZ you can buy" is
    a one-word edit and the single most misleading thing this page could say.
  * **The gearbox pair broken by re-pairing.** If the verifier ever stops
    matching a gearbox row to its same-trim counterpart, the article's central
    claim stops being checked and the numbers still look right.

Run: python3 verify115_mutations.py
"""
import subprocess
import sys

from mutate_helper import apply, locate

ART = 'content/articles/115-gr86-vs-brz-zero60.md'
DATA = 'content/data/gr86-brz-zero60-2026-12-08.tsv'

ART_SRC = open(ART, encoding='utf-8').read()
DATA_SRC = open(DATA, encoding='utf-8').read()

MUTATIONS = [
    # ---- the headline arithmetic ------------------------------------------
    ('the entry count drifts',
     ART, 'Twenty-two entries', 0, 'Twenty-six entries'),
    ('the timed-row count drifts',
     ART, 'Eighteen of them carry a time', 0, 'Twenty of them carry a time'),
    ('the comparison count drifts',
     ART, 'ten same-year comparisons', 0, 'twelve same-year comparisons'),
    ('the one-Toyota-win claim is denied',
     ART, 'the Toyota row is quicker in exactly one', 0,
     'the Toyota row is never quicker'),

    # ---- the 2022 table ---------------------------------------------------
    ('the quickest 5.6 becomes 5.4',
     ART, '| Quickest listed | **5.6** | **5.6** |', 0,
     '| Quickest listed | **5.6** | **5.4** |'),
    ('the slowest 6.3 drifts',
     ART, '| Slowest listed | 6.3 | 6.3 |', 0,
     '| Slowest listed | 6.3 | 6.4 |'),
    ('a quarter mile drifts',
     ART, '| Quarter mile, quickest | 14.1 | 14.1 |', 0,
     '| Quarter mile, quickest | 14.1 | 14.2 |'),
    ('the slow quarter mile drifts',
     ART, '| Quarter mile, slowest | 14.8 | 14.8 |', 0,
     '| Quarter mile, slowest | 14.8 | 14.9 |'),
    ('the 14.6 duplicate is concealed',
     ART, 'a different quarter-mile (14.6)', 0,
     'a different quarter-mile (14.8)'),

    # ---- the gearbox table -------------------------------------------------
    ('the 2013 manual row drifts',
     ART, '| 2013 | Subaru | BRZ Limited | **6.3** (Manual) | 7.6 | **1.3 s** |', 0,
     '| 2013 | Subaru | BRZ Limited | **6.3** (Manual) | 7.4 | **1.1 s** |'),
    ('the 2017 auto row drifts',
     ART, '| 2017 | Toyota | 86 | **7.7** (Auto) | 6.3 | **1.4 s** |', 0,
     '| 2017 | Toyota | 86 | **7.7** (Auto) | 6.5 | **1.2 s** |'),
    ('the 2022 manual row drifts',
     ART, '| 2022 | Toyota | GR86 Premium | **5.6** (Manual) | 6.3 | **0.7 s** |', 0,
     '| 2022 | Toyota | GR86 Premium | **5.6** (Manual) | 6.1 | **0.5 s** |'),
    ('the gap range is narrowed',
     ART, '0.7 to 1.4 seconds', 0, '0.2 to 0.4 seconds'),

    # ---- the claim that keeps the badge honest -----------------------------
    # The whole article turns on refusing to call the 1.6 a badge result. This
    # mutation makes the page say the opposite of its own finding.
    ('the 1.6 is re-attributed to the badge',
     ART, 'That 1.6 is not a badge result.', 0,
     'That 1.6 is a badge result.'),
    ('the 1.6 stops being named',
     ART, '1.6 seconds, in 2017', 0, '1.9 seconds, in 2017'),

    # ---- the tuned cars ----------------------------------------------------
    ('the tuned BRZ figure drifts',
     ART, '**2014 Crawford Engineering Subaru BRZ at 4.4**', 0,
     '**2014 Crawford Engineering Subaru BRZ at 5.4**'),
    ('the tuned GT86 figure drifts',
     ART, '**2015 Cosworth Toyota GT86 at 4.8**', 0,
     '**2015 Cosworth Toyota GT86 at 5.8**'),
    ('the quickest factory figure drifts',
     ART, 'the quickest factory car on the list is a 5.4', 0,
     'the quickest factory car on the list is a 4.4'),
    ('a tuned row is inserted into the factory table',
     ART, '| 2013 | Subaru | BRZ Limited (Manual) | **6.3** | 14.9 |', 0,
     '| 2013 | Subaru | BRZ Limited (Manual) | **6.3** | 14.9 |\n'
     '| 2014 | Subaru | Crawford Engineering Subaru BRZ | 4.4 | 12.9 |'),

    # ---- the table rows themselves ----------------------------------------
    ('the 2012 GT86 figure drifts',
     ART, '| 2012 | Toyota | GT86 | **7.4** | — |', 0,
     '| 2012 | Toyota | GT86 | **7.7** | — |'),
    ('the 2023 BRZ figure drifts',
     ART, '| 2023 | Subaru | BRZ Limited | **5.4** | 13.9 |', 0,
     '| 2023 | Subaru | BRZ Limited | **5.5** | 13.9 |'),
    ('a table row is deleted',
     ART, '| 2018 | Subaru | BRZ tS | 6.3 | 14.9 |\n', 0, ''),
    ('an absent quarter mile becomes a zero',
     ART, '| 2012 | Toyota | GT86 | **7.4** | — |', 0,
     '| 2012 | Toyota | GT86 | **7.4** | 0 |'),

    # ---- provenance and site rules ---------------------------------------
    ('the read date drifts',
     ART, '8 December 2026', 0, '6 December 2026'),
    ('the frontmatter date is stale',
     ART, 'last_updated: 2026-12-08', 0, 'last_updated: 2026-12-01'),
    ('the source compilation stops being named',
     ART, 'Zero To 60 Times', 0, 'a public index'),
    ('the no-measurement disclosure is removed',
     ART, '**No car was driven for this article.**', 0, ''),
    ('commission language is added',
     ART, '## Sources', 0, 'We may earn a commission.\n\n## Sources'),
    ('a /posts/ URL is added',
     ART, '## Sources', 0, 'See /posts/gr86.\n\n## Sources'),

    # ---- the capture is the thing being trusted ---------------------------
    # Anchored to the 2027 rows, which is exactly what the first parse dropped.
    ('an unreleased car is given a time',
     DATA, 'toyota\t2027\tGR86 Yuzu Edition\t\t', 0,
     'toyota\t2027\tGR86 Yuzu Edition\t6.1\t'),
    ('a tuned row is reclassified as factory',
     DATA, 'subaru\t2014\tCrawford Engineering Subaru BRZ\t4.4\t12.9', 0,
     'subaru\t2014\tBRZ\t4.4\t12.9'),
    ('a factory figure is changed in the capture',
     DATA, 'toyota\t2025\tGR86 Trueno Edition\t5.6\t14.1', 0,
     'toyota\t2025\tGR86 Trueno Edition\t5.3\t14.1'),
]


def run():
    r = subprocess.run([sys.executable, 'verify115.py'],
                       capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def restore():
    open(ART, 'w', encoding='utf-8').write(ART_SRC)
    open(DATA, 'w', encoding='utf-8').write(DATA_SRC)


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
        src = {ART: ART_SRC, DATA: DATA_SRC}[path]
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
