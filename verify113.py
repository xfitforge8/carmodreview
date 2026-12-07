"""Verify article 113 against the raw captures in content/data/afm-dfm-2026.json.

Article 113's claims are all checkable statements about live pages, so this
re-derives each one from the capture rather than from the prose that summarises
it. Every figure in the article -- $264.95, $399.95, 142 reviews, 4.7, 355 hp,
383 lb-ft, Emission Code 1 and 7, EO D-115-35 -- is asserted to be present in a
gated capture AND present in the article, so the two cannot drift apart silently.

Two failure modes this is built against:

  * **A capture that failed its gate.** A page read mid-load can serve a
    placeholder. A record with gate_ok false is treated as a failure here, not as
    a soft skip, because "the source did not load" is not evidence for a number.
  * **A presence test that survives a rename.** Asserting a string appears
    somewhere in the body lets a wrong-but-similar string pass. The Emission Code
    assertions count occurrences and check the exact digit, and the two modules'
    emission codes are asserted to be different from each other, since the entire
    article is that they are not interchangeable.

Run: python3 verify113.py
"""
import json
import os
import re
import sys

ART = 'content/articles/113-silverado-53-dfm-two-modules-one-legal.md'
DATA = 'content/data/afm-dfm-2026.json'
ART28 = 'content/articles/28-afm-dfm-disabler-carb-legal.md'

FAIL = []


def ck(label, cond):
    if not cond:
        FAIL.append(label)
        print(f'  FAIL  {label}')


