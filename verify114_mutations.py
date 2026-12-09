"""Mutation tests for verify114.py.

Each mutation breaks exactly one thing the article asserts, and the verifier must
fail. SKIP is not a pass: an anchor that cannot be found counts as a miss, so a
mutation whose anchor has silently disappeared is reported rather than skipped.

The pairs worth watching, all of them mistakes this article actually made or
nearly made before the verifier existed:

  * **A source URL written from memory.** Five of them did not exist on the
    shelf. The verifier resolves every cited URL against the capture, so the
    mutation that swaps one for a plausible-looking part number must fail.
  * **A borrowed review quote.** The fun_fact originally quoted a review from a
    different guide's product. Nothing in this capture is a review body, so the
    mutation that adds quoted text has to be caught.
  * **A count that moves by one.** "171" and "170" differ only in their value,
    which a presence test cannot see. Every headline number is asserted against
    the capture's own arithmetic.

Run: python3 verify114_mutations.py
"""
import subprocess
import sys

from mutate_helper import apply, locate

ART = 'content/articles/114-brake-pad-shelf-scope-guide.md'
DATA = 'content/data/cat-walk-brake-pads-2026-12-07.json'

ART_SRC = open(ART, encoding='utf-8').read()
DATA_SRC = open(DATA, encoding='utf-8').read()

