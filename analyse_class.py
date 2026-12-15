#!/usr/bin/env python3
"""One analysis for all five vehicle-class captures.

The five class articles only work as a set if they measure the same things the
same way. A class where "performance part" means one thing and a class where it
means another produces five articles that cannot be compared, and the whole
point of running them together is the comparison.

So every metric here is defined once, here, and the article text quotes these
numbers rather than recomputing them.

Run: python3 analyse_class.py
     python3 analyse_class.py --class family-sedan
"""
import argparse
import csv
import json
import os
import re
import statistics
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, 'content', 'data')
DATE = '2026-12-14'

# What counts as a performance part. Deliberately narrower than "the word
# appears anywhere": "Sport" is a trim level, "Performance" is a brand name on
# a brake rotor, and neither means the part changes how the car goes.
PERF = re.compile(
    r'performance|sport|racing|track|lowering|coilover|sway bar|'
    r'cold air|intake|cat-back|header|tune|programmer|boost', re.I)

# What would count as adding power, which is the question a "super" article is
# really asking. A part in the intake, exhaust or ECU path that claims output.
#
# A bare \bintake\b is NOT enough: "Dorman Air Intake Hoses" is a replacement for
# the factory plumbing, and there are 22 of them in the family-sedan capture.
# Counting those would inflate the power-path figure by a fifth and make the
# headline wrong in the direction the article is arguing against.
POWER = re.compile(
    r'cold air intake|air intake kit|intake kit|typhoon'
    r'|air induction|induction kit|induction system|inductions'
    r'|cat-back|axle-back|header|downpipe|y-pipe'
    r'|tuner|programmer|handheld|supercharg|turbocharg|procharger|camshaft'
    r'|throttle body|injector|nitrous', re.I)

# Categories, tested most-specific first. Every sway bar link is also a
# suspension part and every cat-back is also exhaust, so the narrow test has to
# come first or one row lands in two columns.
def kind(r):
    t = (r['line'] + ' ' + r['desc']).lower()
    if re.search(r'literature|manual|book', t):
        return 'docs'
    # "Air intake hose" and "air intake tube" are the factory plumbing a
    # replacement is sold for, not a performance intake. They show up 22 times
    # in the family-sedan capture and counting them as intake would overstate
    # the performance shelf by a fifth.
    if re.search(r'air intake (hose|tube)', t):
        return 'intake-repair'
    # Summit names the same product family several ways: "Cold Air Intake
    # Kits", "Cold Air Kits", "Performance Air Intakes", "Air Intake Systems".
    # The first of three phrasings was the only one matched, so a VaraRam Cold
    # Air Kit and a Mishimoto Performance Air Intake fell through to `other`
    # while an identical aFe kit next to them did not.
    if re.search(r'cold air intake|cold air kit|air intake kit|intake kit|typhoon'
                 r'|air intake system|performance air intake'
                 r'|air induction|induction kit|induction system'
                 r'|inductions', t):
        return 'intake'
    if re.search(r'air filter', t):
        return 'filter'
    # An "Engine Exhaust Valve" is an engine part whose NAME contains "exhaust",
    # so the exhaust test below would swallow it and inflate the pipework count.
    # Valves are a rebuild item.
    #
    # But a bare \bvalve\b is far too greedy in the other direction: Borla sells
    # cat-backs "With Active Valve Exhaust", and Dorman sells an "Intake Manifold
    # Runner Control Valve". Both are exhaust or intake parts, and testing for
    # the word alone reclassified six Borla systems as engine rebuilds. Match the
    # engine-valve phrasing instead.
    if re.search(r'\b(?:engine|intake|exhaust) valve\b'
                 r'|rebuilders valves', t):
        return 'engine-repair'
    if re.search(r'cat-back|axle-back|exhaust|muffler|header|downpipe|y-pipe', t):
        return 'exhaust'
    # H&R sells a coilover kit described as "(Tuner Fitment)", and a bare
    # `tuner` test filed it as an ECU product -- the only tune row in all five
    # captures was that coilover. A tune has to name a device or an ECU; the
    # word "tuner" on its own is marketing for "for people who modify cars".
    if re.search(r'programmer|handheld|flash tuner|\becu\b'
                 r'|\btuner\b(?!\s*fitment)|\btune\b', t):
        return 'tune'
    # Coilovers BEFORE springs. H&R sells its coilover kits as "H&R Spring -
    # Coilover Kits", so a `spring` test first files them under springs while a
    # card that says only "Coilovers" lands in the coilover bucket -- the split
    # then depends on how the retailer phrased the name rather than on what the
    # part is. Six rows across the five captures say "coilover" and were being
    # counted as springs.
    if re.search(r'coilover', t):
        return 'coilovers'
    if re.search(r'spring', t):
        return 'springs'
    if re.search(r'sway bar|swaybar|stabilizer', t):
        return 'swaybars'
    if re.search(r'strut|shock|damper', t):
        return 'struts'
    if re.search(r'brake|rotor|caliper|pad', t):
        return 'brakes'
    if re.search(r'spacer|wheel stud|\bwheel\b|hub|rim', t):
        return 'wheels'
    if re.search(r'control arm|tie rod|ball joint|link|bushing', t):
        return 'arms'
    if re.search(r'valve|piston|ring|bearing|gasket|seal|timing|oil pump'
                 r'|water pump|head stud|rebuild|sensor|sending unit|coolant', t):
        return 'engine-repair'
    if re.search(r'align|camber|toe|caster|\bcam\b|ez cam', t):
        return 'alignment'
    if re.search(r'clutch|flywheel|shifter|transmission|torque converter', t):
        return 'drivetrain'
    if re.search(r'turbo|supercharger|procharger|boost', t):
        return 'forced'
    return 'other'