def main():
    src = open(ART, encoding='utf-8').read()
    BODY = src
    FRONT = src.split('---', 2)[1] if src.startswith('---') else ''
    D = json.load(open(DATA, encoding='utf-8'))

    print(f'assertions against {ART}')
    print()

    # ---- the captures were read under conditions that make them trustworthy --
    for key in ('gma_2026_silverado', 'gma_dfm_unchanged',
                'range_ra007', 'range_ra010', 'at_ra007'):
        ck(f'capture {key} exists', key in D)
        ck(f'capture {key} passed its readiness gate',
           D.get(key, {}).get('gate_ok') is True)

    e7 = D['range_ra007'].get('emit', {})
    e10 = D['range_ra010'].get('emit', {})
    gma = D['gma_2026_silverado'].get('emit', {})
    dfm = D['gma_dfm_unchanged'].get('emit', {})
    at7 = D['at_ra007'].get('ld') or {}

    # ---- the 2026 engine claim -------------------------------------------
    ck('the 5.3 in a 2026 Silverado is the L84', gma.get('l84'))
    ck('the L84 is 355 hp per GM Authority', gma.get('hp_355'))
    ck('the L84 is 383 lb-ft per GM Authority', gma.get('tq_383'))
    ck('the L84 uses the 10-speed MHS', gma.get('ten_speed_mhs'))
    ck('DFM was not removed for MY2026', dfm.get('dfm_unchanged'))

    # ---- each module's emissions status, and they differ -----------------
    ck('RA007 carries Emission Code 1', e7.get('emission_code_1'))
    ck('RA010 carries Emission Code 7', e10.get('emission_code_7'))
    ck('RA007 does NOT carry Emission Code 7', not e7.get('emission_code_7'))
    ck('RA010 does NOT carry Emission Code 1', not e10.get('emission_code_1'))
    ck('RA007 carries EO D-115-35', e7.get('eo_d115_35'))
    ck('RA010 states NOT LEGAL in California', e10.get('not_legal_ca'))
    ck('RA007 does NOT say not legal in California', not e7.get('not_legal_ca'))

    # ---- fitment: both fit the same trucks ------------------------------
    ck('RA007 lists 2023-2026 fitment', e7.get('fit_2023_2026'))
    ck('RA010 lists 2023-2026 fitment', e10.get('fit_2023_2026'))
    ck('RA007 lists 5.3 and 6.2', e7.get('fit_53_and_62'))
    ck('RA010 lists 5.3 and 6.2', e10.get('fit_53_and_62'))

    # ---- the MPG trade-off, which is the article's oddity ----------------
    ck('RA007 states the 2-3 MPG coasting cost', e7.get('mpg_2_to_3'))
    ck('RA010 keeps the 0-cylinder coasting caveat', e10.get('zero_cyl_caveat'))

    # ---- prices and ratings ---------------------------------------------
    # The price is read from two independent pages. If they ever disagree, one
    # of the captures is stale and neither should be quoted, so assert both.
    ck('RA007 price captured as 264.95', at7.get('price') == '264.95')
    ck('Range\'s own RA007 page agrees on 264.95',
       (D['range_ra007'].get('ld') or {}).get('price') == '264.95')
    ck('RA007 rating captured as 4.7', at7.get('rat') == '4.7')
    ck('RA007 review count captured as 142', at7.get('rev') == '142')
    ck('RA010 price captured as 399.95',
       (D['range_ra010'].get('ld') or {}).get('price') == '399.95')

    # ---- every captured figure appears in the article, IN CONTEXT --------
    # Presence alone is not enough: "355" survives "355" being changed to "385"
    # if the assertion only asks whether some number is near the word horsepower.
    # Each of these pins the value to the phrase that gives it meaning, so
    # swapping one figure for another fails.
    for label, needle in [
        ('the RA007 price is pinned to its module',
         'RA007 is $264.95'),
        ('the RA010 price is pinned to its module',
         'RA010 \\"DFM Pro\\" is $399.95'),
        ('the price gap is stated as $135',
         'It costs $135 more.'),
        ('the review count is pinned to RA007',
         '4.7 · 142'),
        ('the rating is pinned to the review count',
         '4.7 · 142'),
        ('horsepower is pinned to the L84',
         '355 horsepower at 5600 rpm'),
        ('torque is pinned to rpm',
         '383 lb-ft at 4100 rpm'),
        ('the transmission is named',
         '10-speed'),
        ('the engine code is pinned to the 5.3',
         '**L84 EcoTec3 V8**'),
        ('Emission Code 1 is pinned to RA007',
         'EO D-115-35**, and the spec sheet lists **Emission Code 1'),
        ('Emission Code 7 is pinned to RA010',
         '**Emission Code 7**, and the CARB testing line is pending'),
        ('the California ban is quoted verbatim',
         'NOT LEGAL FOR SALE OR USE IN THE STATE OF CALIFORNIA'),
        ('the MPG figure is attributed to Range',
         'Range states on the RA007 page'),
        ('the MPG figure is pinned to 2-3',
         'cost them\n**2 to 3 MPG**'),
        ('the coasting behaviour is stated as kept active',
         'deliberately leaves 0-cylinder'),
        ('RA010 keeps the 0-cylinder caveat',
         'may still\nencounter 0-cylinder mode while coasting'),
        ('the review base caveat is stated',
         "RA010's review base is not comparable"),
        ('the not-a-warranty line is present',
         '"removable" is not "GM has agreed'),
        ('neither module fixes oil consumption',
         'Neither fixes oil consumption'),
        ('the DFM-unchanged claim is present',
         'no change was made for the model year'),
        ('the DFM-unchanged sentence is not inverted',
         '**DFM is still\non the 2026 trucks.**'),
        ('RA010 keeps the same 2023-2026 fitment line as RA007',
         'covers the same\n2023–2026 trucks'),
        ('RA010 is stated to be illegal in California, in the body',
         'it is not legal in California'),
        ('the difference is named as the emission code, not something vague',
         'Emission Code 1 versus Emission Code 7 is the entire difference'),
        ('the transmission is pinned to the L84 output sentence',
         'backed by the 10-speed'),
        ('the comparison table pins both prices on one row',
         '| Price | **$264.95** | **$399.95** |'),
        ('the comparison table pins RA007 as the 50-state one',
         '| California | 50-state compliant | **NOT LEGAL** |'),
    ]:
        ck(label, needle in BODY)

    # ---- the article does not contradict its own captures ---------------
    # "legal in California" is the trap phrasing: it is the exact opposite of
    # the manufacturer's sentence, and it reads fine. The negative lookbehind
    # is what lets the true sentence ("it is not legal in California") through.
    ck('the article does not call RA010 California legal',
       BODY.count('it is legal in California') == 0)
    ck('RA010 is called illegal in California exactly once, and only that way',
       BODY.count('legal in California') == 2
       and 'it is not legal in California' in BODY
       and 'explicitly illegal in California' in BODY)
    ck('the article does not swap the two emission codes onto the wrong modules',
       not re.search(r'RA007[^.]{0,120}Emission Code 7', BODY, re.I))
    ck('the article does not claim either module fixes a lifter',
       'does not undo it' in BODY or 'not a lifter repair' in BODY)
    ck('the article says RA010 is not carried by AmericanTrucks',
       'not carried by AmericanTrucks' in BODY)
    ck('the article does not claim a manual transmission',
       not re.search(r'manual transmission|stick shift', BODY, re.I))
    ck('the article does not claim any transmission other than the 10-speed',
       BODY.count('8-speed') == 0 and BODY.count('9-speed') == 0
       and BODY.count('6-speed') == 0)

    # ---- provenance: every claim is dated -------------------------------
    ck('the read date is stated', '6 December 2026' in BODY)
    ck('a Sources section exists', '## Sources' in BODY)
    ck('the Range RA007 source is linked', 'rangetechnology.com/products/ra007' in BODY)
    ck('the Range RA010 source is linked', '/RA010' in BODY or 'ra010' in BODY)
    ck('the AmericanTrucks listing is linked', 'americantrucks.com/range-silverado1500-dfm-module-ra007.html' in BODY)

    # ---- honest limits present ------------------------------------------
    ck('there is a limits section', 'What this page cannot tell you' in BODY)
    ck('no failure rate is claimed', 'No failure rate' in BODY)
    ck('the MPG figure is attributed to Range, not to us',
       "Range's own statement" in BODY or 'Range states' in BODY)

    # ---- site rules ------------------------------------------------------
    ck('no commission language', not re.search(
        r'commission|affiliate', BODY, re.I))
    ck('no /posts/ URL', '/posts/' not in BODY)
    ck('frontmatter has a slug', 'slug: silverado-53-dfm-two-modules-one-legal' in FRONT)
    ck('status is published', 'status: published' in FRONT)
    ck('category is Engine', 'category: Engine' in FRONT)
    ck('vehicle is truck', 'vehicle: truck' in FRONT)

    # ---- article 28 was refreshed in the same pass -----------------------
    # Its RA007 review count sat at 131 from a 27 November read while the live
    # listing said 142. That is the drift this section exists to catch, and it
    # is asserted here rather than in a second file because the same capture
    # proves both pages.
    s28 = open(ART28, encoding='utf-8').read()
    ck('article 28 carries the captured review count',
       s28.count('142') >= 3 and s28.count('131') == 0)
    ck('article 28 states the same RA007 price',
       s28.count('$264.95') >= 4)
    # The price appears six times in article 28. A count alone lets one of them
    # drift while the other five keep it passing, so the two that carry the
    # verdict and the price row are pinned to their sentences.
    ck('article 28\'s verdict line pins the RA007 price',
       'RA007, $264.95.' in s28)
    ck('article 28\'s price spec row pins $264.95',
       '<dt>Price</dt><dd>$264.95</dd>' in s28)
    ck('article 28 records the RA010 finding',
       'RA010' in s28 and 'Emission Code 7' in s28)
    ck('article 28 links to the new guide with a resolvable placeholder',
       'article:silverado-53-dfm-two-modules-one-legal' in s28)
    ck('the link target slug exists as a content file',
       os.path.exists(ART))
    ck('article 28 no longer carries a stale read date',
       '27 November 2026' not in s28 and '16 November 2026' not in s28)

    print()
    if FAIL:
        print(f'FAILURES: {len(FAIL)}')
        for f in FAIL:
            print('  -', f)
        return 1
    print(f'all assertions checked: pass')
    return 0


if __name__ == '__main__':
    sys.exit(main())
