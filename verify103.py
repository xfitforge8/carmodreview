#!/usr/bin/env python3
"""Verify every claim in article 103 against the captured data file.

Article: content/articles/103-intake-fitment-coverage-2019-2026.md

The verifier re-derives each figure from the JSON rather than searching the article for a
number and confirming the number is in the JSON. Comparative claims ("bigger than",
"twice the size") are computed on both sides here.

Two disciplines this file follows, both learned the hard way:

  * No assertion over an empty set. Every population is checked to be non-empty and of the
    expected size before anything is asserted about its members, and a wrong population size
    exits rather than continuing.
  * Every claim about a total is recomputed, not looked up. If the data file and the article
    disagree, this file is what is wrong; the data file is the capture.

Run: python3 verify103.py
"""
import collections
import json
import re
import sys

A = 'content/articles/103-intake-fitment-coverage-2019-2026.md'
SRC = 'content/data/silverado-fitment-2026-12-06.json'
COUNT = 'content/data/count-silverado-fitment-2026-12-06.py'

fails = []
n = 0


def check(ok, msg):
    global n
    n += 1
    if not ok:
        fails.append(msg)


def bail():
    print(f'assertions checked: {n}')
    for f in fails:
        print(f'  FAIL {f}')
    print(f'\n{n - len(fails)} passed, {len(fails)} failed')
    raise SystemExit(1)


raw = open(A, encoding='utf-8').read()
# Strip the YAML block so prose assertions cannot be satisfied by frontmatter text.
body = raw.split('---', 2)[2] if raw.startswith('---') else raw
FLAT = re.sub(r'\s+', ' ', body)
FRONT = raw.split('---')[1] if raw.startswith('---') else ''

d = json.load(open(SRC, encoding='utf-8'))
P = d['products']
N = [p for p in P if p['year_start']]
ERA = [(1999, 2006), (2007, 2013), (2014, 2018), (2019, 2026)]
NEW = set(range(2019, 2027))


def years(p):
    return set(range(p['year_start'], p['year_end'] + 1))


def era_of(a, b):
    for lo, hi in ERA:
        if lo <= a and b <= hi:
            return f'{lo}-{hi}'
    return None


# ---- metadata ---------------------------------------------------------------
check('slug: intake-fitment-coverage-2019-2026' in FRONT, 'slug is the expected one')
check('status: published' in FRONT, 'status is published')
check('published: 2026-12-06' in FRONT, 'published date is the capture date')
check('category: Engine' in FRONT, 'category is Engine')
check('vehicle: truck' in FRONT, 'vehicle is truck')

# ---- population guards ------------------------------------------------------
check(len(P) == 516, f'516 products captured, got {len(P)}')
check(len(N) == 512, f'512 products carry a fitment, got {len(N)}')
check(len(P) - len(N) == 4, f'4 universal products, got {len(P) - len(N)}')
check(len({p['url'] for p in P}) == len(P), 'every product URL is distinct')
check(len({p['n'] for p in P}) == len(P), 'every product position number is distinct')
check(sorted(p['n'] for p in P) == list(range(1, 517)),
      'position numbers run 1..516 with no gaps')
check(len(d['pages']) == 18, f'18 pages captured, got {len(d["pages"])}')
check(sum(1 for p in P if p['page'] == 18) == 6,
      f'page 18 holds the last 6, got {sum(1 for p in P if p["page"] == 18)}')
check(all(sum(1 for p in P if p["page"] == pg) == 30 for pg in range(1, 18)),
      'pages 1-17 hold 30 cards each')
if fails:
    bail()

# ---- the universal four are genuinely universal ------------------------------
universal = [p for p in P if not p['year_start']]
check(len(universal) == 4, f'4 products have no year window, got {len(universal)}')
check(all('Universal' in p['name'] for p in universal),
      'each of the 4 non-dated products says Universal in its title')
ub_brands = sorted(str(p['brand']) for p in universal)
check(ub_brands == ['AEM Induction', 'BLOX Racing', 'BLOX Racing', 'BLOX Racing'],
      f'the 4 universal products are 1 AEM and 3 BLOX Racing, got {ub_brands}')
check('one AEM intake and three BLOX Racing velocity stacks' in FLAT,
      'article names the universal four the way the data does')
check('Universal; Some Adaptation May Be Required' in FLAT,
      'article quotes the universal title text')

