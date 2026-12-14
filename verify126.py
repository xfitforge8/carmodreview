#!/usr/bin/env python3
"""Re-derive every figure in article 126 from the saved captures.

The point is not to re-print the numbers the article prints. It is to compute
them from the raw rows by an independent path, so a figure that drifted between
the draft and the capture fails here instead of shipping.

Run: python3 verify126.py
"""
import csv
import json
import os
import re
import statistics
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, 'content', 'data')
ART = os.path.join(ROOT, 'content', 'articles',
                   '126-super-family-sedans.md')
DATE = '2026-12-14'

FAILS = []
CHECKS = [0]


def check(ok, label, got=None):
    CHECKS[0] += 1
    if not ok:
        FAILS.append('%s (got %r)' % (label, got))


def price(r):
    """First dollar figure on the card -- the sale price when discounted.

    Summit renders a discounted card as "$87.50$113.99(Save $26.49)" in one
    field. Eleven fitted rows in this capture are like that, so a parser that
    strips the symbol and casts drops all eleven without raising anywhere.
    """
    m = re.search(r'\$([\d,]+\.\d{2})', r.get('price') or '')
    return float(m.group(1).replace(',', '')) if m else None


MODELS = ['accord', 'camry', 'altima', 'fusion', 'malibu', 'sonata']
MOD = re.compile(r'\b(?:%s)\b' % '|'.join(MODELS), re.I)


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
        q, text = r[9], r[1] + ' ' + r[2]
        d = out.setdefault(q, [0, 0])
        d[0] += 1
        if M.search(text):
            d[1] += 1
    return out


