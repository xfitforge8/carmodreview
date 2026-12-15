#!/usr/bin/env python3
"""Re-derive every figure in article 129 from the saved hot-hatch capture.

Run: python3 verify129.py
"""
import csv
import json
import os
import re
import statistics
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, 'content', 'data')
ART = os.path.join(ROOT, 'content', 'articles', '129-hot-hatches.md')
DATE = '2026-12-14'

FAILS = []
CHECKS = [0]


def check(ok, label, got=None):
    CHECKS[0] += 1
    if not ok:
        FAILS.append('%s (got %r)' % (label, got))


MODELS = ['gti', 'wrx', 'fiesta', 'focus', 'civic', 'veloster']
MOD = re.compile(r'\b(?:%s)\b' % '|'.join(MODELS), re.I)
YR = re.compile(r'\b(19[5-9]\d|20[0-3]\d)\b')


def price(r):
    m = re.search(r'\$([\d,]+\.\d{2})', r.get('price') or '')
    return float(m.group(1).replace(',', '')) if m else None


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


def main():
    art = open(ART, encoding='utf-8').read()
    flat = re.sub(r'\s+', ' ', art)

    rows_all, raw = load('hot-hatch')
    fitted = [r for r in rows_all if MOD.search(r['line'] + ' ' + r['desc'])]
    import analyse_class as A

    check(len(rows_all) == 218, 'unique raw SKUs', len(rows_all))
    check(len(fitted) == 145, 'fitted subset', len(fitted))
    check(round(len(fitted) / len(rows_all) * 100) == 67, 'fit rate')
    check(len({r[9] for r in raw}) == 18, 'eighteen queries',
          len({r[9] for r in raw}))
    check(len(raw) == 225, '225 raw cards', len(raw))

    # --- per model ---------------------------------------------------------
    per = {}
    for m in MODELS:
        sub = [r for r in fitted
               if re.search(r'\b' + m + r'\b', r['line'] + ' ' + r['desc'], re.I)]
        ps = [price(r) for r in sub if price(r)]
        per[m] = (len(sub), min(ps), max(ps), statistics.median(ps))
    for m, n in [('gti', 46), ('wrx', 45), ('fiesta', 23), ('civic', 20),
                 ('focus', 7), ('veloster', 4)]:
        check(per[m][0] == n, '%s count' % m, per[m][0])
    check(abs(per['gti'][3] - 897.99) < 0.01, 'gti median', per['gti'][3])
    check(abs(per['wrx'][3] - 874.99) < 0.01, 'wrx median', per['wrx'][3])
    check(abs(per['fiesta'][3] - 354.99) < 0.01, 'fiesta median',
          per['fiesta'][3])
    check(abs(per['civic'][3] - 330.99) < 0.01, 'civic median', per['civic'][3])
    check(abs(per['focus'][3] - 315.99) < 0.01, 'focus median', per['focus'][3])
    # The GTI/WRX medians are within $23 of each other; the article prints that.
    check(abs(per['gti'][3] - per['wrx'][3]) == 23, 'medians 23 dollars apart',
          abs(per['gti'][3] - per['wrx'][3]))
    check(per['gti'][0] + per['wrx'][0] == 91, 'GTI+WRX = 91 parts',
          per['gti'][0] + per['wrx'][0])
    check(round(91 / 145 * 100) == 63, '91 is 63% of 145',
          round(91 / 145 * 100))
    # No card names two of the six models.
    multi = [r for r in fitted
             if len({m for m in MODELS
                     if re.search(r'\b' + m + r'\b',
                                  r['line'] + ' ' + r['desc'], re.I)}) > 1]
    check(not multi, 'no card names two hot hatches',
          [r['sku'] for r in multi])

    # --- the Veloster ------------------------------------------------------
    vel = [r for r in fitted if re.search(r'\bveloster\b',
                                          r['line'] + ' ' + r['desc'], re.I)]
    check(len(vel) == 4, 'four Veloster parts', len(vel))
    check(all(r['line'].startswith('K&N 69 Series Typhoon') for r in vel),
          'all four are K&N Typhoon',
          [r['sku'] for r in vel if not r['line'].startswith('K&N 69')])
    check(len({price(r) for r in vel}) == 1, 'all four are one price',
          {price(r) for r in vel})
    check(abs(price(vel[0]) - 369.99) < 0.01, 'Veloster price $369.99',
          price(vel[0]))
    check(all('$419.99' in r['price'] for r in vel),
          'all four list at $419.99', [r['price'] for r in vel])
    check({r['sku'] for r in vel} == {'KNN-69-5304TS', 'KNN-69-5312TS',
                                      'KNN-69-5325TS', 'KNN-69-5323TS'},
          'the four Veloster SKUs', {r['sku'] for r in vel})
    # The article's year table.
    want_years = {'KNN-69-5304TS': '2012-2017', 'KNN-69-5312TS': '2013-2017',
                  'KNN-69-5325TS': '2019-2020', 'KNN-69-5323TS': '2019-2021'}
    for sku, span in want_years.items():
        row = [r for r in vel if r['sku'] == sku][0]
        check(span in row['line'], '%s fitment is %s' % (sku, span), row['line'])
    # 69-5312TS is the only one whose description says Turbo.
    turb = [r for r in vel if 'Turbo' in r['desc']]
    check([r['sku'] for r in turb] == ['KNN-69-5312TS'],
          'only 5312 says Turbo', [r['sku'] for r in turb])

    # The Veloster spring query that returns an Elantra part.
    vq = [r for r in raw if r[9] == 'veloster n lowering springs']
    check(len(vq) == 3, 'three cards on the Veloster spring query', len(vq))
    check(not any(re.search(r'\bveloster\b', r[1] + ' ' + r[2], re.I)
                  for r in vq),
          'none names a Veloster',
          [r[1][:40] for r in vq])
    el = [r for r in vq if r[3] == 'WHL-WSK-HYU001']
    check(len(el) == 1, 'the Whiteline spring is there', len(el))
    check('Elantra GT' in el[0][2], 'its description names the Elantra GT',
          el[0][2][:60])
    check(not re.search(r'\belantra\b', el[0][1], re.I),
          'the Elantra is not in the headline line', el[0][1])
    check(len([r for r in vq if r[3] in ('SPS-81260', 'APH-8180')]) == 2,
          'the other two are the cam and the insulator',
          [r[3] for r in vq])
    check([r[1] for r in vq if r[3] == 'APH-8180'][0].startswith(
        'AP Exhaust Replacement Exhaust Insulators'),
        'APH-8180 is an exhaust insulator', None)
    vt = [r for r in raw if r[9] == 'veloster n cold air intake']
    check(len(vt) == 4 and all(re.search(r'\bveloster\b', r[1], re.I)
                               for r in vt),
          'the intake query returns four, all Veloster', len(vt))

    # --- the Si / ST collisions -------------------------------------------
    bare = load('hot-hatch-bare')[1]
    ft = A._fit_table(bare, MODELS)
    check(ft['ford fiesta st'] == (26, 23, 88), 'fiesta bare',
          ft['ford fiesta st'])
    check(ft['ford focus st'] == (25, 18, 72), 'focus bare',
          ft['ford focus st'])
    check(ft['honda civic si'] == (25, 16, 64), 'civic bare',
          ft['honda civic si'])
    for q in ['hyundai veloster n', 'subaru wrx', 'volkswagen gti']:
        check(ft[q][1] == 0, 'bare "%s" names nothing' % q, ft[q][1])

    def cards(q):
        return [r for r in bare if r[9] == q]

    def hits(q):
        return [r for r in cards(q)
                if MOD.search(r[1] + ' ' + r[2])]

    civ = hits('honda civic si')
    si = [r for r in civ if re.search(r'\bSi\b', r[1] + ' ' + r[2])]
    check(len(si) == 4, 'four Civic cards name an Si', len(si))
    kings = [r for r in civ if 'King SI-Series' in r[1]]
    check(len(kings) == 10, 'ten are King SI-Series bearings', len(kings))
    check(all(re.search(r'King SI-Series (?:Main|Rod) Bearings', r[1])
              for r in kings),
          'every King card is a bearing', [r[1][:40] for r in kings])
    check(not any(re.search(r'\bSi\b', r[1] + ' ' + r[2]) for r in kings),
          'no King card carries the trim word',
          [r[1][:40] for r in kings if re.search(r'\bSi\b', r[1])])
    bbk = [r for r in civ if r[3] in ('SUM-SBBK001', 'SUM-SBBK002')]
    check(len(bbk) == 2, 'two Summit brake brackets', len(bbk))
    check(len(kings) + len(bbk) + len(si) == 16,
          '10 + 2 + 4 = the 16 cards naming a Civic',
          len(kings) + len(bbk) + len(si))
    # Fiesta's three non-trim matches.
    fie = [r for r in hits('ford fiesta st')
           if not re.search(r'\bST\b', r[1] + ' ' + r[2])]
    check(len(fie) == 2, 'two Fiesta hits without the trim', len(fie))
    check({r[3] for r in fie} == {'SGT-ST459', 'JMS-PX1415ST'},
          'the two are the tank strap and the PedalMAX', {r[3] for r in fie})
    foc = [r for r in hits('ford focus st')
           if not re.search(r'\bST\b', r[1] + ' ' + r[2])]
    check(len(foc) == 3, 'three Focus hits without the trim', len(foc))
    check({r[3] for r in foc} == {'RNB-99282ST', 'SGT-ST233', 'SGT-ST170'},
          'the three Focus cards', {r[3] for r in foc})

    # The bare-name quality split.
    fitted_bare = [r for r in bare if MOD.search(r[1] + ' ' + r[2])]
    check(len(fitted_bare) == 57, '57 fitted bare cards', len(fitted_bare))
    perf_bare = [r for r in fitted_bare if A.PERF.search(r[1] + ' ' + r[2])]
    check(len(perf_bare) == 18, '18 of them are performance parts',
          len(perf_bare))
    check(round(len(perf_bare) / 57 * 100) == 32, '32% performance',
          round(len(perf_bare) / 57 * 100))
    total_bare = sum(v[0] for v in ft.values())
    check(total_bare == 152, '152 bare cards', total_bare)
    check(total_bare - 57 == 95, '95 name no hot hatch', total_bare - 57)

    # --- categories --------------------------------------------------------
    cats = {}
    for r in fitted:
        cats[A.kind(r)] = cats.get(A.kind(r), 0) + 1
    for name, want in [('exhaust', 59), ('springs', 29), ('intake', 28),
                       ('intake-repair', 15), ('swaybars', 6),
                       ('coilovers', 3), ('other', 3), ('engine-repair', 1),
                       ('struts', 1)]:
        check(cats.get(name, 0) == want, '%s category' % name,
              cats.get(name, 0))
    check(sum(cats.values()) == 145, 'categories sum to 145',
          sum(cats.values()))

    # Sway bars: five bars, one end-link set, all naming a Golf or GTI.
    sway = [r for r in fitted if A.kind(r) == 'swaybars']
    check(len(sway) == 6, 'six sway bar items', len(sway))
    bars = [r for r in sway
            if not re.search(r'end link', r['line'] + ' ' + r['desc'], re.I)]
    check(len(bars) == 5, 'five are bars', len(bars))
    check(all(r['line'].startswith('H&R Sport Sway Bars') for r in bars),
          'every bar is H&R', [r['sku'] for r in bars])
    check(all(re.search(r'\bgolf\b|\bgti\b', r['line'] + ' ' + r['desc'], re.I)
              for r in sway),
          'every sway bar item names a Golf or GTI',
          [r['sku'] for r in sway
           if not re.search(r'\bgolf\b|\bgti\b', r['line'] + ' ' + r['desc'],
                            re.I)])
    # 70787-26 names the Golf in the description only, not the headline.
    only_desc = [r['sku'] for r in sway
                 if not re.search(r'\bgolf\b|\bgti\b', r['line'], re.I)]
    check(only_desc == ['HNR-70787-26'],
          'only 70787-26 buries the model in the description', only_desc)
    check({r['sku'] for r in bars} == {'HNR-72756-2', 'HNR-70787-26',
                                       'HNR-71787-26', 'HNR-71787-24',
                                       'HNR-71756-24'},
          'the five bar SKUs', {r['sku'] for r in bars})
    check(abs(price([r for r in bars if r['sku'] == 'HNR-72756-2'][0])
              - 805.99) < 0.01, 'dearest bar $805.99', None)
    check(abs(price([r for r in bars if r['sku'] == 'HNR-71756-24'][0])
              - 386.99) < 0.01, 'cheapest bar $386.99', None)
    # Two of the five are same-end same-diameter options.
    p26 = [r for r in bars if r['sku'] == 'HNR-71787-26'][0]
    p24 = [r for r in bars if r['sku'] == 'HNR-71787-24'][0]
    check('26mm' in p26['desc'] and '26mm' in p24['desc'] or
          ('24mm' in p24['desc']),
          'the 26 and 24 cards carry their sizes', (p26['desc'][:40],
                                                    p24['desc'][:40]))
    check('Rear' in p26['desc'] and 'Rear' in p24['desc'],
          'both are rear bars', (p26['desc'][:50], p24['desc'][:50]))
    # "golf gti sway bar" is 25 cards and 5 GTIs.
    check(ft.get('golf gti sway bar') is None, 'sway bar query is not bare')
    qf = A._fit_table(raw, MODELS)
    check(qf['golf gti sway bar'] == (25, 5, 20), 'sway bar query is 5 of 25',
          qf['golf gti sway bar'])
    gsb = [r for r in raw if r[9] == 'golf gti sway bar']
    check(len(gsb) - 5 == 20, 'twenty name no GTI', len(gsb) - 5)
    generic = {r[1].split()[0] for r in gsb
               if not MOD.search(r[1] + ' ' + r[2])}
    for brand in ['Moog', 'ACDelco', 'Delphi', 'Dorman', 'TRW', 'Mevotech',
                  'Rein', 'Nolathane', 'URO']:
        check(any(brand in g for g in generic) or
              any(brand.lower() in g.lower() for g in generic),
              '%s is in the generic twenty' % brand, sorted(generic)[:8])

    # --- prices ------------------------------------------------------------
    ps = [price(r) for r in fitted]
    check(all(ps), 'every fitted row has a price',
          sum(1 for p in ps if not p))
    check(abs(min(ps) - 10.99) < 0.01, 'class min', min(ps))
    check(abs(max(ps) - 3259.99) < 0.01, 'class max', max(ps))
    check(abs(statistics.median(ps) - 413.99) < 0.01, 'class median',
          statistics.median(ps))
    check(round(max(ps) / min(ps)) == 297, '297x spread',
          round(max(ps) / min(ps)))
    check(abs(sum(ps) - 102354.77) < 0.01, 'class total $102,354.77', sum(ps))
    check(sum(1 for r in fitted if '(Save' in (r['price'] or '')) == 21,
          '21 cards are on sale', None)

    ex = [r for r in fitted if A.kind(r) == 'exhaust']
    check(len(ex) == 59, '59 exhaust parts', len(ex))
    check(abs(sum(price(r) for r in ex) - 65177.06) < 0.01,
          'exhaust total $65,177.06', sum(price(r) for r in ex))
    check(round(sum(price(r) for r in ex) / sum(ps) * 100) == 64,
          'exhaust is 64% of the money',
          round(sum(price(r) for r in ex) / sum(ps) * 100))
    check(round(len(ex) / 145 * 100) == 41, 'exhaust is 41% of the parts',
          round(len(ex) / 145 * 100))

    top = sorted(fitted, key=lambda r: -price(r))[:10]
    check(abs(sum(price(r) for r in top) - 19340.78) < 0.01,
          'top ten total $19,340.78', sum(price(r) for r in top))
    check(round(sum(price(r) for r in top) / sum(ps) * 100) == 19,
          'top ten is 19% of spend',
          round(sum(price(r) for r in top) / sum(ps) * 100))
    tk = [A.kind(r) for r in top]
    check(tk.count('exhaust') == 7, 'seven of the top ten are exhaust',
          tk.count('exhaust'))
    check(tk.count('coilovers') + tk.count('springs') == 3,
          'three are suspension', tk.count('coilovers') + tk.count('springs'))
    topmodels = [('wrx' if re.search(r'\bwrx\b', r['line'], re.I) else
                  'vw' if re.search(r'\b(?:gti|golf)\b', r['line'], re.I)
                  else '?') for r in top]
    check(topmodels.count('vw') == 5 and topmodels.count('wrx') == 5,
          'five Volkswagen and five Subaru', topmodels)
    check(abs(price(top[0]) - 3259.99) < 0.01, 'dearest is the Bilstein',
          price(top[0]))
    check(top[0]['line'].startswith('Bilstein B16 Damptronic'),
          'dearest is not an exhaust', top[0]['line'][:50])
    check(A.kind(top[0]) == 'springs', 'the Bilstein is filed as springs',
          A.kind(top[0]))
    check('Coil Springs, Shocks/Struts' in top[0]['desc'],
          'its description says Coil Springs, Shocks/Struts',
          top[0]['desc'][:60])
    check(not any(re.search(r'\b(?:fiesta|focus|civic|veloster)\b',
                            r['line'], re.I) for r in top),
          'no Fiesta/Focus/Civic/Veloster part is in the top ten',
          [r['sku'] for r in top])
    # Every one of the top ten names either a GTI or a WRX.
    check(all(m != '?' for m in topmodels), 'top ten all VW or Subaru',
          topmodels)

    # --- query fits --------------------------------------------------------
    for q, n, h in [('wrx cat-back exhaust', 25, 25),
                    ('civic si cold air intake', 11, 11),
                    ('civic si lowering springs', 9, 9),
                    ('veloster n cold air intake', 4, 4),
                    ('wrx cold air intake', 10, 10),
                    ('wrx lowering springs', 11, 10),
                    ('fiesta st cat-back exhaust', 18, 13),
                    ('golf gti lowering springs', 25, 17),
                    ('fiesta st cold air intake', 26, 13),
                    ('golf gti cold air intake', 25, 7),
                    ('golf gti sway bar', 25, 5),
                    ('veloster n lowering springs', 3, 0)]:
        check(qf[q] == (n, h, round(h / n * 100)),
              '"%s" is %d/%d' % (q, h, n), qf[q])

    wn = sum(v[0] for v in qf.values())
    wh = sum(v[1] for v in qf.values())
    check(round(wh / wn * 100) == 68, 'name+part pooled fit is 68%',
          round(wh / wn * 100))
    bn = sum(v[0] for v in ft.values())
    bh = sum(v[1] for v in ft.values())
    check(round(bh / bn * 100) == 38, 'bare pooled fit is 38%',
          round(bh / bn * 100))

    # The two "(Non Si)" rows.
    ci = [r for r in fitted if re.search(r'\bcivic\b',
                                         r['line'] + ' ' + r['desc'], re.I)]
    check(len(ci) == 20, 'twenty Civic parts', len(ci))
    nonsi = [r for r in ci if re.search(r'Non Si', r['desc'], re.I)]
    check({r['sku'] for r in nonsi} == {'HNR-51892', 'HNR-51894'},
          'the two (Non Si) rows', {r['sku'] for r in nonsi})
    neg = [r for r in rows_all
           if re.search(r'non[ -]?si|excludes? si|non-st|excludes? st',
                        r['line'] + ' ' + r['desc'], re.I)]
    check(len(neg) == 2, 'only two exclusions in the whole capture', len(neg))

    # --- classic split -----------------------------------------------------
    classic = [r for r in fitted if last_year(r) and last_year(r) < 2005]
    check(len(classic) == 3, 'three pre-2005 parts', len(classic))
    allyrs = [last_year(r) for r in fitted if last_year(r)]
    check(max(allyrs) <= 2027, 'no listing claims a year past 2027',
          max(allyrs))

    # --- cross-class table -------------------------------------------------
    for k, want, med in [('two-door', 68, 357.11), ('sports-car', 65, 468.99),
                         ('family-sedan', 51, 228.99),
                         ('luxury-sedan', 15, 373.99)]:
        r_all, _ = load(k)
        M = re.compile(r'\b(?:%s)\b' % '|'.join(
            re.escape(m) for m in A.CLASSES[k]), re.I)
        sub = [r for r in r_all if M.search(r['line'] + ' ' + r['desc'])]
        check(round(len(sub) / len(r_all) * 100) == want, '%s fit rate' % k,
              round(len(sub) / len(r_all) * 100))
        check(abs(statistics.median([price(r) for r in sub]) - med) < 0.01,
              '%s median' % k, statistics.median([price(r) for r in sub]))

    # --- copy --------------------------------------------------------------
    for phrase in ['145', '218', '67%', '46', '45', '23', '20', '7', '4',
                   '91 of the 145', '63%', '297×', '$413.99', '$10.99',
                   '$3,259.99', '$65,177', '$102,355', '64%', '41%', '19%',
                   '$369.99', '$419.99', '32%', '95 name no car',
                   'Seven of the nine', '68%', '38%', 'Ten of those sixteen',
                   'five are Volkswagen']:
        check(phrase in flat, 'article prints %s' % phrase)
    for stale in ['six of the ten dearest are exhaust',
                  'all ten of the dearest',
                  'twenty-nine of the forty']:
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