# ---- listing text -----------------------------------------------------------
check(d['listing_total'] == 516, f'listing total is 516, got {d["listing_total"]}')
check(d['listing_text'] == 'Showing 1-30 of 516 Cold Air Intakes',
      f'listing text as captured, got {d["listing_text"]!r}')
check(d['category_h1'] == '2019-2026 Chevy Silverado Cold Air Intakes',
      f'category H1 as captured, got {d["category_h1"]!r}')
check(d['pages'][0]['showing'] == 'Showing 1-30 of 516 Cold Air Intakes',
      'page 1 showing string')
check(d['pages'][-1]['showing'] == 'Showing 511-516 of 516 Cold Air Intakes',
      'page 18 showing string')
check('Showing 1-30 of 516 Cold Air Intakes' in FLAT, 'article quotes the listing counter')
check('2019-2026 Chevy Silverado Cold Air Intakes' in FLAT, 'article quotes the H1')

# ---- the headline ratio -----------------------------------------------------
inside = [p for p in N if years(p) <= NEW]
outside = [p for p in N if not years(p) <= NEW]
check(len(inside) == 102, f'102 products fit entirely inside 2019-2026, got {len(inside)}')
check(len(outside) == 410, f'410 products do not, got {len(outside)}')
check(len(inside) + len(outside) == len(N), 'inside + outside covers the 512')
check(round(100 * len(inside) / len(N), 1) == 19.9,
      f'inside share rounds to 19.9%, got {100 * len(inside) / len(N):.2f}')
check(round(100 * len(outside) / len(N)) == 80,
      f'outside share rounds to 80%, got {100 * len(outside) / len(N):.2f}')

check('**102 of those 512 fit inside 2019-2026. The other 410 do' in FLAT,
      'article states 102 of 512 and 410')
check('Only 102 do — 19.9% of the list' in FRONT,
      'the key_fact states 102 and 19.9%')
check('| 2019-2026 | 102 | 19.9% |' in FLAT,
      'the era table states 102 at 19.9%')
check('410 of its 512 fitment-labelled' in FRONT,
      'the key_fact denominator is 512, not 516')
check('80% of the category wearing a heading for the other 20%' in FLAT,
      'article states the 80/20 split')
check('We read all **516**' in FLAT, 'article states 516 read')
check('eighteen listing pages' in FLAT, 'article states 18 pages')

# ---- era buckets ------------------------------------------------------------
c = collections.Counter(era_of(p['year_start'], p['year_end']) for p in N)
for lo, hi in ERA:
    k = f'{lo}-{hi}'
    check(c.get(k, 0) > 0, f'era {k} has at least one product')
check(sum(c.values()) == len(N), 'era buckets cover all 512')
check(all(k is not None for k in c), 'no product falls outside every era bucket')
check(c['2007-2013'] == 203, f'2007-2013 holds 203, got {c["2007-2013"]}')
check(c['2014-2018'] == 133, f'2014-2018 holds 133, got {c["2014-2018"]}')
check(c['2019-2026'] == 102, f'2019-2026 holds 102, got {c["2019-2026"]}')
check(c['1999-2006'] == 74, f'1999-2006 holds 74, got {c["1999-2006"]}')
check(c['2007-2013'] == max(c.values()), '2007-2013 is the largest era')
check(c['1999-2006'] == min(c.values()), '1999-2006 is the smallest era')
check(c['2019-2026'] == sorted(c.values())[1], '2019-2026 is the second-smallest era')
check(abs(c['2007-2013'] / c['2019-2026'] - 2.0) < 0.02,
      f'2007-2013 is ~2x 2019-2026, got {c["2007-2013"] / c["2019-2026"]:.2f}')
# the four table rows, as rows — a bare number elsewhere in the prose is not the table
share = {k: 100 * c[k] / len(N) for k in c}
check(f'| **2007-2013** | **{c["2007-2013"]}** | **{share["2007-2013"]:.1f}%** |' in FLAT,
      'article era table row for 2007-2013')
check(f'| 2014-2018 | {c["2014-2018"]} | {share["2014-2018"]:.1f}% |' in FLAT,
      'article era table row for 2014-2018')
check(f'| 2019-2026 | {c["2019-2026"]} | {share["2019-2026"]:.1f}% |' in FLAT,
      'article era table row for 2019-2026')
check(f'| 1999-2006 | {c["1999-2006"]} | {share["1999-2006"]:.1f}% |' in FLAT,
      'article era table row for 1999-2006')