MUTATIONS = [
    # ---- the headline arithmetic ------------------------------------------
    ('the shelf size drifts from 294',
     ART, 'carries 294 items', 0, 'carries 304 items'),
    ('the distinct-part count drifts from 278',
     ART, 'gives **278**', 0, 'gives **288**'),
    ('the 41 that fit becomes 42',
     ART, '| Wholly inside 2007–2013 | **41** |', 0,
     '| Wholly inside 2007–2013 | **42** |'),
    ('the 182 outside parts drifts',
     ART, '| Wholly outside 2007–2013 | **182** |', 0,
     '| Wholly outside 2007–2013 | **184** |'),
    ('the 55 straddling parts drifts',
     ART, '| Straddles 2007–2013 (e.g. `07-18`, `99-13`) | **55** |', 0,
     '| Straddles 2007–2013 (e.g. `07-18`, `99-13`) | **50** |'),
    ('the 19-26 block loses its size',
     ART, '| `19-26` | **58** |', 0, '| `19-26` | **48** |'),
    ('the 99-06 block loses its size',
     ART, '| `99-06` | **45** |', 0, '| `99-06` | **54** |'),
    ('the sixteen-part gap is denied',
     ART, 'The gap is sixteen parts', 0, 'The gap is two parts'),

    # ---- scope ------------------------------------------------------------
    ('the fifteen brake shoes become five',
     ART, 'Twenty-five of the 294 items are **brake shoes**', 0,
     'Five of the 294 items are **brake shoes**'),
    ('the shoe share is wrong',
     ART, '8% of its stock', 0, '2% of its stock'),

    # ---- the qualifier ----------------------------------------------------
    ('the 123 qualifier count drifts',
     ART, '**123 of the 278 pads list a `w/` qualifier', 0,
     '**133 of the 278 pads list a `w/` qualifier'),
    ('sixteen phrasings becomes twelve',
     ART, 'in sixteen distinct phrasings', 0, 'in twelve distinct phrasings'),
    ('the rear drum count drifts',
     ART, '| `w/ Rear Disc Brakes` | **36** |\n| `w/ Rear Drum Brakes` | **32** |',
     0, '| `w/ Rear Disc Brakes` | **36** |\n| `w/ Rear Drum Brakes` | **22** |'),
    ('the drum/disc split in prose drifts',
     ART, 'split 41 pads one way and 38 the other', 0,
     'split 51 pads one way and 38 the other'),

    # ---- the Brembo variant ----------------------------------------------
    ('the unqualified 19-26 count drifts',
     ART, '| `19-26 Silverado 1500` (no qualifier) | 52 |', 0,
     '| `19-26 Silverado 1500` (no qualifier) | 62 |'),
    ('a Brembo price drifts',
     ART, '$82.15, $135.30, $149.99', 0, '$82.15, $135.30, $159.99'),
    ('the other Brembo price drifts',
     ART, '$105.06, $160.09, $197.21', 0, '$105.06, $170.09, $197.21'),
    ('the plain 19-26 ceiling drifts',
     ART, '$25.99 – $407.00', 0, '$25.99 – $417.00'),

    # ---- the Bendix rows --------------------------------------------------
    ('a Bendix price is transposed',
     ART, '$30.99  front  99-06 Silverado 1500 w/o Rear Drum Brakes', 0,
     '$31.99  front  99-06 Silverado 1500 w/o Rear Drum Brakes'),
    ('the w/o reading is inverted',
     ART, '**`w/o Rear Drum Brakes` is a requirement, not a warning.**', 0,
     '**`w/o Rear Drum Brakes` means it will not fit.**'),

    # ---- what nobody publishes -------------------------------------------
    ('a published thickness is claimed',
     ART, '| Pad thickness in mm | **0** |', 0, '| Pad thickness in mm | 12 |'),
    ('a published friction coefficient is claimed',
     ART, '| Friction coefficient | **0** |', 0, '| Friction coefficient | 3 |'),
    ('a published temperature rating is claimed',
     ART, '| Temperature rating | **0** |', 0, '| Temperature rating | 9 |'),
    ('a DOT marking is claimed',
     ART, '| DOT marking | **0** |', 0, '| DOT marking | 1 |'),
    ('the hardware-kit count drifts',
     ART, '| States a hardware kit is included | 52 |', 0,
     '| States a hardware kit is included | 25 |'),
    ('the low-dust count drifts',
     ART, '| Describes itself as low-dust | 16 |', 0,
     '| Describes itself as low-dust | 61 |'),

    # ---- reviews ----------------------------------------------------------
    ('the empty-review count drifts',
     ART, '**132 of the 278 pads have no reviews at all**', 0,
     '**232 of the 278 pads have no reviews at all**'),
    ('the empty share is wrong', ART, '47% of the shelf', 0, '74% of the shelf'),
    ('the top review count drifts',
     ART, 'The highest count on the page is **171**', 0,
     'The highest count on the page is **181**'),
    ('the shared-count family shrinks',
     ART, 'seven different pads display it', 0, 'two different pads display it'),
    ('the family price range drifts',
     ART, 'from $47.89 to $85.46', 0, 'from $47.89 to $95.46'),

    # ---- price by compound ------------------------------------------------
    ('the ceramic count drifts',
     ART, '| Ceramic | 141 |', 0, '| Ceramic | 114 |'),
    ('the organic count drifts',
     ART, '| Organic | 19 |', 0, '| Organic | 91 |'),
    ('the ceramic floor drifts',
     ART, '| Ceramic | 141 | **$25.99** |', 0, '| Ceramic | 141 | **$35.99** |'),
    ('the organic floor drifts',
     ART, '| Organic | 19 | **$71.44** |', 0, '| Organic | 19 | **$17.44** |'),

    # ---- provenance -------------------------------------------------------
    # The failure this suite exists for: a URL that reads like a real product
    # but is not on the shelf. Swapping a real one for a plausible fake must be
    # caught, which is only possible because the verifier reads the capture.
    ('a source URL is replaced with a product not on the shelf',
     ART, 'https://www.americantrucks.com/bendix-silverado1500-premium-ceramic-brake-pads-front-pair-sbc785.html',
     0,
     'https://www.americantrucks.com/bendix-silverado1500-premium-ceramic-brake-pads-front-pair-cfc1044.html'),
    ('a source URL is deleted',
     ART, 'https://www.americantrucks.com/ebc-brakes-silverado1500-ultimax-oem-plus-organic-brake-pads-front-pair-ud2173.html',
     0, 'https://www.americantrucks.com/removed.html'),
    ('a stale date survives',
     ART, '7 December 2026', 0, '25 November 2026'),
    ('the frontmatter date is not updated',
     ART, 'last_updated: 2026-12-07', 0, 'last_updated: 2026-11-25'),

    # ---- a borrowed review quote -----------------------------------------
    ('a review is quoted that this capture does not contain',
     ART, 'The heading, against the shelf', 0,
     'One owner writes <em>"Leveled my 2021 RST perfectly."</em>\n\nThe heading, against the shelf'),

    # ---- site rules -------------------------------------------------------
    ('commission language is added',
     ART, '## Sources', 0, 'We may earn a commission.\n\n## Sources'),
    ('a /posts/ URL is added',
     ART, '## Sources', 0, 'See /posts/brake-pads.\n\n## Sources'),

    # ---- the capture is the thing being trusted ---------------------------
    # Anchored to page 1's own record, which this verifier reads. The first
    # version pointed at "'n': 10" and matched nothing, so the mutation reported
    # SKIP -- a hole that looks like a pass in the summary line.
    ('a capture page is marked as never having passed its gate',
     DATA, '"grid_size": 30,\n     "attempt": 1,\n     "expected": 30,\n     "ok": true',
     0, '"grid_size": 30,\n     "attempt": 1,\n     "expected": 30,\n     "ok": false'),
    ('the captured listing total is wrong',
     DATA, '"showing": [\n      "1",\n      "30",\n      "294"', 0,
     '"showing": [\n      "1",\n      "30",\n      "384"'),
]


def run():
    r = subprocess.run([sys.executable, 'verify114.py'],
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
