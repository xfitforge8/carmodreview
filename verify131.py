#!/usr/bin/env python3
"""Re-derive every figure in 131-ball-mount-load-ratings.md from the capture.

The capture is the only source. Nothing here trusts the article's own text:
each check parses `content/data/tow-mounts-2026-12-15.tsv` through
verify131_parser.py -- the same module the article's numbers came from -- then
asserts the printed phrase exists in the markdown.

The parser recognises five rating forms, and the article's headline depends on
all five being counted. Getting the set wrong produced three different answers
during drafting (126 unrated, 116 unrated, 93 unrated), so the classification
itself is asserted here on named cards rather than left implicit.

Run: python3 verify131.py
"""
import re
import statistics
import sys

import verify131_parser as P

TSV = 'content/data/tow-mounts-2026-12-15.tsv'
MD = 'content/articles/131-ball-mount-load-ratings.md'

CHECKS = [0]
FAILS = []


def check(ok, label, detail=None):
    CHECKS[0] += 1
    if not ok:
        FAILS.append('%s  %r' % (label, detail))


def main():
    rows = P.load(TSV)
    flat = re.sub(r'\s+', ' ', open(MD, encoding='utf-8').read())

    bm = [r for r in rows if P.is_bm(r)]
    wdh = [r for r in rows if P.WDH.search(r['line'] + ' ' + r['desc'])]
    other = [r for r in rows if r not in bm and r not in wdh]

    # --- totals -----------------------------------------------------------
    check(len(rows) == 262, 'unique SKUs is 262', len(rows))
    check(len(bm) == 154, 'ball mounts is 154', len(bm))
    check(len(wdh) == 27, 'weight distribution systems is 27', len(wdh))
    check(len(other) == 81, 'everything else is 81', len(other))
    check(len(bm) + len(wdh) + len(other) == 262, 'the three buckets sum to 262',
          (len(bm), len(wdh), len(other)))
    check(len(set(r['query'] for r in rows)) == 15, 'fifteen queries',
          len(set(r['query'] for r in rows)))

    # --- the five rating forms -------------------------------------------
    kinds = {r['sku']: P.kind(r) for r in bm}
    tally = {k: sum(1 for v in kinds.values() if v == k)
             for k in ('BOTH', 'GROSS', 'GTWR', 'BARE', 'NONE')}
    check(tally['BOTH'] == 40, '40 print both labels', tally)
    check(tally['GROSS'] == 10, '10 print a gross label only', tally)
    check(tally['GTWR'] == 6, '6 print a paren GTWR pair', tally)
    check(tally['BARE'] == 5, '5 print an unlabelled figure', tally)
    check(tally['NONE'] == 93, '93 print nothing', tally)
    check(sum(tally.values()) == 154, 'the five groups sum to 154', sum(tally.values()))
    check(round(100 * tally['NONE'] / 154) == 60, '60% print nothing',
          round(100 * tally['NONE'] / 154))
    check(round(100 * tally['BOTH'] / 154) == 26, '26% print both',
          round(100 * tally['BOTH'] / 154))
    check(round(100 * tally['GROSS'] / 154) == 6, '6% gross only', None)
    check(round(100 * tally['GTWR'] / 154) == 4, '4% GTWR', None)
    check(round(100 * tally['BARE'] / 154) == 3, '3% bare', None)
    rated = [r for r in bm if P.kind(r) != 'NONE']
    silent = [r for r in bm if P.kind(r) == 'NONE']
    check(len(rated) == 61, '61 publish some figure', len(rated))
    check(len(silent) == 93, '93 publish none', len(silent))

    # The classification, asserted on the cards that forced each form.
    for sku, want in (('GNY-GH-414', 'BOTH'),      # "1,500 lbs. Tongue Weight, 10,000 lbs. Gross Trailer"
                      ('GNY-GH-514', 'BOTH'),      # terse "Tongue Weight 2,000, Towing Capacity 16,000"
                      ('GNY-GH-2434X', 'BOTH'),    # "1.6K Tongue Weight,16K Towing Capacity"
                      ('GNY-GH-1224', 'BOTH'),     # bare "Tongue" and "Gross" labels
                      ('EOX-BXH10141', 'GROSS'),   # "10,000 lbs,Tow Weight"
                      ('EOX-BX88340', 'GROSS'),    # "10,000 LBS Tow Rating"
                      ('WGS-SWS6-2', 'GTWR'),      # "(8K/10K GTWR)"
                      ('WGS-AWS6-2', 'GTWR'),      # "(12.5K GTWR)" -- gross only
                      ('HSK-33108', 'BARE'),       # "14,000 lbs." with no label
                      ('EOX-BXH10171', 'BARE'),    # "10K RATED" with no label
                      ('CHT-45955', 'NONE'),       # the Rebellion XD
                      ('WGS-WS6-2', 'NONE')):      # "Tongue Weight Scale", no figure
        check(kinds.get(sku) == want, '%s classifies as %s' % (sku, want), kinds.get(sku))

    # --- brand concentration ---------------------------------------------
    both = [r for r in bm if P.kind(r) == 'BOTH']
    check(set(P.brand(r) for r in both) == {'GNY'},
          'every published tongue weight is Gen-Y', set(P.brand(r) for r in both))
    counts = {}
    for r in bm:
        counts[P.brand(r)] = counts.get(P.brand(r), 0) + 1
    for b, n in (('WGS', 51), ('GNY', 45), ('CHT', 43), ('EOX', 7), ('HSK', 3),
                 ('RMI', 2), ('ROU', 1), ('TVT', 1), ('BPH', 1)):
        check(counts.get(b) == n, '%s has %d ball mounts' % (b, n), counts.get(b))
    check(len(counts) == 9, 'nine brands in the ball-mount set', len(counts))
    check(sum(counts.values()) == 154, 'brand counts sum to 154', sum(counts.values()))

    def anyfigure(b):
        return sum(1 for r in bm if P.brand(r) == b and P.kind(r) != 'NONE')
    def tonguecount(b):
        return sum(1 for r in bm if P.brand(r) == b and P.kind(r) == 'BOTH')
    check(anyfigure('WGS') == 6, 'Weigh Safe prints a figure on 6', anyfigure('WGS'))
    check(tonguecount('WGS') == 0, 'Weigh Safe prints no labelled tongue weight', None)
    check(anyfigure('GNY') == 45, 'Gen-Y prints a figure on all 45', anyfigure('GNY'))
    check(tonguecount('GNY') == 40, 'Gen-Y prints a tongue weight on 40', tonguecount('GNY'))
    check(anyfigure('CHT') == 0, 'CURT prints no figure on 43', anyfigure('CHT'))
    check(anyfigure('EOX') == 7, 'EOX prints a figure on all 7', anyfigure('EOX'))
    check(anyfigure('HSK') == 3, 'Husky prints a figure on all 3', anyfigure('HSK'))
    check(sum(anyfigure(b) for b in counts) == 61, 'the printed column sums to 61', None)
    check(sum(tonguecount(b) for b in counts) == 40, 'the tongue column sums to 40', None)

    # --- Weigh Safe -------------------------------------------------------
    wgs = [r for r in bm if P.brand(r) == 'WGS']
    scale_rows = [r for r in wgs if re.search(r'scale', r['desc'], re.I)]
    check(len(scale_rows) == 18, '18 Weigh Safe listings say "Tongue Weight Scale"',
          len(scale_rows))
    with_figure = [r for r in scale_rows if P.POUNDS.search(r['desc']) or P.KSHORT.search(r['desc'])
                   or P.gtwr(r)]
    check(len(with_figure) == 0, 'no "Tongue Weight Scale" card carries a number',
          [r['sku'] for r in with_figure])

    # --- prices -----------------------------------------------------------
    priced = [(P.price(r), r) for r in bm if P.price(r)]
    check(len(priced) == 154, 'all 154 ball mounts publish a price', len(priced))
    vals = sorted(p for p, _ in priced)
    check(abs(vals[0] - 26.99) < 0.005, 'class minimum is $26.99', vals[0])
    check(abs(vals[-1] - 909.99) < 0.005, 'class maximum is $909.99', vals[-1])
    check(abs(statistics.median(vals) - 339.50) < 0.005, 'median is $339.50',
          statistics.median(vals))
    check(abs(sum(vals) - 50589.77) < 0.01, 'total is $50,589.77', round(sum(vals), 2))
    check(round(vals[-1] / vals[0]) == 34, 'spread is 34x', round(vals[-1] / vals[0]))
    check(len([r for r in bm if r['list'].strip()]) == 0, 'no ball mount was on sale', None)

    rp = [P.price(r) for r in rated]
    sp = [P.price(r) for r in silent]
    check(abs(statistics.median(rp) - 379.99) < 0.005, 'rated median is $379.99',
          statistics.median(rp))
    check(abs(statistics.median(sp) - 309.99) < 0.005, 'silent median is $309.99',
          statistics.median(sp))
    check(abs(min(rp) - 99.99) < 0.005 and abs(max(rp) - 909.99) < 0.005,
          'rated range is $99.99-$909.99', (min(rp), max(rp)))
    check(abs(min(sp) - 26.99) < 0.005 and abs(max(sp) - 690.99) < 0.005,
          'silent range is $26.99-$690.99', (min(sp), max(sp)))
    check(min(priced, key=lambda x: x[0])[1]['sku'] in ('CHT-45030', 'CHT-45050'),
          'the cheapest is a $26.99 CURT', min(priced, key=lambda x: x[0])[1]['sku'])

    cheapest_rated = min(rated, key=lambda r: P.price(r))
    check(cheapest_rated['sku'] == 'GNY-GH-102358',
          'cheapest rated is the Gen-Y Phantom', cheapest_rated['sku'])
    check(abs(P.price(cheapest_rated) - 99.99) < 0.005, 'the Phantom is $99.99',
          P.price(cheapest_rated))
    check(P.tw(cheapest_rated) == 500, 'the Phantom is 500 lbs TW', P.tw(cheapest_rated))
    check(P.gtw(cheapest_rated) == 5000, 'the Phantom is 5,000 lbs gross',
          P.gtw(cheapest_rated))

    dearest = sorted(bm, key=lambda r: -P.price(r))
    check([r['sku'] for r in dearest].index('CHT-45955') == 5,
          'the Rebellion XD is sixth-dearest', [r['sku'] for r in dearest[:7]])
    check(abs(P.price(dearest[5]) - 690.99) < 0.005, 'the Rebellion XD is $690.99',
          P.price(dearest[5]))
    check(P.kind(dearest[5]) == 'NONE', 'the Rebellion XD publishes nothing', None)

    mega = [r for r in bm if r['sku'] == 'GNY-GH-414']
    check(bool(mega), 'the Mega Duty example exists', None)
    if mega:
        check(P.tw(mega[0]) == 1500 and P.gtw(mega[0]) == 10000,
              'Mega Duty is 1,500 TW / 10,000 gross', (P.tw(mega[0]), P.gtw(mega[0])))
        check(abs(P.price(mega[0]) - 319.99) < 0.005, 'Mega Duty is $319.99',
              P.price(mega[0]))
    gh624 = [r for r in bm if r['sku'] == 'GNY-GH-624']
    check(bool(gh624) and P.tw(gh624[0]) == 3000 and P.gtw(gh624[0]) == 21000,
          'GH-624 is 3,000 / 21,000', gh624 and (P.tw(gh624[0]), P.gtw(gh624[0])))
    check(bool(gh624) and abs(P.price(gh624[0]) - 509.99) < 0.005,
          'GH-624 is $509.99', gh624 and P.price(gh624[0]))

    # --- weight distribution contrast ------------------------------------
    wboth = [r for r in wdh if P.kind(r) == 'BOTH']
    wany = [r for r in wdh if P.kind(r) != 'NONE']
    check(len(wboth) == 20, '20 WDH print both numbers', len(wboth))
    check(len(wany) == 26, '26 of 27 WDH print something', len(wany))
    check(round(100 * len(wany) / 27) == 96, '96% of WDH print a figure', None)
    ratios = sorted(round(P.gtw(r) / P.tw(r), 2) for r in wboth)
    check(ratios.count(10.0) == 17, 'seventeen WDH pairs are exactly 10:1', ratios)
    check(ratios.count(9.09) == 2, 'two pairs are 9.09', ratios)
    check(ratios.count(8.0) == 1, 'one pair is 8.00', ratios)
    check(len(ratios) == 20, 'twenty ratios', len(ratios))
    check(sum(1 for x in ratios if x not in (10.0, 9.09, 8.0)) == 0,
          'the three ratios are the only ones', ratios)
    cht_wdh = [r for r in wdh if P.brand(r) == 'CHT']
    check(len(cht_wdh) == 16, 'CURT has 16 WDH', len(cht_wdh))
    check(len([r for r in cht_wdh if P.kind(r) == 'BOTH']) == 14,
          'CURT prints both on 14 of its 16 WDH', None)
    gny1002 = [r for r in wboth if r['sku'] == 'GNY-GH-1002']
    check(bool(gny1002) and P.tw(gny1002[0]) == 1100 and P.gtw(gny1002[0]) == 10000,
          'GH-1002 is 1,100 / 10,000', gny1002 and (P.tw(gny1002[0]), P.gtw(gny1002[0])))
    cht17499 = [r for r in wboth if r['sku'] == 'CHT-17499']
    check(bool(cht17499) and P.tw(cht17499[0]) == 1000 and P.gtw(cht17499[0]) == 8000,
          '17499 is 1,000 / 8,000', cht17499 and (P.tw(cht17499[0]), P.gtw(cht17499[0])))
    cht17062 = [r for r in wboth if r['sku'] == 'CHT-17062']
    check(bool(cht17062) and P.tw(cht17062[0]) == 1000 and P.gtw(cht17062[0]) == 10000,
          '17062 is the 10:1 example', None)

    # --- ball-mount ratios -----------------------------------------------
    brat = [round(P.gtw(r) / P.tw(r), 2) for r in both]
    check(brat.count(8.0) == 15, 'fifteen ball mounts are 8:1', brat.count(8.0))
    check(brat.count(6.67) == 8, 'eight are 6.67:1', brat.count(6.67))
    check(brat.count(10.0) == 7, 'seven are 10:1', brat.count(10.0))
    check(brat.count(7.0) == 4, 'four are 7:1', brat.count(7.0))
    check(sum(1 for x in brat if 9.0 <= x <= 9.5) == 6, 'six sit between 9.09 and 9.41',
          sorted(set(brat)))

    # --- geometry is published -------------------------------------------
    check(len([r for r in bm if re.search(r'\d+(?:\.\d+)?\s*(?:in\.?|inch)', r['desc'], re.I)]) == 126,
          '126 publish some inch dimension', None)
    check(len([r for r in bm if re.search(r'2[ -]5/16', r['desc'], re.I)]) == 65,
          '65 name a 2-5/16 ball size', None)
    check(len([r for r in bm if re.search(r'2 ?1/2 in\.?\s*Square', r['desc'], re.I)]) == 25,
          '25 name a 2-1/2 in square shank', None)

    # --- copy -------------------------------------------------------------
    for phrase in ['262', '154', '93', '60%', '40%', '26%', '6%', '4%', '3%',
                   '376', '27', '81', '15', '61',
                   '$26.99', '$909.99', '$339.50', '34×', '$50,589.77',
                   '$379.99', '$309.99', '$99.99', '$690.99', '$319.99', '$509.99',
                   '500 lbs', '1,500 lbs', '10,000 lbs', '3,000', '21,000',
                   '17', '9.09', '8.00', 'eight are 6.67',
                   '51', '43', 'fourteen of their sixteen', '18 of the 51',
                   'Not one ball mount in the capture was on sale',
                   'sixth-dearest', 'all seven of its mounts']:
        check(phrase in flat, 'article prints %r' % phrase)

    # Claims that must NOT survive from earlier drafts of this article.
    for stale in ['126 publish', '126 of the 154', '116', '82%', '75%',
                  '419.99', '334.00', '$394.99',
                  'All fifteen rated', 'Two ball mounts out of 154',
                  'every ball mount publishes', 'the other eight brands',
                  'eleven of the thirteen', 'Eleven of thirteen']:
        check(stale not in flat, 'article does not print stale %r' % stale)

    if FAILS:
        print('FAIL %d of %d checks' % (len(FAILS), CHECKS[0]))
        for f in FAILS:
            print('  -', f)
        sys.exit(1)
    print('PASS -- %d checks, all figures re-derived from the capture' % CHECKS[0])


if __name__ == '__main__':
    main()