check('almost exactly twice its size — 203' in FLAT,
      'article states the 203-vs-102 ratio')
check("**2019-2026 is the second-smallest of the site's own four segments" in FLAT,
      'the body names 2019-2026 as the second-smallest segment')
check("second-smallest segment" in FRONT, 'the key_fact names the second-smallest segment')

# ---- windows ----------------------------------------------------------------
windows = collections.Counter((p['year_start'], p['year_end']) for p in N)
check(len(windows) == 26, f'26 distinct year windows, got {len(windows)}')
check(sum(windows.values()) == len(N), 'windows cover all 512')
check('**26 distinct year windows.**' in FLAT or '26 distinct year windows' in FLAT,
      'article states 26 windows')
sub19 = [p for p in N if years(p) <= NEW]
w19 = {(p['year_start'], p['year_end']) for p in sub19}
check(len(w19) == 7, f'2019-2026 splits into 7 windows, got {len(w19)}')
e1418 = [p for p in N if era_of(p['year_start'], p['year_end']) == '2014-2018']
w1418 = {(p['year_start'], p['year_end']) for p in e1418}
check(len(w1418) == 5, f'2014-2018 splits into 5 windows, got {len(w1418)}')
check('into seven windows and 2014-2018 into five' in FLAT,
      'article states 7 and 5 windows')

# the sub-window counts quoted in prose
badge = collections.Counter((p['year_start'], p['year_end']) for p in sub19)
check(badge[(2019, 2026)] == 86, f'86 full 2019-2026 cards, got {badge[(2019, 2026)]}')
check(badge[(2020, 2026)] == 9, f'9 cards badged 2020-2026, got {badge[(2020, 2026)]}')
check(badge[(2019, 2025)] == 2, f'2 cards badged 2019-2025, got {badge[(2019, 2025)]}')
check(badge[(2022, 2026)] == 1, '1 card badged 2022-2026')
check(badge[(2019, 2020)] == 1, '1 card badged 2019-2020')
check(badge[(2019, 2019)] == 1, '1 card badged 2019 only')
check(badge[(2020, 2020)] == 2, '2 cards badged 2020 only')
check(sum(badge.values()) == 102, 'sub-window counts sum to 102')
check('86 are badged the full **2019-2026**' in FLAT, 'article states 86 full-window')
check('9 are badged **2020-2026**' in FLAT, 'article states 9 diesel-offset')
# the 9 must all be Duramax
diesel_sub = [p for p in sub19 if (p['year_start'], p['year_end']) == (2020, 2026)]
check(len(diesel_sub) == 9, f'9 products badged 2020-2026, got {len(diesel_sub)}')
check(all(any('Duramax' in t for t in p['displacements']) for p in diesel_sub),
      'every 2020-2026 card names the Duramax')
check('every one of them a 3.0L Duramax kit' in FLAT,
      'article states the 2020-2026 cards are Duramax')

# ---- no straddling windows --------------------------------------------------
straddle = [p for p in N if era_of(p['year_start'], p['year_end']) is None]
check(len(straddle) == 0, f'no window crosses an era boundary, got {len(straddle)}')
for a, b in ((2006, 2007), (2013, 2014), (2018, 2019)):
    cnt = sum(1 for p in N if p['year_start'] <= a and p['year_end'] >= b)
    check(cnt == 0, f'{cnt} cards cover both {a} and {b}, expected 0')
bridge = [p for p in N if p['year_start'] <= 2008 and p['year_end'] >= 2009]
check(len(bridge) == 9, f'9 cards bridge 2008/2009, got {len(bridge)}')
check(all(p['brand'] == 'Airaid' for p in bridge),
      'every 2008/2009 bridge card is Airaid')
check(all(p['year_start'] == 2007 for p in bridge),
      'every bridging card starts at 2007')
check('| 2008 → 2009 | **9** |' in FLAT, 'article table states 9 for the 2008/2009 boundary')
check('| 2006 → 2007 | **0** |' in FLAT, 'article table states 0 for 2006/2007')
check('| 2013 → 2014 | **0** |' in FLAT, 'article table states 0 for 2013/2014')
check('| 2018 → 2019 | **0** |' in FLAT, 'article table states 0 for 2018/2019')
check('all Airaid modular intake tubes and kits badged 07-13 or 07-09' in FLAT,
      'article names the bridging parts')
check('A 2013 truck and a 2014 truck have literally no shared product' in FLAT,
      'article draws the zero-bridge consequence')

