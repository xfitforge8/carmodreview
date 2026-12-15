#!/usr/bin/env python3
"""Re-derive every figure in article 130 from the saved luxury-sedan capture.

Run: python3 verify130.py
"""
import csv
import json
import os
import re
import statistics
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, 'content', 'data')
ART = os.path.join(ROOT, 'content', 'articles', '130-luxury-sedans.md')
DATE = '2026-12-14'

FAILS = []
CHECKS = [0]


def check(ok, label, got=None):
    CHECKS[0] += 1
    if not ok:
        FAILS.append('%s (got %r)' % (label, got))


MODELS = ['3 series', 'a4', 'c-class', 'c class', 'is 250', 'is 350',
          'is-f', 'is f']
MOD = re.compile(r'\b(?:%s)\b' % '|'.join(re.escape(m) for m in MODELS), re.I)

# The article's four columns. Each card is assigned to exactly one, so the
# columns must sum to 42 -- a check the first draft failed, because the model
# word was being read from the headline only while the medians were computed
# from line + description.
GROUPS = [
    ('A4', r'\ba4\b'),
    ('C-Class', r'\bc[- ]class\b|\bc230\b|\bc250\b|\bc280\b|\bc300\b'
                r'|\bc320\b|\bc350\b|\bc43\b|\bc63\b'),
    ('3 Series', r'\b3 series\b|\b328i\b|\bm3\b'),
    ('IS', r'\bis f\b|\bis-f\b|\bis250\b|\bis 250\b|\bis350\b|\bis 350\b'),
]


def price(r):
    m = re.search(r'\$([\d,]+\.\d{2})', r.get('price') or '')
    return float(m.group(1).replace(',', '')) if m else None


def load(klass):
    tsv = os.path.join(DATA, '%s-%s.tsv' % (klass, DATE))
    raws = os.path.join(DATA, '%s-queries-%s.json' % (klass, DATE))
    rows = list(csv.DictReader(open(tsv, encoding='utf-8'), delimiter='|'))
    raw = json.load(open(raws, encoding='utf-8')) if os.path.exists(raws) else []
    return rows, raw


