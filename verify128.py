#!/usr/bin/env python3
"""Re-derive every figure in article 128 from the saved sports-car capture.

Run: python3 verify128.py
"""
import csv
import json
import os
import re
import statistics
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, 'content', 'data')
ART = os.path.join(ROOT, 'content', 'articles', '128-super-sports-cars.md')
DATE = '2026-12-14'

FAILS = []
CHECKS = [0]


def check(ok, label, got=None):
    CHECKS[0] += 1
    if not ok:
        FAILS.append('%s (got %r)' % (label, got))


def price(r):
    m = re.search(r'\$([\d,]+\.\d{2})', r.get('price') or '')
    return float(m.group(1).replace(',', '')) if m else None


MODELS = ['corvette', 'miata', '911', 'supra', '370z']
MOD = re.compile(r'\b(?:%s)\b' % '|'.join(MODELS), re.I)
YR = re.compile(r'\b(19[5-9]\d|20[0-3]\d)\b')
BUSHING = re.compile(r'bushing|end link|bracket', re.I)


def last_year(r):
    """Last year in the "for ..." fitment clause only.

    Scanning the whole line would read part numbers as years; the two-door
    survey hit exactly that with UMI MPNs 2061/2061R/2061F.
    """
    m = re.search(r'\bfor\b(.+?)(?:\s+-\s+\S+)?$', r['line'])
    ys = [int(x) for x in YR.findall(m.group(1) if m else '')]
    return max(ys) if ys else None


def load(klass):
    tsv = os.path.join(DATA, '%s-%s.tsv' % (klass, DATE))
    raws = os.path.join(DATA, '%s-queries-%s.json' % (klass, DATE))
    rows = list(csv.DictReader(open(tsv, encoding='utf-8'), delimiter='|'))
    raw = json.load(open(raws, encoding='utf-8')) if os.path.exists(raws) else []
    return rows, raw


def fit_table(raw, models):
    M = re.compile(r'\b(?:%s)\b' % '|'.join(re.escape(m) for m in models), re.I)
    out = {}
    for r in raw:
        d = out.setdefault(r[9], [0, 0])
        d[0] += 1
        if M.search(r[1] + ' ' + r[2]):
            d[1] += 1
    return out