# ---- per-year coverage ------------------------------------------------------
cov = collections.Counter()
for p in N:
    for y in years(p):
        cov[y] += 1
check(set(cov) == set(range(1999, 2027)),
      f'every year 1999-2026 has coverage, missing {sorted(set(range(1999, 2027)) - set(cov))}')
check(min(cov.values()) > 0, 'no model year has zero products')
check(cov[1999] == 49, f'1999 gets 49, got {cov[1999]}')
check(cov[2000] == 49 and cov[2001] == 49 and cov[2002] == 49,
      '1999-2002 all get 49')
check(cov[2003] == 55, f'2003 gets 55, got {cov[2003]}')
check(cov[2004] == 63 and cov[2005] == 63, '2004-2005 get 63')
check(cov[2006] == 64, f'2006 gets 64, got {cov[2006]}')
check(cov[2007] == 78 and cov[2008] == 78, '2007-2008 get 78')
check(cov[2009] == 134, f'2009 gets 134, got {cov[2009]}')
check(cov[2010] == 120, f'2010 gets 120, got {cov[2010]}')
check(cov[2011] == 119 and cov[2012] == 119 and cov[2013] == 119, '2011-2013 get 119')
check(cov[2014] == 126, f'2014 gets 126, got {cov[2014]}')
check(cov[2015] == 121, f'2015 gets 121, got {cov[2015]}')
check(cov[2016] == 118, f'2016 gets 118, got {cov[2016]}')
check(cov[2017] == 120 and cov[2018] == 120, '2017-2018 get 120')
check(cov[2019] == 90, f'2019 gets 90, got {cov[2019]}')
check(cov[2020] == 100, f'2020 gets 100, got {cov[2020]}')
check(cov[2021] == 97, f'2021 gets 97, got {cov[2021]}')
check(all(cov[y] == 98 for y in (2022, 2023, 2024, 2025)), '2022-2025 get 98 each')
check(cov[2026] == 96, f'2026 gets 96, got {cov[2026]}')
check(max(cov, key=lambda y: cov[y]) == 2009, '2009 is the best-served year')
check(min(cov, key=lambda y: cov[y]) == 1999, '1999 is the worst-served year')
check(round(cov[2009] / cov[1999], 2) == 2.73,
      f'2009/1999 is 2.73x, got {cov[2009] / cov[1999]:.2f}')
check('| 1999-2002 | **49** each |' in FLAT, 'article table: 1999-2002 at 49')
check('| **2009** | **134** |' in FLAT, 'article table: 2009 at 134')
check('| 2026 | 96 |' in FLAT, 'article table: 2026 at 96')
check('The best-served model year in this category is 2009, with 134' in FLAT,
      'article states the best-served year')
check('The worst is 1999\nwith 49' in body or 'worst is 1999 with 49' in FLAT,
      'article states the worst-served year')
check('That is a 2.73× spread' in FLAT, 'article states the 2.73x spread')
check('A 2019 truck — the first year the page is named after —\ncan use 90 of the 516'
      in body or 'can use 90 of the 516' in FLAT,
      'article states 2019 gets 90')

# the published coverage table in the data file must equal the re-derived one
cy = {int(k): v for k, v in d['coverage_by_year'].items()}
check(set(cy) == set(cov), 'coverage_by_year keys match the re-derived years')
check(cy == dict(cov), 'coverage_by_year values match the re-derived counts')
check(cy[2009] == 134, f'coverage_by_year says 2009 is 134, got {cy[2009]}')
check(cy[1999] == 49, f'coverage_by_year says 1999 is 49, got {cy[1999]}')

# ---- where the stock sits ---------------------------------------------------
p1 = [p for p in N if p['page'] == 1]
check(len(p1) == 30, f'page 1 has 30 dated products, got {len(p1)}')
p1e = collections.Counter(p['era'] for p in p1)
check(p1e['2019-2026'] == 13, f'page 1 has 13 in-era products, got {p1e["2019-2026"]}')
check(p1e['2014-2018'] == 12, f'page 1 has 12 2014-2018 products, got {p1e["2014-2018"]}')
check(p1e['2007-2013'] == 3, f'page 1 has 3 2007-2013 products, got {p1e["2007-2013"]}')
check(p1e['1999-2006'] == 2, f'page 1 has 2 1999-2006 products, got {p1e["1999-2006"]}')
check(sum(p1e.values()) == 30, 'page 1 era counts sum to 30')
check('| 2019-2026 | 13 |' in FLAT, 'article table: 13 on page 1')
check('| 2014-2018 | 12 |' in FLAT, 'article table: 12 on page 1')
check('| 2007-2013 | 3 |' in FLAT, 'article table: 3 on page 1')
check('| 1999-2006 | 2 |' in FLAT, 'article table: 2 on page 1')

