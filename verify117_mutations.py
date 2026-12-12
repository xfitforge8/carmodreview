"""Mutation-test the F-150 verifier.

The verifier passed 56 assertions on a draft whose device price floor was
$149.99 when the real floor in that bucket was $30.00. It passed because it
pinned the bucket's count and never its floor. This harness exists to prove
the fixed verifier fails on that class of error, and on the others the article
depends on.

Every mutation edits a real file, re-runs the verifier, and requires a
non-zero exit. A SKIP is not a pass and ANCHOR ABSENT counts as a miss.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(ROOT, 'content/articles/117-f150-chip-tune-guide.md')
VER = os.path.join(ROOT, 'content/data/f150-tune-count-2026-12-11.py')
CAP = os.path.join(ROOT, 'content/data/f150-tuner-listing-2026-12-11.json')
CLM = os.path.join(ROOT, 'content/data/f150-tuner-claims-2026-12-11.json')

SNAP = {p: open(p, encoding='utf-8').read() for p in (ART, VER, CAP, CLM)}


def restore():
    for path, body in SNAP.items():
        open(path, 'w', encoding='utf-8').write(body)


def run():
    r = subprocess.run([sys.executable, VER], capture_output=True, text=True, cwd=ROOT)
    return r.returncode == 0, (r.stdout + r.stderr)


# (label, path, old, new)
MUTATIONS = [
    # --- the exact error the first verifier missed ---
    ('device price floor claim raised to $199.99', ART,
     '| Flash devices, inline modules and power packages | **78** | **$149.99 – $2,655.00** |',
     '| Flash devices, inline modules and power packages | **78** | **$199.99 – $2,655.00** |'),
    ('non-tune count changed from 23 to 20', ART,
     '**23 are not tune devices at all**', '**20 are not tune devices at all**'),
    ('accessory count changed from 10 to 9', ART,
     '| Mounts, vent mounts, OBD cables and splitters | **10** |',
     '| Mounts, vent mounts, OBD cables and splitters | **9** |'),
    ('throttle bucket dropped from the table', ART,
     '| Throttle boosters and pedal controllers | **8** | **$268.00 – $439.99** |\n', ''),
    ('priced total changed from 101 to 104', ART,
     '| Priced non-zero listings | **101** | — |',
     '| Priced non-zero listings | **104** | — |'),
    # --- the "no chip" finding ---
    ('article claims products are named chips', ART,
     'not one product title contains the word "chip."',
     'several product titles contain the word "chip."'),
    ('chip phrase removed entirely', ART, 'Chips & Tuners', 'Tuners Only'),
    ('capture mutated: a product renamed to include "chip"', CAP,
     '"name": "Bully Dog BDX Tuner (21-26 5.0L F-150)"',
     '"name": "Bully Dog Performance Chip (21-26 5.0L F-150)"'),
    # --- the EO finding ---
    ('EO number changed from D-660-121', ART, 'D-660-121', 'D-660-999'),
    ('article says two devices publish an EO', ART,
     'exactly one publishes a CARB Executive Order number',
     'two publish a CARB Executive Order number'),
    ('COBB attributed a California exclusion', ART,
     '| COBB Accessport V3 | **$770.00** | **Yes — D-660-121** | None |',
     '| COBB Accessport V3 | **$770.00** | **Yes — D-660-121** | **Not for sale in California** |'),
    ('claims capture: COBB price changed', CLM, '"price": "770.00"', '"price": "780.00"'),
    ('claims capture: COBB EO stripped', CLM, '"D-660-121"', '"D-660-122"'),
    ('claims capture: California exclusion removed from TruControl', CLM,
     '"not_ca": 2', '"not_ca": 0'),
    # --- the Bully Dog contradiction ---
    ('Bully Dog quote changed to 2021-2026', ART,
     '> Pre-Configured Bully Dog Tunes (**2021-2025 Model Years Only**)',
     '> Pre-Configured Bully Dog Tunes (**2021-2026 Model Years Only**)'),
    ('claims capture: Bully pre-config window changed', CLM,
     'Pre-Configured Bully Dog Tunes (2021-2025 Model Years Only)',
     'Pre-Configured Bully Dog Tunes (2021-2026 Model Years Only)'),
    # --- gain claims ---
    ('COBB peak figure changed', ART, '**14 RWHP / 16 RWTQ**', '**41 RWHP / 16 RWTQ**'),
    ('claims capture: COBB peak bullet changed', CLM,
     'Peak Gains: 14 RWHP / 16 RWTQ', 'Peak Gains: 41 RWHP / 16 RWTQ'),
    ('Livernois 125 claim changed', ART, '"up to **125 horsepower** gains',
     '"up to **152 horsepower** gains'),
    # --- forbidden claims ---
    ('article claims first-hand installation', ART,
     'there is not one to find for this truck.',
     'we chipped our own truck and it works.'),
    # --- capture-level count mutations ---
    ('capture: reported total changed', CAP, '"total_matching": "133"', '"total_matching": "140"'),
    ('capture: a throttle-bucket price shifted', CAP,
     '"price": "$268.00"', '"price": "$298.00"'),
    # --- remove a required article phrase ---
    ('seo_desc reverted to the old nine count', ART,
     '23 of the priced ones are not tune devices at all',
     'nine are mounts and cables'),
    ('article stops naming TruControl', ART, 'TruControl', 'The inline module'),
    ('article stops publishing the EO code', ART, 'D-660-121', 'an executive order'),
]

caught = missed = skipped = 0
for label, path, old, new in MUTATIONS:
    restore()
    body = open(path, encoding='utf-8').read()
    if old not in body:
        print(f'  ANCHOR ABSENT  {label}')
        missed += 1
        continue
    open(path, 'w', encoding='utf-8').write(body.replace(old, new))
    ok, out = run()
    if ok:
        print(f'  MISSED         {label}')
        missed += 1
    else:
        print(f'  CAUGHT         {label}')
        caught += 1

restore()
ok, out = run()
if not ok:
    print('  BASELINE BROKEN after restore:', out[-400:])
    skipped += 1

print()
print(f'mutations: {len(MUTATIONS)}   caught: {caught}   missed: {missed}   skipped: {skipped}')