def main():
    art = open(ART, encoding='utf-8').read()
    # The article hard-wraps prose, so a quoted phrase can straddle a newline.
    flat = re.sub(r'\s+', ' ', art)
    body = art.split('## Sources')[0]

    rows_all, raw = load('family-sedan')
    fitted = [r for r in rows_all if MOD.search(r['line'] + ' ' + r['desc'])]

    # --- headline counts ---------------------------------------------------
    check(len(rows_all) == 378, 'unique raw SKUs', len(rows_all))
    check(len(fitted) == 194, 'fitted subset', len(fitted))
    check(len(rows_all) - len(fitted) == 184, 'non-fitting rows',
          len(rows_all) - len(fitted))
    check(round(len(fitted) / len(rows_all) * 100) == 51, 'fit rate')

    # --- per model ---------------------------------------------------------
    per = {}
    for m in MODELS:
        sub = [r for r in fitted
               if re.search(r'\b' + m + r'\b', r['line'] + ' ' + r['desc'], re.I)]
        ps = [price(r) for r in sub if price(r)]
        per[m] = (len(sub), min(ps) if ps else None,
                  max(ps) if ps else None, statistics.median(ps) if ps else None)
    check(per['accord'][0] == 83, 'accord count', per['accord'][0])
    check(per['camry'][0] == 53, 'camry count', per['camry'][0])
    check(per['altima'][0] == 25, 'altima count', per['altima'][0])
    check(per['fusion'][0] == 20, 'fusion count', per['fusion'][0])
    check(per['sonata'][0] == 12, 'sonata count', per['sonata'][0])
    check(per['malibu'][0] == 1, 'malibu count', per['malibu'][0])

    check(abs(per['accord'][3] - 313.99) < 0.01, 'accord median', per['accord'][3])
    check(abs(per['camry'][3] - 112.99) < 0.01, 'camry median', per['camry'][3])
    check(abs(per['altima'][3] - 185.99) < 0.01, 'altima median', per['altima'][3])
    check(abs(per['fusion'][3] - 339.99) < 0.01, 'fusion median', per['fusion'][3])
    check(abs(per['sonata'][3] - 227.99) < 0.01, 'sonata median', per['sonata'][3])
    check(abs(per['accord'][1] - 8.99) < 0.01, 'accord min', per['accord'][1])
    check(abs(per['accord'][2] - 1532.99) < 0.01, 'accord max', per['accord'][2])
    check(abs(per['camry'][2] - 1999.99) < 0.01, 'camry max', per['camry'][2])
    check(abs(per['altima'][1] - 6.99) < 0.01, 'altima min', per['altima'][1])
    check(abs(per['fusion'][1] - 87.50) < 0.01, 'fusion min is the sale price',
          per['fusion'][1])
    check(abs(per['sonata'][1] - 106.99) < 0.01, 'sonata min', per['sonata'][1])

    # "The Sonata and Malibu combined have fewer parts than the Altima alone"
    check(per['sonata'][0] + per['malibu'][0] == 13, 'sonata+malibu = 13',
          per['sonata'][0] + per['malibu'][0])
    check(13 < per['altima'][0], 'sonata+malibu < altima')

    # --- the Malibu entry is a 1964-66 Chevelle part ------------------------
    mal = [r for r in fitted
           if re.search(r'\bmalibu\b', r['line'] + ' ' + r['desc'], re.I)]
    check(len(mal) == 1, 'one Malibu row', len(mal))
    mr = mal[0]
    check(mr['sku'] == 'MMP-XB355', 'Malibu SKU', mr['sku'])
    check('1964-1966' in mr['line'], 'Malibu row is a 1964-1966 listing',
          mr['line'])
    check('CHEVELLE' in mr['line'].upper(), 'Malibu row names Chevelle',
          mr['line'])
    check('insulator' in (mr['line'] + ' ' + mr['desc']).lower(),
          'Malibu row is a spring insulator', mr['line'])
    check(abs(price(mr) - 84.99) < 0.01, 'Malibu row price', price(mr))
    # The article's claim that the modern Malibu has nothing here rests on the
    # only name-matching row being a different car.
    pre1990 = [r for r in mal
               if re.search(r'\b19[0-8]\d\b', r['line'])]
    check(len(pre1990) == len(mal), 'every Malibu row is pre-1990',
          len(pre1990))

    # --- prices ------------------------------------------------------------
    ps = [price(r) for r in fitted]
    check(all(p for p in ps), 'all 194 fitted rows carry a price',
          sum(1 for p in ps if not p))
    check(abs(min(ps) - 6.99) < 0.01, 'class min', min(ps))
    check(abs(max(ps) - 1999.99) < 0.01, 'class max', max(ps))
    check(abs(statistics.median(ps) - 228.99) < 0.01, 'class median',
          statistics.median(ps))
    check(abs(round(max(ps) / min(ps)) - 286) < 1, 'spread 286x',
          round(max(ps) / min(ps)))
    check(round(statistics.median(ps) / max(ps) * 100) == 11,
          'median is 11% of max')

    sale = [r for r in fitted if '(Save' in (r['price'] or '')]
    check(len(sale) == 11, 'eleven sale-priced fitted rows', len(sale))

    # --- every part above $1,100 is exhaust --------------------------------
    EX = re.compile(r'exhaust|cat-back|axle-back|muffler', re.I)
    over = [r for r in fitted if price(r) and price(r) > 1100]
    check(len(over) == 19, 'nineteen parts over $1,100', len(over))
    check(all(EX.search(r['line'] + ' ' + r['desc']) for r in over),
          'every part over $1,100 is exhaust',
          [r['sku'] for r in over if not EX.search(r['line'] + ' ' + r['desc'])])
    ne = sorted([r for r in fitted
                 if price(r) and not EX.search(r['line'] + ' ' + r['desc'])],
                key=lambda r: -price(r))
    check(ne[0]['sku'] == 'SDA-555-3158', 'dearest non-exhaust is the Steeda',
          ne[0]['sku'])
    check(abs(price(ne[0]) - 524.99) < 0.01, 'dearest non-exhaust price',
          price(ne[0]))
    check(re.search(r'cold air intake', ne[0]['line'], re.I) is not None,
          'dearest non-exhaust is an intake', ne[0]['line'])

    # --- things that do not exist here -------------------------------------
    for word in ['turbocharg', 'supercharg', 'procharger', 'camshaft',
                 'header', 'coilover', 'programmer', 'nitrous']:
        hits = [r for r in fitted
                if re.search(word, r['line'] + ' ' + r['desc'], re.I)]
        check(not hits, 'no %s in the fitted set' % word,
              [r['sku'] for r in hits][:3])

    # --- the intake split --------------------------------------------------
    IR = re.compile(r'air intake (hose|tube)', re.I)
    KIT = re.compile(r'cold air intake|air intake kit|intake kit|typhoon', re.I)
    repair = [r for r in fitted if IR.search(r['line'] + ' ' + r['desc'])]
    kits = [r for r in fitted if KIT.search(r['line'] + ' ' + r['desc'])]
    check(len(repair) == 29, 'intake-repair rows', len(repair))
    check(len(kits) == 26, 'real intake kits', len(kits))
    check(len(repair) + len(kits) == 55, 'intake-shaped total',
          len(repair) + len(kits))
    check(round((len(repair) + len(kits)) / len(kits) * 100 - 100) == 112,
          'overcount is 112%',
          round((len(repair) + len(kits)) / len(kits) * 100 - 100))
    for m, want in [('accord', 12), ('fusion', 6), ('camry', 4), ('altima', 4),
                    ('sonata', 0), ('malibu', 0)]:
        got = len([r for r in kits
                   if re.search(r'\b' + m + r'\b',
                                r['line'] + ' ' + r['desc'], re.I)])
        check(got == want, '%s intake kits' % m, got)

    # --- categories --------------------------------------------------------
    # Use the canonical classifier rather than a copy. An earlier version of
    # this file reimplemented it, and the copy disagreed with analyse_class.py
    # about two rows (a LuK flywheel and a Delphi fuel-tank sending unit), which
    # is exactly the kind of drift a verifier exists to catch but cannot catch
    # in itself.
    import analyse_class as A
    cats = {}
    for r in fitted:
        cats[A.kind(r)] = cats.get(A.kind(r), 0) + 1
    for name, want in [('exhaust', 40), ('springs', 37), ('intake-repair', 29),
                       ('intake', 26), ('brakes', 22), ('struts', 18),
                       ('swaybars', 13), ('engine-repair', 8)]:
        check(cats.get(name, 0) == want, '%s category count' % name,
              cats.get(name, 0))
    check(cats.get('drivetrain', 0) == 1, 'one drivetrain row',
          cats.get('drivetrain', 0))
    check(sum(cats.values()) == 194, 'categories sum to 194', sum(cats.values()))
    # Nothing may fall through to 'other' -- if the classifier stops
    # recognising a family, the row should be categorised, not parked.
    check(cats.get('other', 0) == 0, 'no unclassified rows',
          cats.get('other', 0))

    # --- the copy actually printed ----------------------------------------
    for phrase in ['194', '378', '184', '83', '53', '25', '20', '12',
                   'MMP-XB355', '1964-1966', '286×', '$228.99', '$1,999.99',
                   '$6.99', '112%', '$524.99', 'nineteen']:
        check(phrase in flat, 'article prints %s' % phrase, None)
    for stale in ['$223.99', '1,128.61', '$84.99 item']:
        check(stale not in flat, 'article drops stale figure %s' % stale)

    # --- the black-tip pairs ----------------------------------------------
    by_sku = {r['sku']: r for r in fitted}
    pairs = [('BOR-140823', 'BOR-140823BC', 100.00),
             ('BOR-140853', 'BOR-140853BC', 52.00),
             ('BOR-140967', 'BOR-140967BC', 50.00)]
    for base, bc, delta in pairs:
        check(base in by_sku and bc in by_sku, 'both halves of %s present' % bc)
        if base in by_sku and bc in by_sku:
            got = round(price(by_sku[bc]) - price(by_sku[base]), 2)
            check(abs(got - delta) < 0.01, '%s costs +$%.2f' % (bc, delta), got)
            check('Black Chrome Tip' in by_sku[bc]['desc'],
                  '%s names black chrome tips' % bc, by_sku[bc]['desc'])
            check('Black Chrome' not in by_sku[base]['desc'],
                  '%s plain part is not black-tipped' % base,
                  by_sku[base]['desc'])
    # The article admits the 140853 pair differs in year range as well; that
    # exception has to be true or the caveat is wrong.
    check('2018-2019' in by_sku['BOR-140853']['line'],
          '140853 base is a 2018-2019 listing', by_sku['BOR-140853']['line'])
    check('2018-2024' in by_sku['BOR-140853BC']['line'],
          '140853BC is a 2018-2024 listing', by_sku['BOR-140853BC']['line'])

    # --- the 1% problem ----------------------------------------------------
    bare = fit_table(_load_raw('%s-bare' % 'family-sedan'), MODELS)
    bn = sum(v[0] for v in bare.values())
    bh = sum(v[1] for v in bare.values())
    check(round(bh / bn * 100) == 1, 'bare-name pooled fit is 1%',
          round(bh / bn * 100))
    wp = fit_table(raw, MODELS)
    wn = sum(v[0] for v in wp.values())
    wh = sum(v[1] for v in wp.values())
    check(round(wh / wn * 100) == 51, 'name+part pooled fit is 51%',
          round(wh / wn * 100))
    for q, want in [('honda accord', 1), ('toyota camry', 0),
                    ('nissan altima', 0), ('ford fusion', 0),
                    ('chevy malibu', 0), ('hyundai sonata', 0)]:
        check(bare.get(q, [0, 0])[1] == want, 'bare "%s" fits %d' % (q, want),
              bare.get(q, [0, 0]))
    for q, want in [('accord cat-back exhaust', 25),
                    ('camry cold air intake', 23),
                    ('camry cat-back exhaust', 13),
                    ('accord cold air intake', 21),
                    ('altima lowering springs', 18),
                    ('accord lowering springs', 16),
                    ('sonata lowering springs', 12),
                    ('camry lowering springs', 3),
                    ('camry sway bar', 2),
                    ('malibu lowering springs', 1)]:
        check(wp.get(q, [0, 0])[1] == want, '"%s" fits %d' % (q, want),
              wp.get(q, [0, 0]))
    # The article's phrasing depends on "accord cat-back exhaust" being ALL 25.
    check(wp['accord cat-back exhaust'][0] == 25 and
          wp['accord cat-back exhaust'][1] == 25,
          'accord cat-back is 25/25', wp['accord cat-back exhaust'])

    # --- cross-class table -------------------------------------------------
    sib = {'two-door': 68, 'hot-hatch': 67, 'sports-car': 65,
           'luxury-sedan': 15}
    for k, want in sib.items():
        r_all, _ = load(k)
        MODS = {
            'two-door': ['civic', 'mustang', 'camaro', 'challenger', 'brz',
                         'gt86', 'genesis'],
            'hot-hatch': ['gti', 'fiesta', 'focus', 'civic', 'veloster', 'wrx'],
            'sports-car': ['corvette', 'miata', '911', 'supra', '370z'],
            'luxury-sedan': ['3 series', 'a4', 'c-class', 'c class', 'is 250',
                             'is 350', 'is-f', 'is f'],
        }[k]
        M = re.compile(r'\b(?:%s)\b' % '|'.join(re.escape(m) for m in MODS),
                       re.I)
        n = len([r for r in r_all if M.search(r['line'] + ' ' + r['desc'])])
        check(round(n / len(r_all) * 100) == want, '%s fit rate %d%%' % (k, want),
              round(n / len(r_all) * 100))
    # The article ranks family-sedan second-least reliable, above luxury only.
    check(51 < 65 and 51 < 67 and 51 < 68 and 51 > 15,
          'family-sedan is second-lowest fit rate')

    total_cards = sum(len(_load_raw(k)) for k in
                      ['family-sedan', 'two-door', 'sports-car', 'hot-hatch',
                       'luxury-sedan'])
    check(total_cards == 1493, 'five captures hold 1,493 cards', total_cards)

    # --- report ------------------------------------------------------------
    if FAILS:
        print('FAIL %d of %d checks' % (len(FAILS), CHECKS[0]))
        for f in FAILS:
            print('  -', f)
        sys.exit(1)
    print('PASS -- %d checks, all figures re-derived from the capture'
          % CHECKS[0])


def _load_raw(klass):
    p = os.path.join(DATA, '%s-queries-%s.json' % (klass, DATE))
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []


if __name__ == '__main__':
    main()