for pg in (11, 12):
    rs = [p for p in N if p['page'] == pg]
    ins = [p for p in rs if years(p) <= NEW]
    check(len(rs) > 0, f'page {pg} has products to test')
    check(len(ins) == 0, f'page {pg} has {len(ins)} in-era products, expected 0')
check('**Page 11 has zero products that fit a 2019-2026 truck.**' in FLAT,
      'article states page 11 is empty of 2019-2026 products')
check('Page 12 also has zero' in FLAT, 'article states page 12 is empty too')

# page-level in-era counts quoted in the prose
per_page = {}
for pg in range(1, 19):
    rs = [p for p in N if p['page'] == pg]
    per_page[pg] = sum(1 for p in rs if years(p) <= NEW)
check(per_page[1] == 13, f'page 1 has 13 in-era products, got {per_page[1]}')
check(per_page[2] == 15, f'page 2 has 15 in-era products, got {per_page[2]}')
check(per_page[4] == 14, f'page 4 has 14 in-era products, got {per_page[4]}')
check(per_page[9] == 1, f'page 9 has 1 in-era product, got {per_page[9]}')
check(per_page[10] == 1, f'page 10 has 1 in-era product, got {per_page[10]}')
check(per_page[2] == max(per_page.values()),
      f'page 2 is the highest in-era page, got {max(per_page.values())}')
check(round(100 * per_page[1] / 30) == 43,
      f'page 1 is 43% in-era, got {100 * per_page[1] / 30:.0f}')
check('Thirteen of thirty, or 43%' in FLAT, 'article states the 43% page-1 share')
check(f'Thirteen of thirty, or {round(100 * per_page[1] / 30)}%' in FLAT,
      'article 43% matches the computed page-1 share')
check('page two is 15 of' in FLAT, 'article states page two holds 15')
check(f'page two is {per_page[2]} of' in FLAT, 'article page-two figure matches the capture')
check('30, page four is 14' in FLAT, 'article states page four holds 14')
check(f'30, page four is {per_page[4]}' in FLAT, 'article page-four figure matches the capture')
check('Page 9 and page 10 have one apiece' in FLAT,
      'article states pages 9 and 10 hold one each')

w78 = [p for p in N if (p['year_start'], p['year_end']) == (2007, 2008)]
check(len(w78) == 69, f'69 cards badged 07-08, got {len(w78)}')
check(min(p['n'] for p in w78) == 46, f'first 07-08 card is #46, got {min(p["n"] for p in w78)}')
check(min(p['page'] for p in w78) == 2, f'first 07-08 card is on page 2, got {min(p["page"] for p in w78)}')
check(sum(1 for p in N if p['page'] == 1 and p['year_start'] == 2007) == 0,
      'no 07-08 card on page 1')
check('product number **46**, on page\ntwo' in body or 'product number **46**' in FLAT,
      'article states #46')
check('there are none at all on page one' in FLAT, 'article states none on page 1')

w913 = [p for p in N if (p['year_start'], p['year_end']) == (2009, 2013)]
check(len(w913) == 113, f'113 cards badged 09-13, got {len(w913)}')

# ---- the era tabs -----------------------------------------------------------
# the tab list the page renders, before any of the loading test below
et = d['era_tabs']
check(len(et) == 4, f'4 era tabs listed on the page, got {len(et)}')
check([t['label'] for t in et] == ['2019-2026', '2014-2018', '2007-2013', '1999-2006'],
      'the four tab labels, in page order')
check(len({t['url'] for t in et}) == 4, 'each era tab has its own URL')
check(len({t['h1'] for t in et}) == 4, 'each era tab has its own H1')
for t in et:
    check(t['h1'] == f'{t["label"]} Chevy Silverado Cold Air Intakes',
          f'{t["label"]} tab H1')
    check(f'| {t["label"]} | `{t["h1"]}` |' in FLAT,
          f'article tab table row for {t["label"]}')