def price(r):
    """The card's current price, even when the card is on sale.

    Summit renders a discounted card as ONE string holding two numbers and a
    saving, e.g. "$87.50$113.99(Save $26.49)". Stripping the currency symbol and
    casting -- the obvious implementation -- raises on every one of those, so
    the row was silently dropped from every average. There are 11 such rows in
    the family-sedan capture alone, and all 11 have a real price. First number
    is the sale price, which is the one a shopper pays.
    """
    m = re.search(r'\$([\d,]+\.\d{2})', r.get('price') or '')
    return float(m.group(1).replace(',', '')) if m else None


def load(klass):
    tsv = os.path.join(DATA, '%s-%s.tsv' % (klass, DATE))
    raws = os.path.join(DATA, '%s-queries-%s.json' % (klass, DATE))
    rows = list(csv.DictReader(open(tsv, encoding='utf-8'), delimiter='|'))
    raw = json.load(open(raws, encoding='utf-8')) if os.path.exists(raws) else []
    return rows, raw


def analyse(klass, model_words):
    """Every figure an article in this series is allowed to print.

    Everything is computed on the FITTED subset -- the rows whose own name or
    description line names a model in this class -- not on the raw union of
    search results.

    That distinction is the whole article. A query for "accord lowering springs"
    returns 25 cards, and 9 of them are H&R wheel spacers, KYB spring insulators
    and generic PowerStop rotors that name no vehicle at all. Counting those as
    Accord parts would make the catalogue look three times deeper than it is.
    Across the five classes the raw union is 18-51% genuine fitment, so the raw
    number is not a smaller version of the right answer, it is a different and
    wrong one.
    """
    rows_all, raw = load(klass)
    MOD = re.compile(r'\b(?:%s)\b' % '|'.join(re.escape(m) for m in model_words),
                     re.I)
    rows = [r for r in rows_all
            if MOD.search(r['line'] + ' ' + r['desc'])]
    out = {'class': klass, 'unique_raw': len(rows_all), 'unique': len(rows),
           'raw': len(raw),
           'queries': len({r[9] for r in raw}) if raw else 0}
    out['fit_pct'] = (round(len(rows) / len(rows_all) * 100)
                      if rows_all else 0)

    prices = [p for p in (price(r) for r in rows) if p]
    # A full sweep of a class shelf always has a few four-figure items; the
    # median says more about what a shopper actually sees than the maximum.
    out['priced'] = len(prices)
    if prices:
        out['min'] = min(prices)
        out['max'] = max(prices)
        out['median'] = statistics.median(prices)
        out['spread'] = round(max(prices) / min(prices), 2)
        # Percentiles make the "most of the money is in a few parts" claim
        # checkable instead of rhetorical.
        s = sorted(prices)
        out['p90'] = s[int(len(s) * 0.9)]

    cats = {}
    for r in rows:
        cats[kind(r)] = cats.get(kind(r), 0) + 1
    out['categories'] = dict(sorted(cats.items(), key=lambda kv: -kv[1]))

    perf = [r for r in rows if PERF.search(r['line'] + ' ' + r['desc'])]
    out['perf'] = len(perf)
    out['perf_pct'] = round(len(perf) / len(rows) * 100, 1) if rows else 0

    power = [r for r in rows if POWER.search(r['line'] + ' ' + r['desc'])]
    out['power'] = len(power)
    out['power_skus'] = [r['sku'] for r in power][:40]

    # Which of the named models in this class actually have parts. The point of
    # the exercise: how thin the catalogue is for some of them.
    per_model = {}
    for r in rows:
        t = (r['line'] + ' ' + r['desc']).lower()
        for m in model_words:
            if re.search(r'\b' + re.escape(m) + r'\b', t):
                per_model[m] = per_model.get(m, 0) + 1
    out['per_model'] = dict(sorted(per_model.items(), key=lambda kv: -kv[1]))

    # Per-query fitment rate: what fraction of a query's 25 cards genuinely name
    # a model in this class. This is the "search the name and get nothing"
    # finding, measured per class.
    #
    # The bare-name and name+part queries live in SEPARATE capture files, so both
    # have to be loaded or the comparison has one side missing -- which is how an
    # earlier run reported bare_avg as None and still printed a verdict.
    if raw:
        out['fit'] = _fit_table(raw, model_words)
    bare = _load_optional('%s-bare' % klass)
    if bare:
        bfit = _fit_table(bare, model_words)
        out['fit_bare'] = bfit
        # Pool the raw cards rather than averaging per-query percentages:
        # queries return 2 to 25 cards each, so a mean of means lets a 2-card
        # query weigh as much as a 25-card one.
        all_n = sum(n for n, h in [(v[0], v[1]) for v in bfit.values()])
        all_h = sum(v[1] for v in bfit.values())
        out['bare_pct'] = round(all_h / all_n * 100) if all_n else None
        wn = sum(v[0] for v in out['fit'].values())
        wh = sum(v[1] for v in out['fit'].values())
        out['withpart_pct'] = round(wh / wn * 100) if wn else None
    return out


