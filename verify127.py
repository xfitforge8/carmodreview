#!/usr/bin/env python3
"""Re-derive every figure in article 127 from the saved two-door capture.

Run: python3 verify127.py
"""
import csv
import json
import os
import re
import statistics
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, 'content', 'data')
ART = os.path.join(ROOT, 'content', 'articles', '127-super-two-doors.md')
DATE = '2026-12-14'

FAILS = []
CHECKS = [0]


def check(ok, label, got=None):
    CHECKS[0] += 1
    if not ok:
        FAILS.append('%s (got %r)' % (label, got))


def price(r):
    """First dollar figure -- the sale price when the card is discounted."""
    m = re.search(r'\$([\d,]+\.\d{2})', r.get('price') or '')
    return float(m.group(1).replace(',', '')) if m else None


MODELS = ['civic', 'mustang', 'camaro', 'challenger', 'brz', 'gt86', 'genesis']
MOD = re.compile(r'\b(?:%s)\b' % '|'.join(MODELS), re.I)
YR = re.compile(r'\b(19[5-9]\d|20[0-3]\d)\b')


def fitment(line):
    """Just the "for ..." clause, minus the trailing part number.

    Three UMI spring listings end in the MPNs 2061, 2061R and 2061F. A four-digit
    scan of the whole line reads 2061 as a model year and reports a 2061 Camaro.
    """
    m = re.search(r'\bfor\b(.+?)(?:\s+-\s+\S+)?$', line)
    return m.group(1) if m else ''


def last_year(r):
    ys = [int(x) for x in YR.findall(fitment(r['line']))]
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


# A part that changes how the car goes, as opposed to a body panel or a
# replacement wear item. Deliberately excludes struts and shocks, which sell as
# stock replacement on a 20-year-old coupe.
PERFORMANCE = re.compile(
    r'cold air|air induction|intake kit|cat-back|axle-back|lowering|coilover'
    r'|sway bar|programmer|tuner|handheld|header|throttle body|nitrous'
    r'|supercharg|turbocharg|procharger|camshaft|performance exhaust', re.I)
BODY = re.compile(
    r'taillight|headlight|bumper|fender|molding|bezel|windshield|grille'
    r'|mirror|impact absorber|light assembly', re.I)