tabs = d['era_tab_test']
check(len(tabs['intake']) == 4, f'4 intake era tabs recorded, got {len(tabs["intake"])}')
for lbl, h1 in (('2019-2026', '2019-2026 Chevy Silverado Cold Air Intakes'),
                ('2014-2018', '2014-2018 Chevy Silverado Cold Air Intakes'),
                ('2007-2013', '2007-2013 Chevy Silverado Cold Air Intakes'),
                ('1999-2006', '1999-2006 Chevy Silverado Cold Air Intakes')):
    check(tabs['intake'][lbl]['h1'] == h1, f'{lbl} tab H1 is {h1!r}')
    check(tabs['intake'][lbl]['chip'] == f'{lbl} Selected',
          f'{lbl} tab chip reads {lbl} Selected')
    check(tabs['intake'][lbl]['showing'] == 'Showing 1-30 of 516 Cold Air Intakes',
          f'{lbl} tab still shows 516')
    check(tabs['intake'][lbl]['cards'] == 30, f'{lbl} tab renders 30 cards')
check(tabs['intake_same_30_products_on_every_tab'] is True,
      'the four intake tabs return the same 30 products')
check(len({v['h1'] for v in tabs['intake'].values()}) == 4,
      'the four H1s are four different strings')
check(len({v['showing'] for v in tabs['intake'].values()}) == 1,
      'the four listing counters are one identical string')
check('The H1 changes. The selected-era chip changes. The\ncanonical link changes. The product grid does not.'
      in body or 'The H1 changes.' in FLAT,
      'article describes the H1/chip/canonical changing and the grid not')

check(len(tabs['exhaust']) == 3, f'3 exhaust era tabs recorded, got {len(tabs["exhaust"])}')
for lbl in ('2019-2026', '2007-2013', '1999-2006'):
    check(tabs['exhaust'][lbl]['showing'] == 'Showing 1-30 of 2,262 Exhaust',
          f'exhaust {lbl} tab shows 2,262')
    check(tabs['exhaust'][lbl]['cards'] == 30, f'exhaust {lbl} tab renders 30 cards')
check(tabs['exhaust']['2007-2013']['h1'] == '2007-2013 Chevy Silverado Exhaust',
      'exhaust 2007-2013 H1')
check(tabs['exhaust']['1999-2006']['h1'] == '1999-2006 Chevy Silverado Exhaust',
      'exhaust 1999-2006 H1')
check('30 of 30' in tabs['exhaust_product_set_overlap'],
      'the exhaust tabs share all 30 products')
check('Showing 1-30 of 2,262 Exhaust' in FLAT, 'article quotes the exhaust counter')
for lbl in ('2007-2013', '1999-2006'):
    check(f'`{tabs["exhaust"][lbl]["h1"]}`' in FLAT, f'article quotes the {lbl} exhaust H1')
check('positions 22 and 23' in FLAT, 'article states the swapped positions')
check('not an intake quirk' in FLAT, 'article says the tab behaviour is not intake-only')
check('**Every one returned the same 30 products, in the same order, and the\n'
      'same total: "Showing 1-30 of 516".**' in body,
      'article states the four tabs each returned the same 30 products')
check('read the grid\nthree times on each page' in body or 'three times on each page' in FLAT,
      'article states the three-read method')

# ---- brands and reviews -----------------------------------------------------
nobrand = [p for p in P if not p['brand']]
check(len(nobrand) == 73, f'73 products publish no brand, got {len(nobrand)}')
check(len(P) - len(nobrand) == 443, f'443 do name a brand, got {len(P) - len(nobrand)}')
hps = [p for p in nobrand if p['url'].rsplit('/', 1)[-1].startswith('hps-')]
check(len(hps) == 36, f'36 of the unbranded have an hps- slug, got {len(hps)}')
check(sum(1 for p in P if p['brand'] and p['url'].rsplit('/', 1)[-1].startswith('hps-')) == 0,
      'no branded product has an hps- slug')
check('73 of the 516 products publish no brand' in FLAT, 'article states 73 unbranded')
check('36 of the 73 have' in FLAT, 'article states the 36 hps- slugs')
check('the other 443 name their\nmanufacturer' in body or '443' in FLAT,
      'article states 443 name a manufacturer')