def _fit_table(raw, model_words):
    fits = {}
    for r in raw:
        q, text = r[9], (r[1] + ' ' + r[2]).lower()
        hit = any(re.search(r'\b' + re.escape(m) + r'\b', text)
                  for m in model_words)
        d = fits.setdefault(q, [0, 0])
        d[0] += 1
        if hit:
            d[1] += 1
    return {q: (n, h, round(h / n * 100) if n else 0)
            for q, (n, h) in sorted(fits.items())}


def _load_optional(klass):
    p = os.path.join(DATA, '%s-queries-%s.json' % (klass, DATE))
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []


CLASSES = {
    'family-sedan': ['accord', 'camry', 'altima', 'fusion', 'malibu', 'sonata'],
    'two-door': ['civic', 'mustang', 'camaro', 'challenger', 'brz', 'gt86',
                 'genesis'],
    'sports-car': ['corvette', 'miata', '911', 'supra', '370z'],
    'hot-hatch': ['gti', 'fiesta', 'focus', 'civic', 'veloster', 'wrx'],
    # 'is' is the English word and matches 3 unrelated rows on its own, so the
    # Lexus entry has to be spelled as the model line it is. 'c-class' and
    # 'c class' both appear in titles.
    'luxury-sedan': ['3 series', 'a4', 'c-class', 'c class', 'is 250', 'is 350',
                     'is-f', 'is f'],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--class', dest='klass')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()

    allres = {}
    for k, models in CLASSES.items():
        if a.klass and k != a.klass:
            continue
        try:
            allres[k] = analyse(k, models)
        except FileNotFoundError as e:
            print('missing capture for', k, '-', e)
    if a.json:
        print(json.dumps(allres, indent=2))
        return
    for k, r in allres.items():
        print('=' * 70)
        print('%s: %d unique from %d queries (%d raw rows)' %
              (k, r['unique'], r['queries'], r['raw']))
        if 'median' in r:
            print('  price  min $%.2f  median $%.2f  p90 $%.2f  max $%.2f  (%.1fx)' %
                  (r['min'], r['median'], r['p90'], r['max'], r['spread']))
        print('  perf   %d (%.1f%%)   power-path parts: %d' %
              (r['perf'], r['perf_pct'], r['power']))
        print('  by kind:', r['categories'])
        print('  per model:', r['per_model'])
        if 'bare_avg' in r:
            print('  fitment  bare-name %d%%   name+part %d%%' %
                  (r['bare_avg'], r.get('withpart_avg', 0)))


if __name__ == '__main__':
    main()
