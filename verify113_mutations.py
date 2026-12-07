"""Mutation tests for verify113.py.

Each mutation breaks exactly one claim the article makes, runs the verifier, and
requires it to fail. A SKIP is not a pass: an anchor that cannot be found counts
as a miss, exactly like one the verifier wrongly accepted.

Article 113's blind spots are narrow, because every claim is a figure read off a
live page. The failure modes worth mutating:

  * **The two modules get conflated.** The entire article is that RA007 and RA010
    differ on emissions. Swapping their codes, prices or legality is the mistake a
    careless edit makes, and it reads perfectly.

  * **A price drifts by a digit.** $264.95 and $399.95 sit one digit apart from
    plausible neighbours; a stale figure is how the F-150 page went wrong.

  * **The engine claim softens.** "L84" becoming "5.3" is the exact vagueness the
    article exists to correct.

  * **The honesty terms get deleted.** The limits section and the attribution of
    the MPG figure to Range rather than to us are the article's trust surface.

  * **A capture is treated as trustworthy when it failed its gate.** Mutating the
    data file to gate_ok false must fail, or the gate assertions are decorative.

Run: python3 verify113_mutations.py
"""
import json
import subprocess
import sys

from mutate_helper import apply, locate

ART = 'content/articles/113-silverado-53-dfm-two-modules-one-legal.md'
DATA = 'content/data/afm-dfm-2026.json'
ART28 = 'content/articles/28-afm-dfm-disabler-carb-legal.md'

ART_SRC = open(ART, encoding='utf-8').read()
DATA_SRC = open(DATA, encoding='utf-8').read()
ART28_SRC = open(ART28, encoding='utf-8').read()

# (label, file, anchor, occurrence, replacement)
MUTATIONS = [
    # ---- the two modules get conflated -----------------------------------
    ('RA007 is given RA010\'s emission code',
     ART, 'Emission Code 1', 1, 'Emission Code 7'),
    ('RA010 is called California legal',
     ART, 'it is not legal in California', 0, 'it is legal in California'),
    ('the modules swap prices',
     ART, '**$264.95**', 0, '**$399.95**'),
    ('RA007 stops being the CA-legal one',
     ART, '50-state compliant', 0, 'not 50-state compliant'),
    ('the emission-code difference is hidden',
     ART, 'Emission Code 1 versus Emission Code 7 is the entire difference', 0,
     'The two modules differ in ways that may not matter'),

    # ---- a figure drifts -------------------------------------------------
    ('the RA007 price gains a digit',
     ART, '$264.95', 0, '$246.95'),
    ('the RA010 price drops a digit',
     ART, '$399.95', 0, '$399.50'),
    ('the review count is changed',
     ART, '4.7 · 142', 0, '4.7 · 131'),
    ('the rating is changed',
     ART, '4.7 · 142', 0, '4.6 · 142'),
    ('the dollar difference is wrong',
     ART, 'It costs $135 more.', 0, 'It costs $100 more.'),
    ('manual mode is claimed',
     ART, 'the 10-speed', 0, 'the 8-speed'),

    # ---- the engine claim softens ---------------------------------------
    ('the engine code is dropped',
     ART, 'the **L84 EcoTec3 V8**', 0, 'the EcoTec3 V8'),
    ('the horsepower is changed',
     ART, '355 horsepower', 0, '385 horsepower'),
    ('the torque is changed',
     ART, '383 lb-ft', 0, '383 Nm'),
    ('the DFM-unchanged claim is inverted',
     ART, '**DFM is still\non the 2026 trucks.**', 0,
     '**DFM was removed for the 2026 trucks.**'),

    # ---- fitment ----------------------------------------------------------
    ('RA010 loses its 2023-2026 fitment',
     ART, 'covers the same\n2023–2026 trucks', 0,
     'covers only older\n2023–2026 trucks'),

    # ---- the MPG trade-off ------------------------------------------------
    ('the MPG figure is changed',
     ART, '**2 to 3 MPG**', 0, '**5 to 6 MPG**'),
    ('the coasting behaviour is reversed',
     ART, 'deliberately leaves 0-cylinder\ncoasting active', 0,
     'deliberately disables 0-cylinder\ncoasting'),

    # ---- honesty terms ----------------------------------------------------
    ('the limits section is removed',
     ART, '### What this page cannot tell you', 0, '### Notes'),
    ('the no-failure-rate line is deleted',
     ART, '**No failure rate, in either direction.**', 0,
     '**A modest failure rate.**'),
    ('the MPG attribution to Range is deleted',
     ART, 'Range states on the RA007 page', 0,
     'We measured on the RA007 page'),
    ('the not-comparable review caveat is deleted',
     ART, 'RA010\'s review base is not comparable', 0,
     'RA010 has a comparable review base'),
    ('the "not a lifter repair" line is inverted',
     ART, 'Neither fixes oil consumption', 0,
     'Both fix oil consumption'),
    ('the "removable is not warranty" line is deleted',
     ART, '"removable" is not "GM has agreed', 0,
     '"removable" also means "GM has agreed'),

    # ---- site rules -------------------------------------------------------
    ('commission language is added', ART, '## Sources', 0,
     'We may earn a commission on these links.\n\n## Sources'),
    ('affiliate language is added', ART, '## Sources', 0,
     'These are affiliate links.\n\n## Sources'),
    ('a /posts/ URL is added', ART, '## Sources', 0,
     'See /posts/dfm-guide.\n\n## Sources'),

    # ---- the capture gate is decorative if this is not caught -------------
    ('a capture is marked as having failed its gate', DATA,
     '"gate_ok": true', 0, '"gate_ok": false'),
    ('the RA007 price is wrong in the capture', DATA,
     '"price": "264.95"', 0, '"price": "264.99"'),
    ('RA010 is recorded as carrying Emission Code 1', DATA,
     '"emission_code_7": true', 0, '"emission_code_7": false'),
    ('the DFM-unchanged evidence is removed', DATA,
     '"dfm_unchanged": true', 0, '"dfm_unchanged": false'),

    # ---- article 28, refreshed in the same pass --------------------------
    ('article 28 keeps the stale 131 review count',
     ART28, '4.7 · 142', 0, '4.7 · 131'),
    ('article 28 states a different RA007 price in its verdict line',
     ART28, 'RA007, $264.95.', 0, 'RA007, $254.95.'),
    ('article 28 states a different RA007 price in its spec row',
     ART28, '<dt>Price</dt><dd>$264.95</dd>', 0,
     '<dt>Price</dt><dd>$254.95</dd>'),
    ('article 28 loses the RA010 finding',
     ART28, 'RA010', 0, 'RA009'),
    ('the article 28 cross-link points at a slug that does not exist',
     ART28, 'article:silverado-53-dfm-two-modules-one-legal', 0,
     'article:silverado-dfm-guide'),
    ('article 28 keeps a stale read date',
     ART28, '6 December 2026', 0, '27 November 2026'),
]


def run():
    r = subprocess.run([sys.executable, 'verify113.py'], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def restore():
    open(ART, 'w', encoding='utf-8').write(ART_SRC)
    open(DATA, 'w', encoding='utf-8').write(DATA_SRC)
    open(ART28, 'w', encoding='utf-8').write(ART28_SRC)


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
        src = {ART: ART_SRC, DATA: DATA_SRC, ART28: ART28_SRC}[path]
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