norev = [p for p in P if p['reviews'] is None]
check(len(norev) == 26, f'26 products publish no review count, got {len(norev)}')
check(len(P) - len(norev) == 490, f'490 publish one, got {len(P) - len(norev)}')
total_rev = sum(p['reviews'] for p in P if p['reviews'] is not None)
check(total_rev == 334719, f'reviews total 334,719, got {total_rev}')
check('26 of the 516 publish no review count' in FLAT, 'article states 26 without reviews')
check('334,719' in FLAT, 'article states the review total')

# ---- engine tokens ----------------------------------------------------------
v8 = [p for p in N if 'V8' in p['displacements']]
check(len(v8) == 39, f'39 cards name a bare V8, got {len(v8)}')
hy = [p for p in N if '6.0L Hybrid' in p['displacements']]
check(len(hy) == 4, f'4 cards name the 6.0L Hybrid, got {len(hy)}')
check(not (set(id(p) for p in v8) & set(id(p) for p in hy)),
      'the V8 cards and the Hybrid cards do not overlap')
check('39 cards are like that, plus 4 labelled `6.0L Hybrid`' in FLAT,
      'article states 39 bare V8 and 4 hybrid')

# ---- the correction ---------------------------------------------------------
check(len([p for p in N if p['page'] == 1 and p['year_start'] == 2007]) == 0,
      'page 1 contains no 07-08 card, which is what the wrong early pass saw')
check(len(w78) == 69, f'the category contains 69 07-08 cards, got {len(w78)}')
check('read page one and concluded there were no 2007-2008 kits at' in FLAT,
      'article records the page-one-only mistake')
check('the category contains 69 of them' in FLAT, 'article states the 69')
check('correction' in d.get('notes', {}),
      'the data file records the correction in its notes')
check('69 of the 516 cards are 07-08 kits' in d['notes']['correction'],
      'the correction note states 69, matching the re-derived count')
check(str(len(w78)) in d['notes']['correction'],
      'the correction note count is the count this verifier derives')

# ---- honesty and provenance -------------------------------------------------
check('**We did not fit, drive or test any of these intakes.**' in FLAT,
      'article says nothing here was fitted, driven or tested')
check('We did not open 516 product' in FLAT,
      'article says the product pages were not opened')
check('Why they are built that way is' in FLAT,
      'article declines to state retailer intent')
check('`content/data/silverado-fitment-2026-12-06.json`' in FLAT,
      'article cites the capture file')
check('`content/data/count-silverado-fitment-2026-12-06.py`' in FLAT,
      'article cites the count script')
check('**6 December 2026**' in body, 'article states the capture date in bold')
check(body.count('**6 December 2026**') == 2,
      f'the bold capture date appears at both citations, got {body.count("**6 December 2026**")}')
for wrong in ('5 December 2026', '7 December 2026', '2026-12-05'):
    check(wrong not in raw, f'no stale date {wrong!r} anywhere in the article')
check(d['captured'] == '2026-12-06',
      f'the capture date in the file is 2026-12-06, got {d["captured"]!r}')
check('6 December 2026' in FRONT, 'frontmatter repeats the capture date')

# ---- no forbidden content ---------------------------------------------------
check('commission' not in FLAT.lower(), 'no commission language')
check('affiliate' not in FLAT.lower(), 'no affiliate language')
check('adsense' not in FLAT.lower(), 'no AdSense language')
for bad in ('$', 'USD'):
    # no price is quoted anywhere in this article
    hits = re.findall(r'\$\d', FLAT)
    check(not hits, f'no price is quoted, found {hits}')

# ---- the count script must reproduce the figures ----------------------------
import subprocess
r = subprocess.run([sys.executable, COUNT], capture_output=True, text=True)
check(r.returncode == 0, f'the count script runs clean (rc={r.returncode})')
out = r.stdout
for line in ('cards captured: 516',
             'cards with a fitment parenthetical: 512',
             'cards that fit entirely inside 2019-2026: 102',
             'distinct year windows: 26',
             '  2007-2013: 203  (39.65%)',
             '  2019-2026: 102  (19.92%)',
             'best-served year: 2009 with 134',
             'worst-served year: 1999 with 49',
             'ratio: 2.73x',
             'cards badged 07-08: 69',
             'first 07-08 card is number: 46 (page 2)',
             'cards whose window crosses an era boundary: 0'):
    check(line in out, f'count script prints {line!r}')

# ---- close ------------------------------------------------------------------
print(f'assertions checked: {n}')
for f in fails:
    print(f'  FAIL {f}')
print(f'\n{n - len(fails)} passed, {len(fails)} failed')
sys.exit(1 if fails else 0)