def main():
    art = open(ART, encoding='utf-8').read()
    flat = re.sub(r'\s+', ' ', art)

    rows_all, raw = load('sports-car')
    fitted = [r for r in rows_all if MOD.search(r['line'] + ' ' + r['desc'])]

    check(len(rows_all) == 216, 'unique raw SKUs', len(rows_all))
    check(len(fitted) == 140, 'fitted subset', len(fitted))
    check(round(len(fitted) / len(rows_all) * 100) == 65, 'fit rate')
    check(len({r[9] for r in raw}) == 17, 'seventeen queries',
          len({r[9] for r in raw}))

    # --- per model ---------------------------------------------------------
    per = {}
    for m in MODELS:
        sub = [r for r in fitted
               if re.search(r'\b' + m + r'\b', r['line'] + ' ' + r['desc'], re.I)]
        ps = [price(r) for r in sub if price(r)]
        per[m] = (len(sub), min(ps), max(ps), statistics.median(ps))
    for m, n in [('corvette', 64), ('miata', 28), ('911', 27), ('370z', 16),
                 ('supra', 5)]:
        check(per[m][0] == n, '%s count' % m, per[m][0])
    check(abs(per['corvette'][3] - 489.99) < 0.01, 'corvette median',
          per['corvette'][3])
    check(abs(per['miata'][3] - 109.99) < 0.01, 'miata median',
          per['miata'][3])
    check(abs(per['911'][3] - 560.99) < 0.01, '911 median', per['911'][3])
    check(abs(per['370z'][3] - 523.49) < 0.01, '370z median', per['370z'][3])
    check(abs(per['supra'][3] - 2499.99) < 0.01, 'supra median',
          per['supra'][3])
    check(abs(per['miata'][1] - 7.99) < 0.01, 'miata floor', per['miata'][1])
    check(abs(per['911'][2] - 5999.99) < 0.01, '911 ceiling', per['911'][2])
    # "13x gap" between Corvette and Supra
    check(round(per['corvette'][0] / per['supra'][0]) == 13, '13x gap',
          round(per['corvette'][0] / per['supra'][0]))

    # --- categories and the sway bar split ---------------------------------
    import analyse_class as A
    cats = {}
    for r in fitted:
        cats[A.kind(r)] = cats.get(A.kind(r), 0) + 1
    # These moved once the classifier was corrected: a `spring` test ran before
    # `coilover`, so H&R "Spring - Coilover Kits" and two QA1 coilover systems
    # were being counted as springs; and three intake kit phrasings ("Cold Air
    # Kits", "Performance Air Intakes", "Air Intake Systems") were not matched.
    for name, want in [('swaybars', 40), ('exhaust', 36), ('springs', 28),
                       ('intake', 21), ('coilovers', 6), ('engine-repair', 4),
                       ('intake-repair', 3), ('other', 2)]:
        check(cats.get(name, 0) == want, '%s category' % name,
              cats.get(name, 0))
    check(sum(cats.values()) == 140, 'categories sum to 140',
          sum(cats.values()))

    sway = [r for r in fitted if A.kind(r) == 'swaybars']
    bush = [r for r in sway if BUSHING.search(r['line'] + ' ' + r['desc'])]
    bars = [r for r in sway if not BUSHING.search(r['line'] + ' ' + r['desc'])]
    check(len(bush) == 29, '29 bushing/link rows', len(bush))
    check(len(bars) == 11, '11 actual sway bars', len(bars))
    check(all(r['line'].startswith('H&R') for r in bars),
          'every real bar is H&R',
          [r['sku'] for r in bars if not r['line'].startswith('H&R')])
    bp = [price(r) for r in bush]
    check(abs(min(bp) - 7.99) < 0.01, 'bushing floor', min(bp))
    check(abs(max(bp) - 264.68) < 0.01, 'bushing ceiling', max(bp))
    check(abs(statistics.median(bp) - 20.99) < 0.01, 'bushing median',
          statistics.median(bp))
    rp = [price(r) for r in bars]
    check(abs(min(rp) - 296.99) < 0.01, 'bar floor', min(rp))
    check(abs(max(rp) - 844.99) < 0.01, 'bar ceiling', max(rp))

    for m, total, nbars in [('miata', 20, 4), ('911', 7, 7),
                            ('corvette', 10, 0), ('370z', 3, 0),
                            ('supra', 0, 0)]:
        sub = [r for r in sway
               if re.search(r'\b' + m + r'\b', r['line'] + ' ' + r['desc'], re.I)]
        check(len(sub) == total, '%s sway bar items' % m, len(sub))
        got = len([r for r in sub
                   if not BUSHING.search(r['line'] + ' ' + r['desc'])])
        check(got == nbars, '%s actual bars' % m, got)

    # --- the coolant sensor ------------------------------------------------
    both = [r for r in raw if r[9] in ('miata cold air intake',
                                       'supra cold air intake')]
    check(len(both) == 2, 'two cards across the two intake queries', len(both))
    check(all(r[1].startswith('Beck/Arnley Engine Coolant') for r in both),
          'both are the coolant sensor', [r[1][:40] for r in both])
    check(both[0][3] == both[1][3], 'same SKU on both cards',
          (both[0][3], both[1][3]))
    check(both[0][3] == 'BCK-158-0134', 'SKU is BCK-158-0134', both[0][3])
    # The article's specific claim: the URLs tag the same part to Mazda and Toyota.
    mi = [r for r in both if r[9].startswith('miata')][0]
    su = [r for r in both if r[9].startswith('supra')][0]
    check('make:mazda__model:miata' in mi[0], 'miata card is vehicle-tagged',
          mi[0][-60:])
    check('make:toyota__model:supra' in su[0], 'supra card is vehicle-tagged',
          su[0][-60:])

    # --- other tiny queries ------------------------------------------------
    for q, n, h in [('porsche 911 cat-back exhaust', 2, 2),
                    ('370z cat-back exhaust', 2, 2),
                    ('supra cat-back exhaust', 3, 3),
                    ('miata cat-back exhaust', 5, 5)]:
        ft = fit_table(raw, MODELS)
        check(ft[q] == [n, h], '"%s" is %d/%d' % (q, h, n), ft[q])

    # --- query fits --------------------------------------------------------
    wp = fit_table(raw, MODELS)
    for q, n, h in [('porsche 911 lowering springs', 25, 25),
                    ('corvette cat-back exhaust', 25, 25),
                    ('nissan 370z lowering springs', 6, 5),
                    ('corvette cold air intake', 25, 18),
                    ('miata lowering springs', 10, 7),
                    ('370z cold air intake', 9, 6),
                    ('miata sway bar', 25, 16),
                    ('corvette lowering springs', 25, 11),
                    ('corvette sway bar', 25, 10),
                    ('370z sway bar', 25, 3)]:
        check(wp[q] == [n, h], '"%s" is %d/%d' % (q, h, n), wp[q])

    bare_raw = load('sports-car-bare')[1]
    bare = fit_table(bare_raw, MODELS)
    for q, want in [('chevy corvette', 1), ('mazda miata', 0),
                    ('nissan 370z', 0), ('porsche 911', 0), ('toyota supra', 0)]:
        check(bare[q][1] == want, 'bare "%s" fits %d' % (q, want), bare[q][1])
    bn = sum(v[0] for v in bare.values())
    bh = sum(v[1] for v in bare.values())
    check(round(bh / bn * 100) == 1, 'bare-name pooled fit is 1%',
          round(bh / bn * 100))
    wn = sum(v[0] for v in wp.values())
    wh = sum(v[1] for v in wp.values())
    check(round(wh / wn * 100) == 64, 'name+part pooled fit is 64%',
          round(wh / wn * 100))

    # --- prices ------------------------------------------------------------
    ps = [price(r) for r in fitted]
    check(all(ps), 'every fitted row has a price', sum(1 for p in ps if not p))
    check(abs(min(ps) - 7.99) < 0.01, 'class min', min(ps))
    check(abs(max(ps) - 5999.99) < 0.01, 'class max', max(ps))
    check(abs(statistics.median(ps) - 468.99) < 0.01, 'class median',
          statistics.median(ps))
    check(round(max(ps) / min(ps)) == 751, '751x spread',
          round(max(ps) / min(ps)))

    top = sorted(fitted, key=lambda r: -price(r))[:10]
    EXSYS = re.compile(r'exhaust|cat-back', re.I)
    check(all(EXSYS.search(r['line'] + ' ' + r['desc']) for r in top),
          'all ten dearest are exhaust',
          [r['sku'] for r in top if not EXSYS.search(r['line'])])
    vet = [r for r in top if 'CORVETTE' in r['line'].upper()]
    check(len(vet) == 7, 'seven of the top ten are Corvette', len(vet))
    check(abs(price(top[0]) - 5999.99) < 0.01, 'dearest is the Valvetronic',
          price(top[0]))

    # --- classic split -----------------------------------------------------
    classic = [r for r in fitted if last_year(r) and last_year(r) < 2005]
    check(len(classic) == 53, '53 classic parts', len(classic))
    check(round(len(classic) / 140 * 100) == 38, '38% classic',
          round(len(classic) / 140 * 100))
    for m, want in [('corvette', 30), ('miata', 11), ('911', 10),
                    ('supra', 2), ('370z', 0)]:
        sub = [r for r in fitted
               if re.search(r'\b' + m + r'\b', r['line'] + ' ' + r['desc'], re.I)
               and last_year(r) and last_year(r) < 2005]
        check(len(sub) == want, '%s classic count' % m, len(sub))
    allyrs = [last_year(r) for r in fitted if last_year(r)]
    check(max(allyrs) <= 2027, 'no listing claims a year past 2027',
          max(allyrs))

    # Coilovers must be tested before springs, or a kit named "Spring -
    # Coilover" lands in the wrong column.
    co = [r for r in fitted if A.kind(r) == 'coilovers']
    check(all(re.search(r'coilover', r['line'] + ' ' + r['desc'], re.I)
              for r in co), 'every coilover row says coilover',
          [r['sku'] for r in co
           if not re.search(r'coilover', r['line'] + ' ' + r['desc'], re.I)])
    check(not any(A.kind(r) == 'springs'
                  and re.search(r'coilover', r['line'] + ' ' + r['desc'], re.I)
                  for r in fitted),
          'no coilover is filed as a spring',
          [r['sku'] for r in fitted if A.kind(r) == 'springs'
           and re.search(r'coilover', r['line'] + ' ' + r['desc'], re.I)])

    # --- lowering springs --------------------------------------------------
    LOW = re.compile(r'lowering|sport (spring|suspension)|pro-kit|sportline',
                     re.I)
    for m, want in [('911', 17), ('corvette', 6), ('miata', 2),
                    ('370z', 2), ('supra', 0)]:
        sub = [r for r in fitted
               if re.search(r'\b' + m + r'\b', r['line'] + ' ' + r['desc'], re.I)
               and LOW.search(r['line'] + ' ' + r['desc'])]
        check(len(sub) == want, '%s lowering spring rows' % m, len(sub))
    # The article singles out the 911 as the only full shelf: 25 of 25 fit.
    check(wp['porsche 911 lowering springs'] == [25, 25],
          '911 lowering springs is a perfect shelf',
          wp['porsche 911 lowering springs'])
    # "every one is H&R"
    nine = [r for r in fitted
            if re.search(r'\b911\b', r['line'] + ' ' + r['desc'], re.I)
            and LOW.search(r['line'] + ' ' + r['desc'])]
    check(all(r['line'].startswith('H&R') for r in nine),
          'every 911 lowering spring is H&R',
          [r['sku'] for r in nine if not r['line'].startswith('H&R')])
    # The Supra's five parts, as the article describes them.
    sup = [r for r in fitted
           if re.search(r'\bsupra\b', r['line'] + ' ' + r['desc'], re.I)]
    check(len([r for r in sup if re.search(r'exhaust', r['line'], re.I)]) == 3,
          'three Supra exhausts', None)
    check(len([r for r in sup if 'Rebuilders Valves' in r['line']]) == 1,
          'one Supra valve', None)
    check(len([r for r in sup if 'Spring' in r['line']]) == 1,
          'one Supra spring set', None)

    # --- cross-class table -------------------------------------------------
    for k, want in [('two-door', 68), ('hot-hatch', 67), ('family-sedan', 51),
                    ('luxury-sedan', 15)]:
        r_all, _ = load(k)
        MODS = {'two-door': ['civic', 'mustang', 'camaro', 'challenger', 'brz',
                             'gt86', 'genesis'],
                'hot-hatch': ['gti', 'fiesta', 'focus', 'civic', 'veloster',
                              'wrx'],
                'family-sedan': ['accord', 'camry', 'altima', 'fusion',
                                 'malibu', 'sonata'],
                'luxury-sedan': ['3 series', 'a4', 'c-class', 'c class',
                                 'is 250', 'is 350', 'is-f', 'is f']}[k]
        M = re.compile(r'\b(?:%s)\b' % '|'.join(re.escape(m) for m in MODS),
                       re.I)
        n = len([r for r in r_all if M.search(r['line'] + ' ' + r['desc'])])
        check(round(n / len(r_all) * 100) == want, '%s fit rate' % k,
              round(n / len(r_all) * 100))

    # --- copy --------------------------------------------------------------
    for phrase in ['140', '216', '65%', '64', '28', '27', '16', '5',
                   '40 of 140', 'Twenty-nine of the forty', '11', '$20.99', '$296.99',
                   '$844.99', '$468.99', '$5,999.99', '751×', '38%',
                   'seven of the ten', '13×']:
        check(phrase in flat, 'article prints %s' % phrase)
    for stale in ['eight of the ten fit', '8 of the 10 dearest']:
        check(stale not in flat, 'article drops stale figure %s' % stale)

    if FAILS:
        print('FAIL %d of %d checks' % (len(FAILS), CHECKS[0]))
        for f in FAILS:
            print('  -', f)
        sys.exit(1)
    print('PASS -- %d checks, all figures re-derived from the capture'
          % CHECKS[0])


if __name__ == '__main__':
    main()