def main():
    art = open(ART, encoding='utf-8').read()
    flat = re.sub(r'\s+', ' ', art)

    rows_all, raw = load('luxury-sedan')
    fitted = [r for r in rows_all if MOD.search(r['line'] + ' ' + r['desc'])]
    import analyse_class as A

    check(len(rows_all) == 283, 'unique raw SKUs', len(rows_all))
    check(len(fitted) == 42, 'fitted subset', len(fitted))
    check(round(len(fitted) / len(rows_all) * 100) == 15, 'fit rate')
    check(len({r[9] for r in raw}) == 15, 'fifteen queries',
          len({r[9] for r in raw}))
    check(len(raw) == 300, '300 raw cards', len(raw))

    # --- the four columns --------------------------------------------------
    per = {}
    for name, pat in GROUPS:
        P = re.compile(pat, re.I)
        sub = [r for r in fitted
               if P.search(r['line'] + ' ' + r['desc'])]
        ps = [price(r) for r in sub]
        per[name] = (len(sub), min(ps), max(ps), statistics.median(ps))
    for name, n, med in [('A4', 25, 420.99), ('C-Class', 8, 91.99),
                         ('3 Series', 7, 253.99), ('IS', 2, 1530.99)]:
        check(per[name][0] == n, '%s count' % name, per[name][0])
        check(abs(per[name][3] - med) < 0.01, '%s median' % name,
              per[name][3])
    check(sum(per[n][0] for n, _ in GROUPS) == 42,
          'the four columns sum to 42',
          sum(per[n][0] for n, _ in GROUPS))
    check(round(per['A4'][0] / 42 * 100) == 60, 'A4 is 60% of the class',
          round(per['A4'][0] / 42 * 100))
    check(abs(per['A4'][1] - 3.99) < 0.01, 'A4 floor is the URO bushing',
          per['A4'][1])
    check(abs(per['A4'][2] - 2205.99) < 0.01, 'A4 ceiling', per['A4'][2])
    check(abs(per['C-Class'][2] - 320.99) < 0.01,
          'dearest C-Class item is $320.99', per['C-Class'][2])
    # The dearest C-Class item is an air spring, as the article says.
    csub = [r for r in fitted
            if re.search(dict(GROUPS)['C-Class'], r['line'] + ' ' + r['desc'],
                         re.I)]
    dearest_c = max(csub, key=lambda r: price(r))
    check('Air Springs' in dearest_c['line'],
          'the dearest C-Class part is an air spring', dearest_c['line'][:50])
    # No card is counted in two columns.
    multi = [r for r in fitted
             if sum(1 for _, p in GROUPS
                    if re.search(p, r['line'] + ' ' + r['desc'], re.I)) != 1]
    check(not multi, 'every card lands in exactly one column',
          [r['sku'] for r in multi])
    # The C-Class shelf shape the article describes.
    check(sum(1 for r in csub if A.kind(r) == 'springs') == 3,
          'three C-Class springs/air springs',
          sum(1 for r in csub if A.kind(r) == 'springs'))
    check(sum(1 for r in csub if A.kind(r) == 'arms') == 2,
          'two C-Class control arms', None)
    check(sum(1 for r in csub if 'WeatherTech' in r['line']) == 2,
          'two C-Class floor liners', None)
    check(sum(1 for r in csub if 'Inner Fenders' in r['line']) == 1,
          'one C-Class inner fender', None)
    # The IS has exactly two, both exhausts, both IS F.
    isub = [r for r in fitted
            if re.search(dict(GROUPS)['IS'], r['line'] + ' ' + r['desc'], re.I)]
    check(all(re.search(r'\bIS F\b', r['line']) for r in isub),
          'both IS parts are IS F', [r['line'][:40] for r in isub])
    check(all(A.kind(r) == 'exhaust' for r in isub),
          'both IS parts are exhausts', [A.kind(r) for r in isub])

    # --- the bare-name captures -------------------------------------------
    bare = load('luxury-sedan-bare')[1]
    ft = A._fit_table(bare, MODELS)
    check(ft['mercedes c class'] == (25, 25, 100), 'c class bare is 25/25',
          ft['mercedes c class'])
    check(ft['lexus is'] == (26, 13, 50), 'lexus is bare is 13/26',
          ft['lexus is'])
    check(ft['audi a4'] == (25, 0, 0), 'audi a4 bare is 0/25',
          ft['audi a4'])
    check(ft['bmw 3 series'] == (25, 0, 0), 'bmw 3 series bare is 0/25',
          ft['bmw 3 series'])
    # The HEL monopoly on the C-Class search.
    cb = [r for r in bare if r[9] == 'mercedes c class']
    r_b = [r for r in cb if MOD.search(r[1] + ' ' + r[2])]
    hel = [r for r in r_b if r[1].startswith('HEL Performance')]
    check(len(hel) == 22, '22 of the 25 are HEL brake hoses', len(hel))
    check(len({r[3] for r in cb}) == 3 or len({r[1].split()[0] for r in cb}) == 3,
          'three brands on that search',
          {r[1].split()[0] for r in cb})
    check(len([r for r in cb if 'DBA' in r[3]]) == 2, 'two DBA rotors', None)
    check(len([r for r in cb if 'Pillar Post' in r[1]]) == 1,
          'one pillar-post molding', None)
    # BMW's bare search: five cards contain "3/" or "Series" and none is a 3.
    bb = [r for r in bare if r[9] == 'bmw 3 series']
    check(all(re.search(r'\bSeries\b', r[1] + ' ' + r[2]) for r in bb),
          'all 25 BMW cards contain the word Series',
          [r[1][:40] for r in bb if not re.search(r'\bSeries\b', r[1])])
    check(sum(1 for r in bb if re.search(r'3/[0-9]', r[1] + ' ' + r[2])) == 9,
          'nine contain a fraction like 3/8',
          sum(1 for r in bb if re.search(r'3/[0-9]', r[1] + ' ' + r[2])))
    check(not any(re.search(r'\b3 series\b', r[1] + ' ' + r[2], re.I)
                  for r in bb), 'none names a 3 Series', None)
    m_cars = [r for r in bb if re.search(r'\bM[345]\b', r[1] + ' ' + r[2])]
    check(len(m_cars) == 2, 'two name an M car', [r[1][:40] for r in m_cars])
    check(not any(re.search(r'\baudi\b|\ba4\b', r[1] + ' ' + r[2], re.I)
                  for r in bare if r[9] == 'audi a4'),
          'no A4 bare card mentions Audi or A4', None)
    bn = sum(v[0] for v in ft.values())
    bh = sum(v[1] for v in ft.values())
    check(bn == 101, '101 bare cards', bn)
    check(round(bh / bn * 100) == 38, 'bare pooled fit is 38%',
          round(bh / bn * 100))

    # --- query fits --------------------------------------------------------
    qf = A._fit_table(raw, MODELS)
    for q, n, h in [('audi a4 lowering springs', 25, 14),
                    ('mercedes c class lowering springs', 25, 10),
                    ('bmw 3 series sway bar', 8, 4),
                    ('audi a4 cat-back exhaust', 4, 3),
                    ('audi a4 cold air intake', 4, 3),
                    ('audi a4 sway bar', 25, 3),
                    ('bmw 3 series lowering springs', 14, 2),
                    ('bmw 3 series brake rotors', 25, 2),
                    ('lexus is cat-back exhaust', 25, 2),
                    ('bmw 3 series cat-back exhaust', 25, 0),
                    ('bmw 3 series cold air intake', 25, 0),
                    ('lexus is cold air intake', 25, 0),
                    ('lexus is lowering springs', 20, 0),
                    ('mercedes c class cat-back exhaust', 25, 0),
                    ('mercedes c class cold air intake', 25, 0)]:
        check(qf[q] == (n, h, round(h / n * 100)),
              '"%s" is %d/%d' % (q, h, n), qf[q])
    zeros = [q for q, v in qf.items() if v[1] == 0]
    check(len(zeros) == 6, 'six queries return nothing that fits', zeros)
    check(sum(1 for q in zeros if qf[q][0] == 25) == 5,
          'five of the six returned a full 25 cards',
          [q for q in zeros if qf[q][0] == 25])
    wn = sum(v[0] for v in qf.values())
    wh = sum(v[1] for v in qf.values())
    check(round(wh / wn * 100) == 14, 'name+part pooled fit is 14%',
          round(wh / wn * 100))
    check(round(bh / bn * 100) > round(wh / wn * 100),
          'here the bare name beats the qualified query',
          (round(bh / bn * 100), round(wh / wn * 100)))
    # The two short A4 queries.
    check(qf['audi a4 cat-back exhaust'][0] == 4 and
          qf['audi a4 cold air intake'][0] == 4,
          'the two short A4 queries are four cards each', None)

    # --- categories --------------------------------------------------------
    cats = {}
    for r in fitted:
        cats[A.kind(r)] = cats.get(A.kind(r), 0) + 1
    for name, want in [('springs', 10), ('swaybars', 8), ('coilovers', 6),
                       ('exhaust', 5), ('other', 4), ('arms', 2),
                       ('intake-repair', 2), ('brakes', 2), ('struts', 1),
                       ('drivetrain', 1), ('intake', 1)]:
        check(cats.get(name, 0) == want, '%s category' % name,
              cats.get(name, 0))
    check(sum(cats.values()) == 42, 'categories sum to 42',
          sum(cats.values()))
    # No tune row: "(Tuner Fitment)" on an H&R coilover is not an ECU product.
    check(cats.get('tune', 0) == 0, 'no tune rows', cats.get('tune', 0))
    tuner = [r for r in fitted
             if re.search(r'tuner', r['line'] + ' ' + r['desc'], re.I)]
    check([r['sku'] for r in tuner] == ['HNR-29019-1'],
          'the one "tuner" card is the H&R coilover', [r['sku'] for r in tuner])
    check(A.kind(tuner[0]) == 'coilovers',
          '"Tuner Fitment" is filed as a coilover', A.kind(tuner[0]))
    susp = sum(cats.get(k, 0)
               for k in ('springs', 'swaybars', 'coilovers', 'arms', 'struts'))
    check(susp == 27, '27 suspension parts', susp)
    check(round(susp / 42 * 100) == 64, 'suspension is 64% of the class',
          round(susp / 42 * 100))
    # Exactly one real intake in the class.
    real = [r for r in fitted if A.kind(r) == 'intake']
    check(len(real) == 1, 'exactly one cold-air intake', len(real))
    check(real[0]['sku'] == 'AFE-54-76402', 'it is the aFe Momentum GT',
          real[0]['sku'])
    check(abs(price(real[0]) - 420.99) < 0.01, 'it costs $420.99',
          price(real[0]))
    check('2009-2016 A4' in real[0]['line'], 'it fits the A4', real[0]['line'])
    tubes = [r for r in fitted if A.kind(r) == 'intake-repair']
    check(sorted(price(r) for r in tubes) == [22.99, 159.99],
          'the two stock tubes are $22.99 and $159.99',
          sorted(price(r) for r in tubes))

    # --- sway bars ---------------------------------------------------------
    sway = [r for r in fitted if A.kind(r) == 'swaybars']
    check(len(sway) == 8, 'eight sway bar items', len(sway))
    bars = [r for r in sway
            if not re.search(r'end link|bushing', r['line'] + ' ' + r['desc'],
                             re.I)]
    check(len(bars) == 4, 'four are bars', [r['sku'] for r in bars])
    rest = [r for r in sway if r not in bars]
    check(len(rest) == 4, 'four are links or bushings', len(rest))
    check({r['sku'] for r in bars} == {'HNR-72056', 'HNR-71361',
                                       'NLT-REV003-0148', 'NLT-REV003-0152'},
          'the four bar SKUs', {r['sku'] for r in bars})
    check(abs(price([r for r in bars if r['sku'] == 'HNR-72056'][0])
              - 913.99) < 0.01, 'dearest bar $913.99', None)
    check(abs(price([r for r in bars if r['sku'] == 'HNR-71361'][0])
              - 404.99) < 0.01, 'second bar $404.99', None)
    uro = [r for r in sway if r['sku'] == 'URO-002943']
    check(len(uro) == 1 and abs(price(uro[0]) - 3.99) < 0.01,
          'the URO bushing is $3.99', uro[0] if uro else None)
    check('Bushings' in uro[0]['line'], 'and it is a bushing', uro[0]['line'])
    check(abs(min(price(r) for r in fitted) - 3.99) < 0.01,
          'it is the cheapest part in the class', None)
    # The M3 bar names a car that was not searched.
    m3 = [r for r in bars if r['sku'] == 'NLT-REV003-0152']
    check(len(m3) == 1 and 'M3' in m3[0]['line'],
          'Nolathane REV003.0152 is an M3 bar', m3[0]['line'] if m3 else None)
    check(not any(re.search(r'\bm3\b', m, re.I) for m in MODELS),
          'M3 is not in the class model list', MODELS)

    # --- prices ------------------------------------------------------------
    ps = [price(r) for r in fitted]
    check(all(ps), 'every fitted row has a price',
          sum(1 for p in ps if not p))
    check(abs(min(ps) - 3.99) < 0.01, 'class min', min(ps))
    check(abs(max(ps) - 2205.99) < 0.01, 'class max', max(ps))
    check(abs(statistics.median(ps) - 373.99) < 0.01, 'class median',
          statistics.median(ps))
    check(round(max(ps) / min(ps)) == 553, '553x spread',
          round(max(ps) / min(ps)))
    check(abs(sum(ps) - 29066.50) < 0.01, 'class total $29,066.50', sum(ps))
    check(sum(1 for r in fitted if '(Save' in (r['price'] or '')) == 0,
          'not one card is on sale', None)

    top = sorted(fitted, key=lambda r: -price(r))[:10]
    tk = [A.kind(r) for r in top]
    check(tk.count('coilovers') == 6, 'six of the top ten are coilovers',
          tk.count('coilovers'))
    check(tk.count('exhaust') == 3, 'three are exhaust', tk.count('exhaust'))
    check(abs(sum(price(r) for r in top[:5]) - 10024.95) < 0.01,
          'top five total $10,024.95', sum(price(r) for r in top[:5]))
    check(round(sum(price(r) for r in top[:5]) / sum(ps) * 100) == 34,
          'top five is 34% of spend',
          round(sum(price(r) for r in top[:5]) / sum(ps) * 100))
    check(abs(price(top[0]) - 2205.99) < 0.01, 'dearest is $2,205.99',
          price(top[0]))
    check(A.kind(top[0]) == 'coilovers', 'dearest is a coilover kit',
          A.kind(top[0]))
    check(abs(price(top[1]) - 2199.99) < 0.01, 'second is the Bilstein',
          price(top[1]))
    hr = [r for r in fitted if r['line'].startswith('H&R')]
    check(len(hr) == 12, 'twelve H&R parts', len(hr))
    check(abs(sum(price(r) for r in hr) - 11361.88) < 0.01,
          'H&R spend $11,361.88', sum(price(r) for r in hr))
    check(round(sum(price(r) for r in hr) / sum(ps) * 100) == 39,
          'H&R is 39% of spend',
          round(sum(price(r) for r in hr) / sum(ps) * 100))

    # --- cross-class table -------------------------------------------------
    for k, want in [('two-door', 68), ('hot-hatch', 67), ('sports-car', 65),
                    ('family-sedan', 51)]:
        r_all, _ = load(k)
        M = re.compile(r'\b(?:%s)\b' % '|'.join(
            re.escape(m) for m in A.CLASSES[k]), re.I)
        sub = [r for r in r_all if M.search(r['line'] + ' ' + r['desc'])]
        check(round(len(sub) / len(r_all) * 100) == want, '%s fit rate' % k,
              round(len(sub) / len(r_all) * 100))
        check(len(sub) / len(r_all) > 0.42, '%s is denser than luxury' % k, None)
    # The other classes all had sale cards; luxury had none.
    r_all, _ = load('two-door')
    check(sum(1 for r in r_all if '(Save' in (r['price'] or '')) > 0,
          'the two-door capture does have sale cards', None)

    # --- copy --------------------------------------------------------------
    for phrase in ['283', '42', '15%', '25', '8', '7', '2', '60%',
                   '$3.99', '$2,205.99', '$373.99', '553×', '$29,067',
                   '$11,362', '39%', '34%', 'Twenty-seven of the forty-two',
                   '$420.99', '25 (100%)', '13 (50%)', '22 of the 25',
                   '38%', '14%', '$913.99', 'Six of the top ten',
                   'Twenty-seven of the forty-two', '64% — are suspension',
                   'Four of the eight are bars', 'All 25 of them contain',
                   'Twenty-five of the forty-two', '60% of the entire class']:
        check(phrase in flat, 'article prints %s' % phrase)
    for stale in ['Thirty of the forty-two', '71% of the entire class',
                  'The C-Class\'s seven parts', 'Twenty-four of the forty-two',
                  'Sixeen of fifteen', 'Five of the top ten are coilover',
                  'Three of the eight are bars', 'Twenty-seven of the forty-two are suspension']:
        check(stale not in flat, 'article drops stale figure %r' % stale)

    if FAILS:
        print('FAIL %d of %d checks' % (len(FAILS), CHECKS[0]))
        for f in FAILS:
            print('  -', f)
        sys.exit(1)
    print('PASS -- %d checks, all figures re-derived from the capture'
          % CHECKS[0])


if __name__ == '__main__':
    main()
