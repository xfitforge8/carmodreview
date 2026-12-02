"""Mutation-test verify100: every mutation must be caught.

A mutation whose pattern is absent reports SKIP, which is NOT a pass.
"""
import shutil
import re
import subprocess
import sys

ART = 'content/articles/100-corvette-afm-dfm-disabler-verdict.md'
BAK = '/tmp/a100.bak'
shutil.copy(ART, BAK)
orig = open(ART, encoding='utf-8').read()

MUTS = [
    # --- the central finding, both directions ---
    ('swap the fitment onto the legal product',
     '| Corvette fitment published | **Yes — 2014-2019 C7** | **None** | **None** |',
     '| Corvette fitment published | **None** | **Yes — 2014-2019 C7** | **None** |'),
    ('swap the emission codes',
     '| Emission Code | **7** | **1** | **7** |',
     '| Emission Code | **1** | **7** | **7** |'),
    ('claim the two facts sit on one product',
     'The module that fits a Corvette is not California-legal; the module that is California-legal does not list a Corvette',
     'The module that fits a Corvette is California-legal'),
    ('put the MPG disclosure on the fitting product',
     'The MPG disclosure is on the wrong product',
     'The MPG disclosure is on the right product'),
    ('disclose MPG on the wrong part number',
     'It is attached to **RA007**.',
     'It is attached to **RA003B**.'),

    # --- fitment ---
    ('extend the C7 range to 2020',
     '2014-2019 Corvette C7 models are supported', '2014-2020 Corvette C7 models are supported'),
    ('claim a C8 fitment',
     '**On a C8: there is nothing to buy.**',
     '**On a C8: RA003B fits.**'),
    ('deny RA007 omits Corvette',
     'The word Corvette does not appear on the page',
     'The word Corvette appears on the page'),

    # --- prices ---
    ('invent a price',
     'RA003B at **$280.95**', 'RA003B at **$289.95**'),
    ('drift a table price',
     '| Price | **$280.95** | **$264.95** | **$251.95** |',
     '| Price | **$280.95** | **$264.95** | **$259.95** |'),

    # --- arithmetic / counts ---
    ('three products becomes four',
     'Range sells three relevant part numbers',
     'Range sells four relevant part numbers'),

    # --- ratings ---
    ('invent a review count',
     '| Rating / reviews | 4.8 / 12 | 5.0 / 21 | — / 2 |',
     '| Rating / reviews | 4.8 / 14 | 5.0 / 21 | — / 2 |'),

    # --- verdicts ---
    ('drop the California verdict',
     '**In California: don\'t.**', '**In California: consider it.**'),
    ('drop the without-a-disabler verdict',
     '### The verdict: without a disabler', '### Some notes'),
    ('drop the with-a-disabler verdict',
     '### The verdict: with a disabler', '### More notes'),

    # --- legal position ---
    ('claim a recall happened',
     'there was no recall, and there has been no payout',
     'there was a recall, and there has been a payout'),

    # --- disclosures ---
    ('claim we tested it',
     'We did not fit one, drive one, or test one', 'We fitted one, drove one, and tested one'),
    ('drop the absence-of-evidence disclosure',
     'absence of evidence, not proof of incompatibility',
     'proof of incompatibility'),
    ('add commission language',
     'No figure in this article was supplied by a retailer',
     'We may earn a commission. No figure in this article was supplied by a retailer'),

    # --- status / metadata ---
    ('status flipped to published', 'status: draft', 'status: published'),
    ('capture date drifted', 'published: 2026-12-02', 'published: 2026-12-01'),
    ('category changed', 'category: Engine', 'category: Tuning'),
    ('vehicle changed', 'vehicle: sports-car', 'vehicle: truck'),
]

bad = 0
for label, old, new in MUTS:
    if old not in orig:
        print(f'SKIP (pattern absent, NOT a pass): {label}')
        bad += 1
        continue
    open(ART, 'w', encoding='utf-8').write(orig.replace(old, new, 1))
    r = subprocess.run([sys.executable, 'verify100.py'], capture_output=True, text=True)
    fails = re.findall(r'FAIL (.*)', r.stdout)
    ok = r.returncode != 0
    print(f'{"CAUGHT " if ok else "MISSED "} {label}')
    if ok:
        for f in fails[:1]:
            print(f'           {f[:95]}')
    else:
        bad += 1

shutil.copy(BAK, ART)
print()
r = subprocess.run([sys.executable, 'verify100.py'], capture_output=True, text=True)
print('restored:', r.stdout.strip().splitlines()[-1])
print('problems:', bad)