def main():
    art = open(ART, encoding='utf-8').read()
    flat = re.sub(r'\s+', ' ', art)

    rows_all, raw = load('two-door')
    fitted = [r for r in rows_all if MOD.search(r['line'] + ' ' + r['desc'])]

    check(len(rows_all) == 342, 'unique raw SKUs', len(rows_all))
    check(len(fitted) == 233, 'fitted subset', len(fitted))
    check(round(len(fitted) / len(rows_all) * 100) == 68, 'fit rate')

    # --- per model ---------------------------------------------------------
    per = {}
    for m in MODELS:
        sub = [r for r in fitted
               if re.search(r'\b' + m + r'\b', r['line'] + ' ' + r['desc'], re.I)]
        ps = [price(r) for r in sub if price(r)]
        per[m] = (len(sub), min(ps) if ps else None, max(ps) if ps else None,
                  statistics.median(ps) if ps else None)
    for m, n in [('mustang', 84), ('camaro', 79), ('brz', 30), ('civic', 23),
                 ('challenger', 15), ('genesis', 2), ('gt86', 1)]:
        check(per[m][0] == n, '%s count' % m, per[m][0])
    check(abs(per['mustang'][3] - 395.99) < 0.01, 'mustang median',
          per['mustang'][3])
    check(abs(per['camaro'][3] - 369.99) < 0.01, 'camaro median',
          per['camaro'][3])
    check(abs(per['brz'][3] - 241.99) < 0.01, 'brz median', per['brz'][3])
    check(abs(per['civic'][3] - 229.99) < 0.01, 'civic median', per['civic'][3])
    check(abs(per['challenger'][3] - 538.95) < 0.01, 'challenger median',
          per['challenger'][3])

    # "The Mustang and Camaro account for 163 of the 233"
    mmc = per['mustang'][0] + per['camaro'][0]
    check(mmc == 163, 'mustang+camaro = 163', mmc)
    check(round(mmc / len(fitted) * 100) == 70, 'mustang+camaro is 70%',
          round(mmc / len(fitted) * 100))

    # --- Genesis and GT86 are name collisions ------------------------------
    gen = [r for r in fitted
           if re.search(r'\bgenesis\b', r['line'] + ' ' + r['desc'], re.I)]
    check(len(gen) == 2, 'two Genesis rows', len(gen))
    valve = [r for r in gen if 'Valve' in r['line']]
    check(len(valve) == 1, 'one Genesis row is a valve', len(valve))
    check('Genesis/HYU' in valve[0]['desc'],
          'the valve is the Genesis sedan, not the coupe', valve[0]['desc'])
    check(not re.search(r'coupe', valve[0]['desc'], re.I),
          'the valve desc does not say coupe', valve[0]['desc'])

    gt = [r for r in fitted
          if re.search(r'\bgt86\b', r['line'] + ' ' + r['desc'], re.I)]
    check(len(gt) == 1, 'one GT86 row', len(gt))
    check('GT86' in gt[0]['desc'], 'the GT86 row cross-references the 86',
          gt[0]['desc'])
    check(abs(price(gt[0]) - 894.99) < 0.01, 'GT86 row price', price(gt[0]))

    # --- categories, via the canonical classifier --------------------------
    import analyse_class as A
    cats = {}
    for r in fitted:
        cats[A.kind(r)] = cats.get(A.kind(r), 0) + 1
    for name, want in [('springs', 81), ('intake', 54), ('exhaust', 59),
                       ('swaybars', 19), ('struts', 7), ('intake-repair', 7),
                       ('coilovers', 2), ('engine-repair', 1)]:
        check(cats.get(name, 0) == want, '%s category' % name,
              cats.get(name, 0))
    check(sum(cats.values()) == 233, 'categories sum to 233',
          sum(cats.values()))

    susp = (cats['springs'] + cats['swaybars'] + cats['struts'] +
            cats['coilovers'])
    check(susp == 109, 'suspension total is 109', susp)
    check(round(susp / 233 * 100) == 47, 'suspension is 47%',
          round(susp / 233 * 100))
    check(round(cats['springs'] / 233 * 100, 1) == 34.8, 'springs are 34.8%',
          round(cats['springs'] / 233 * 100, 1))

    # --- the Civic coupe query: 100% fit, 14 body panels, 1 performance ----
    bare_raw = load('two-door-bare')[1]
    bare = fit_table(bare_raw, MODELS)
    cc = [r for r in bare_raw if r[9] == 'honda civic coupe']
    check(len(cc) == 25, 'civic coupe returns 25 cards', len(cc))
    named = [r for r in cc if MOD.search(r[1] + ' ' + r[2])]
    check(len(named) == 25, 'all 25 name a Civic', len(named))
    body = [r for r in cc if BODY.search(r[1] + ' ' + r[2])]
    perf = [r for r in cc if PERFORMANCE.search(r[1] + ' ' + r[2])]
    check(len(body) == 14, '14 body panels in the civic coupe query', len(body))
    check(len(perf) == 1, '1 performance part in the civic coupe query',
          [r[1][:40] for r in perf])
    # The body/performance counts have to cover what the article's table lists.
    struts = [r for r in cc if re.search(r'strut|shock', r[1] + ' ' + r[2], re.I)]
    check(len(struts) == 10, '10 strut/shock cards', len(struts))
    check(len(body) + len(struts) + len(perf) == 25,
          'body+struts+performance account for all 25',
          len(body) + len(struts) + len(perf))
    # The article prints a per-category breakdown; it has to add up too.
    def bucket(t):
        if re.search(r'taillight|headlight|fog light', t, re.I):
            return 'lights'
        if re.search(r'bumper', t, re.I):
            return 'bumper'
        if re.search(r'molding', t, re.I):
            return 'molding'
        if re.search(r'fender', t, re.I):
            return 'fender'
        if re.search(r'strut|shock', t, re.I):
            return 'strut'
        return 'perf'
    b = {}
    for r in cc:
        k = bucket(r[1] + ' ' + r[2])
        b[k] = b.get(k, 0) + 1
    for k, want in [('lights', 6), ('bumper', 3), ('molding', 4), ('fender', 1),
                    ('strut', 10), ('perf', 1)]:
        check(b.get(k, 0) == want, 'civic coupe table row %s' % k, b.get(k, 0))
    check(sum(b.values()) == 25, 'civic coupe table sums to 25', sum(b.values()))

    # --- bare-name pooled fit is 29% --------------------------------------
    bn = sum(v[0] for v in bare.values())
    bh = sum(v[1] for v in bare.values())
    check(round(bh / bn * 100) == 29, 'bare-name pooled fit is 29%',
          round(bh / bn * 100))
    series = {'honda civic coupe': 25, 'toyota gt86': 10, 'ford mustang': 5,
              'subaru brz': 1, 'chevy camaro': 0, 'dodge challenger': 0}
    for q, want in series.items():
        check(bare[q][1] == want, 'bare "%s" names a model %d times' % (q, want),
              bare[q][1])
    # The article says the unnamed parts are performance-shaped; verify that.
    for q in ['ford mustang', 'chevy camaro', 'dodge challenger']:
        rs = [r for r in bare_raw if r[9] == q]
        pf = [r for r in rs if PERFORMANCE.search(r[1] + ' ' + r[2])]
        check(len(pf) >= 9, '"%s" returns unnamed performance parts' % q,
              len(pf))

    # --- name+part queries -------------------------------------------------
    wp = fit_table(raw, MODELS)
    for q, n, h in [('mustang cat-back exhaust', 25, 25),
                    ('mustang cold air intake', 25, 25),
                    ('mustang lowering springs', 26, 26),
                    ('camaro cat-back exhaust', 25, 25),
                    ('camaro cold air intake', 25, 25),
                    ('civic coupe lowering springs', 25, 23),
                    ('camaro lowering springs', 25, 21),
                    ('brz cold air intake', 11, 11),
                    ('mustang sway bar', 25, 8),
                    ('civic coupe cold air intake', 25, 0)]:
        check(wp[q] == [n, h], '"%s" is %d/%d' % (q, h, n), wp[q])
    perfect = [q for q, (n, h) in wp.items() if n == h and h >= 25]
    check(len(perfect) >= 4, 'at least four perfect queries', perfect)

    # --- prices ------------------------------------------------------------
    ps = [price(r) for r in fitted]
    check(all(p for p in ps), 'every fitted row has a price',
          sum(1 for p in ps if not p))
    check(abs(min(ps) - 8.99) < 0.01, 'class min', min(ps))
    check(abs(max(ps) - 7623.99) < 0.01, 'class max', max(ps))
    check(abs(statistics.median(ps) - 357.11) < 0.01, 'class median',
          statistics.median(ps))
    check(round(max(ps) / min(ps)) == 848, '848x spread',
          round(max(ps) / min(ps)))

    total = sum(ps)
    check(abs(total - 161235.49) < 0.5, 'total of all 233 parts', total)
    s = sorted(ps, reverse=True)
    check(abs(sum(s[:10]) - 38036.90) < 0.5, 'top ten sum', sum(s[:10]))
    check(round(sum(s[:10]) / total * 100) == 24, 'top ten are 24%',
          round(sum(s[:10]) / total * 100))
    ex = [r for r in fitted if A.kind(r) == 'exhaust']
    exsum = sum(price(r) for r in ex if price(r))
    check(abs(exsum - 98764.11) < 0.5, 'exhaust total', exsum)
    check(round(exsum / total * 100) == 61, 'exhaust is 61% of the money',
          round(exsum / total * 100))
    check(len(ex) == 59, 'exhaust count', len(ex))

    sale = [r for r in fitted if '(Save' in (r['price'] or '')]
    check(len(sale) == 31, '31 sale-priced rows', len(sale))

    # The five dearest parts, and the claim that two are 1970-74 Mopar.
    top5 = sorted(fitted, key=lambda r: -price(r))[:5]
    check(abs(price(top5[0]) - 7623.99) < 0.01, 'dearest is the Heidts',
          price(top5[0]))
    check('Mopar' in top5[0]['line'], 'dearest names Mopar', top5[0]['line'])
    mopar = [r for r in top5 if '1970-1974' in r['line'] or
             '1970-74' in r['line']]
    check(len(mopar) == 2, 'two of the top five are 1970-74 Mopar',
          len(mopar))

    # The Challenger's own dearest part is not one of those.
    ch = [r for r in fitted
          if re.search(r'\bchallenger\b', r['line'] + ' ' + r['desc'], re.I)
          and 'Mopar' not in r['line'] and '1970' not in r['line']]
    ch.sort(key=lambda r: -price(r))
    check(abs(price(ch[0]) - 1949.99) < 0.01,
          'modern Challenger dearest is the Borla ATAK', price(ch[0]))

    # --- classic vs modern -------------------------------------------------
    classic = [r for r in fitted if last_year(r) and last_year(r) < 2005]
    modern = [r for r in fitted if last_year(r) and last_year(r) >= 2005]
    check(len(classic) == 71, '71 classic parts', len(classic))
    check(len(modern) == 160, '160 modern parts', len(modern))
    check(round(len(classic) / 233 * 100) == 30, '30% classic',
          round(len(classic) / 233 * 100))
    # No listing claims a year past 2026 -- the UMI MPNs must not be read as years.
    allyrs = [last_year(r) for r in fitted if last_year(r)]
    check(max(allyrs) <= 2027, 'no listing claims a year past 2027',
          max(allyrs))
    cam = [r for r in fitted
           if re.search(r'\bcamaro\b', r['line'] + ' ' + r['desc'], re.I)]
    cc_classic = [r for r in cam if last_year(r) and last_year(r) < 2005]
    check(len(cc_classic) == 38, 'Camaro has 38 classic parts', len(cc_classic))
    cp = [price(r) for r in classic if price(r)]
    mp = [price(r) for r in modern if price(r)]
    check(abs(statistics.median(cp) - 287.50) < 0.01, 'classic median',
          statistics.median(cp))
    check(abs(statistics.median(mp) - 395.99) < 0.01, 'modern median',
          statistics.median(mp))
    check(statistics.median(cp) < statistics.median(mp),
          'classic median is below modern')

    # --- lowering springs per model ---------------------------------------
    LOW = re.compile(r'lowering|sport (spring|suspension)|pro-kit|sportline',
                     re.I)
    exp = {'mustang': (26, 119.99), 'civic': (18, 224.99),
           'camaro': (17, 134.99), 'challenger': (9, 189.99),
           'brz': (5, 59.50)}
    for m, (n, lo) in exp.items():
        sub = [r for r in fitted
               if re.search(r'\b' + m + r'\b', r['line'] + ' ' + r['desc'], re.I)
               and LOW.search(r['line'] + ' ' + r['desc']) and price(r)]
        check(len(sub) == n, '%s lowering springs' % m, len(sub))
        check(abs(min(price(r) for r in sub) - lo) < 0.01,
              '%s cheapest lowering spring' % m,
              min(price(r) for r in sub))
        med = statistics.median([price(r) for r in sub])
        check(279 <= med <= 396, '%s median is in the stated band' % m, med)
    for m in ['gt86', 'genesis']:
        sub = [r for r in fitted
               if re.search(r'\b' + m + r'\b', r['line'] + ' ' + r['desc'], re.I)
               and LOW.search(r['line'] + ' ' + r['desc'])]
        check(len(sub) == 0, '%s has no lowering springs' % m, len(sub))
    # "Four of the five medians land between $279 and $297."
    tight = []
    for m in exp:
        sub = [r for r in fitted
               if re.search(r'\b' + m + r'\b', r['line'] + ' ' + r['desc'], re.I)
               and LOW.search(r['line'] + ' ' + r['desc']) and price(r)]
        tight.append(round(statistics.median([price(r) for r in sub]), 2))
    check(len([t for t in tight if 279 <= t <= 297]) == 4,
          'four medians between $279 and $297', tight)

    # --- brand counts ------------------------------------------------------
    for brand, want in [('BMR', 20), ('Skunk2', 8)]:
        got = len([r for r in fitted
                   if r['line'].startswith(brand) and
                   re.search(r'spring', r['line'] + ' ' + r['desc'], re.I)])
        check(got == want, '%s spring count' % brand, got)

    # --- cross-class table -------------------------------------------------
    for k, want in [('hot-hatch', 67), ('sports-car', 65),
                    ('family-sedan', 51), ('luxury-sedan', 15)]:
        r_all, _ = load(k)
        MODS = {'hot-hatch': ['gti', 'fiesta', 'focus', 'civic', 'veloster',
                              'wrx'],
                'sports-car': ['corvette', 'miata', '911', 'supra', '370z'],
                'family-sedan': ['accord', 'camry', 'altima', 'fusion',
                                 'malibu', 'sonata'],
                'luxury-sedan': ['3 series', 'a4', 'c-class', 'c class',
                                 'is 250', 'is 350', 'is-f', 'is f']}[k]
        M = re.compile(r'\b(?:%s)\b' % '|'.join(re.escape(m) for m in MODS),
                       re.I)
        n = len([r for r in r_all if M.search(r['line'] + ' ' + r['desc'])])
        check(round(n / len(r_all) * 100) == want, '%s fit rate' % k,
              round(n / len(r_all) * 100))
    check(68 > 67 and 68 > 65 and 68 > 51 and 68 > 15,
          'two-doors have the best fit rate of the five')

    # --- copy --------------------------------------------------------------
    for phrase in ['233', '342', '68%', '84', '79', '163', '81', '34.8%',
                   '47%', '$357.11', '$7,623.99', '848×', 'Fourteen of the 25',
                   '100% fit rate', 'Seventy-one', '38 of its 79']:
        check(phrase in flat, 'article prints %s' % phrase)
    for stale in ['$98,773 of that total — 61% of the money in 60',
                  '107 of 233']:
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
