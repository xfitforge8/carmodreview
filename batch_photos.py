"""Bulk-drive the photo sourcing for a list of articles.

The per-article steps are the same every time and each one is a place to make a
mistake, so they are a script rather than a sequence of shell calls:

  1. search Pexels for the article's subject,
  2. download previews of the best candidates,
  3. build one contact sheet to review.

What this deliberately does NOT do is choose the photograph or write the
caption. Both of those need a person to look at the frame, which is exactly the
step that failed on this site before (three captions describing photographs
nobody had opened). So the batch stops at "here is a labelled sheet".

Run: python3 batch_photos.py            # every slug in the queue
     python3 batch_photos.py --only a b
"""
import json
import os
import sys

import contact_sheet
import fetch_pexels

ROOT = os.path.dirname(os.path.abspath(__file__))

# slug -> Pexels search terms. The query is the component the article is about,
# not the article's argument: an article about a listing's metadata still needs
# a photograph of the part that listing sells, and a stock photo cannot
# illustrate a filter's arithmetic.
QUEUE = {
    'android-infotainment-global-eq':
        ['car audio system', 'car stereo speakers', 'car dashboard touchscreen'],
    'brand-filter-731-of-838':
        ['auto parts store shelf', 'car parts warehouse', 'shopping online laptop'],
    'charger-intake-reviews-pooled':
        ['car engine bay', 'air intake filter', 'performance car engine'],
    'civic-exhaust-dyno-comparison':
        ['car exhaust system', 'stainless steel exhaust', 'car exhaust tip',
         'honda civic rear'],
    'civic-si-zero60-every-generation':
        ['honda civic', 'honda civic si', 'sport compact car'],
    'coilovers-vs-leveling-kit-silverado':
        ['coilover suspension', 'car suspension strut', 'lifted truck suspension'],
    'corvette-afm-dfm-disabler-verdict':
        ['chevrolet corvette', 'corvette engine', 'obd2 diagnostic port'],
    'era-note-advertises-the-hybrid':
        ['auto parts warehouse', 'car parts shelves', 'engine parts'],
    'era-tabs-change-the-note-not-the-parts':
        ['auto parts catalog', 'car parts boxes', 'auto parts store counter'],
    'era-tabs-do-not-filter':
        ['auto parts website', 'car parts inventory', 'auto parts store'],
    'every-car-got-faster-slow-ones-did':
        ['sports car driving fast', 'car at drag strip', 'car speedometer'],
    'five-facets-sum-to-832':
        ['auto parts listing', 'car parts shelves', 'auto parts shop'],
    'front-air-dam-removal-mpg-test':
        ['truck front bumper', 'pickup truck highway', 'truck aerodynamics'],
    'gti-0-60-every-year-1981-2025':
        ['volkswagen golf gti', 'vw golf', 'hot hatch car'],
    'hitch-rattle-which-fix-silverado':
        ['trailer hitch', 'tow hitch receiver', 'pickup truck towing'],
    'intake-fitment-coverage-2019-2026':
        ['car air filter', 'engine air filter housing', 'auto parts catalog'],
    'loudness-filter-covers-838-six-have-none':
        ['exhaust system car', 'performance exhaust', 'muffler car'],
    'manual-vs-auto-zero60-identical-cars':
        ['manual gear shifter', 'car gearbox', 'dashboard gauges'],
    'material-filter-sums-to-836':
        ['stainless steel exhaust', 'exhaust pipe metal', 'exhaust system'],
    'one-badge-ten-seconds-apart':
        ['volkswagen golf', 'car badge emblem', 'hatchback car'],
    'rough-country-350-kits-review-pools':
        ['lifted pickup truck', 'truck suspension kit', 'off road truck'],
    'same-url-different-products':
        ['online shopping laptop', 'product page website', 'auto parts website'],
    'silverado-53-dfm-two-modules-one-legal':
        ['chevy silverado engine', 'v8 engine bay', 'obd2 scanner car'],
    'silverado-headers-finish-price-guide':
        ['exhaust headers', 'car exhaust manifold', 'engine bay exhaust'],
    'silverado-intake-500-plus-ceiling':
        ['air filter car', 'pickup truck engine bay', 'engine air intake pipe'],
    'silverado-shock-review-count-shared':
        ['shock absorber', 'car shock absorber suspension', 'off road shock'],
    'silverado-shock-spec-field-wrong':
        ['shock absorber', 'suspension damper', 'car suspension parts'],
    'tonneau-cover-fuel-savings-payback':
        ['tonneau cover truck bed', 'pickup truck bed cover', 'truck bed'],
    'towing-listings-two-spec-fields':
        ['towing trailer hitch', 'pickup towing trailer', 'trailer coupler'],
    # "dynamometer engine test" and "dynamometer" returned aircraft rigs, a
    # turboprop factory and lab benches: Pexels has almost no real dyno-cell
    # photography and its keyword index fills the gap with anything instrumented.
    # The part still has to be a truck in a workshop, so the queries name one.
    'truck-youtube-channels-what-they-measure':
        ['pickup truck workshop', 'mechanic truck engine', 'truck repair garage'],
    'year-is-half-the-question':
        ['auto parts store', 'car parts shelves', 'engine parts store'],
}

# Enough variety to choose from without downloading a whole search page. Twelve
# frames across two or three queries covers the candidates that are actually
# plausible; past that the sheet stops being readable in one look.
TAKE = 12


def main():
    only = None
    if '--only' in sys.argv:
        only = [x for x in sys.argv[sys.argv.index('--only') + 1].split(',') if x]
    todo = [s for s in QUEUE if (only is None or s in only)]
    for i, slug in enumerate(todo, 1):
        dst = os.path.join(fetch_pexels.STAGE, slug, 'candidates.json')
        if os.path.exists(dst):
            print(f'[{i}/{len(todo)}] {slug}: candidates cached')
            cand = json.load(open(dst, encoding='utf-8'))
        else:
            print(f'[{i}/{len(todo)}] {slug}: searching')
            fetch_pexels.cmd_search(slug, QUEUE[slug])
            cand = json.load(open(dst, encoding='utf-8'))
        prev = os.path.join(fetch_pexels.STAGE, slug, 'preview')
        need = [c['id'] for c in cand[:TAKE]
                if not os.path.exists(os.path.join(prev, f"{c['id']}.jpg"))]
        if need:
            print(f'    fetching {len(need)} previews')
            fetch_pexels.cmd_fetch(slug, need)
        try:
            contact_sheet.main(slug)
        except Exception as e:
            print(f'    sheet failed: {e}')
        print()
    return 0


if __name__ == '__main__':
    sys.exit(main())
