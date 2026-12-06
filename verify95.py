#!/usr/bin/env python3
"""Re-derive every figure in article 95 from the raw TSV.

The article's thesis is measured, not asserted: it says eight of fifteen review-count
groups are shared by distinct products and seven are not. Both halves are recomputed
here from the TSV, along with every price pair the prose names, so that a change to
the data file or a hand-edited figure breaks the build instead of shipping.

Names in the article are short ("Rancho RS5000X"); names in the TSV are the full
retail listing titles ("Rancho RS5000X Rear Shock for Stock Height"). Rows are
therefore matched by prefix, never by invented aliases.
"""
import csv
import re
import sys
from collections import defaultdict

ART = 'content/articles/95-silverado-shock-review-count-shared.md'
TSV = 'content/data/suspension-dampers-2026-12-01.tsv'

fails = 0
checks = 0


def check(cond, msg):
    global fails, checks
    checks += 1
    if not cond:
        fails += 1
        print(f'  FAIL: {msg}')


def num(s):
    return float(str(s).replace(',', '').replace('$', ''))


src = open(ART, encoding='utf-8').read()
en = src.split('## EN')[1].split('## Sources')[0]
rows = list(csv.DictReader(open(TSV, encoding='utf-8'), delimiter='\t'))


def find(prefix):
    """Rows whose product name starts with prefix. Duplicates are real (two SKUs)."""
    return [r for r in rows if r['product'].startswith(prefix)]


def prices(prefix):
    return sorted({num(r['price_usd']) for r in find(prefix)})


def review_counts(prefix):
    return sorted({r['reviews'] for r in find(prefix)})


# ---- pooled review counts, recomputed ---------------------------------------
by_count = defaultdict(set)
for r in rows:
    by_count[r['reviews']].add(r['product'])

shared = {c: n for c, n in by_count.items() if len(n) > 1}
unshared = {c: n for c, n in by_count.items() if len(n) == 1}
groups = len(by_count)
print(f'{len(rows)} rows, {len({r["product"] for r in rows})} distinct names, '
      f'{groups} count groups; shared={len(shared)} unshared={len(unshared)}')

check(groups == 15, f'expected 15 count groups, got {groups}')
check(len(shared) == 8, f'expected 8 shared groups, got {len(shared)}')
check(len(unshared) == 7, f'expected 7 unshared groups, got {len(unshared)}')
for lit in ('**Eight of those groups', 'Seven of the fifteen'):
    check(lit in en, f'prose is missing the count claim {lit!r}')
check('fifteen distinct review-count groups' in en, 'the fifteen-group total is missing')

# The seven unshared groups must be exactly the products the article names.
UNSHARED_WANT = {
    'Front and Rear Shock Absorbers',
    'Rough Country Vertex Adjustable Rear Shocks',
    'Eibach Pro-Truck Sport Adjustable Front Shock',
    'Bilstein B8 5100 Series Front Shock for 0 to 1.85-Inch Lift',
    'Bilstein B8 5100 Series Rear Shock for 0 to 2-Inch Lift',
    'Bilstein B8 5100 Series Front Shock for 0 to 2.50-Inch Lift',
    'Rancho RS9000XL Rear Shock for Stock Height',
}
got = {n for names in unshared.values() for n in names}


def _covered(want):
    return [g for g in got if g.startswith(want)]


missing = [w for w in UNSHARED_WANT if not _covered(w)]
unexpected = [g for g in got if not any(g.startswith(w) for w in UNSHARED_WANT)]
check(not missing and not unexpected,
      f'unshared set mismatch; unexpected={unexpected}, missing={missing}')

# ---- the four shared pairs the article tabulates ------------------------------
PAIRS = [
    ('369', 'Rough Country Suspension Premium N3', 107.96, 'Rough Country Suspension M1 Monotube', 161.96, None, None),
    ('73', 'Mammoth Trail Series Rear Shocks', 147.99, 'Mammoth Trail Series Premium Monotube', 191.99, None, None),
    ('93', 'Eibach Pro-Truck Sport Rear Shock', 149.00, 'Eibach Pro-Truck Rear Reservoir', 290.00, None, None),
    ('292', 'Rancho RS5000X Rear Shock', 70.30, 'Rancho RS9000XL Rear Shock', 158.13, None, None),
]
for count, a, pa, b, pb, _, _ in PAIRS:
    check(count in {r['reviews'] for r in find(a)}, f'{a}: no {count}-review row')
    check(count in {r['reviews'] for r in find(b)}, f'{b}: no {count}-review row')
    check(pa in prices(a), f'{a}: price {pa} not in {prices(a)}')
    check(pb in prices(b), f'{b}: price {pb} not in {prices(b)}')
    for lit in (f'${pa:,.2f}', f'${pb:,.2f}', count):
        check(lit in en, f'prose missing {lit!r} for the {count} pair')

# The RS9000XL genuinely has two SKUs at two prices with two different counts. The
# article's 292 refers to the $158.13 one; the $143.76 one carries 189.
check(prices('Rancho RS9000XL Rear Shock') == [143.76, 158.13],
      f'RS9000XL should have two SKUs, got {prices("Rancho RS9000XL Rear Shock")}')
check(review_counts('Rancho RS9000XL Rear Shock') == ['189', '292'],
      f'RS9000XL counts should be 189/292, got {review_counts("Rancho RS9000XL Rear Shock")}')

# ---- the Belltech six --------------------------------------------------------
bell = [r for r in rows if r['product'].startswith('Belltech')]
bell_prices = sorted({num(r['price_usd']) for r in bell})
print(f'Belltech: {len(bell)} rows, counts {set(r["reviews"] for r in bell)}, ${bell_prices[0]}-${bell_prices[-1]}')
check(len(bell) == 6, f'expected 6 Belltech listings, found {len(bell)}')
check({r['reviews'] for r in bell} == {'156'}, 'Belltech counts should all be 156')
check(bell_prices[0] == 71.95 and bell_prices[-1] == 399.51,
      f'Belltech range should be 71.95-399.51, got {bell_prices[0]}-{bell_prices[-1]}')
for lit in ('156', '$71.95', '$399.51', '$287.82'):
    check(lit in en, f'Belltech figure {lit!r} missing from prose')

# ---- the Bilstein exception --------------------------------------------------
print(f'Bilstein rear {review_counts("Bilstein B8 5100 Series Rear Shock")}, '
      f'front {review_counts("Bilstein B8 5100 Series Front Shock")}')
check(review_counts('Bilstein B8 5100 Series Rear Shock') == ['833'], 'rear Bilstein should be 833')
check(review_counts('Bilstein B8 5100 Series Front Shock') == ['63', '834'],
      'front Bilsteins should be 63 and 834')
for lit in ('833', '834', '63', '37', '26'):
    check(lit in en, f'Bilstein/Vertex/Eibach figure {lit!r} missing from prose')
# The 13x gap claim: verify the ratio the prose states.
check(834 / 63 >= 13.0, f'834/63 = {834/63:.1f}, prose says 13x')
# 13× recurs in the frontmatter key_fact and the EN body, so an `in` test passes while
# one of the two is wrong. Pin the exact count.
check(src.count('13×') == 2, f'"13×" appears {src.count("13×")} times, expected 2')
check('12×' not in src, 'superseded 12x ratio present')

# The headline is the strongest claim in the article and appears twice (title + H1).
check(src.count('A $107.96 Rough Country N3 and a $161.96 M1 Monotube') == 2,
      'title.en + H1 should both carry the corrected headline')
check('Twin-Tube and a $161.96 Monotube' not in src,
      'the retracted headline construction claim is back')

# ---- the EN table ------------------------------------------------------------
tbl = re.findall(r'^\| ([^|]+?) \| [^|]+?\*\*\$([\d,]+\.\d\d)\*\* \| [^|]+?'
                 r'\*\*\$([\d,]+\.\d\d)\*\* \| \*\*([\d,]+)\*\* \|$', en, re.M)
print(f'family table rows parsed: {len(tbl)}')
check(len(tbl) == 4, f'expected the four-row family table, parsed {len(tbl)}')
for family, p_cheap, p_dear, count in tbl:
    check(count in shared, f'{family}: {count} reviews is not a shared count')
    for price in (p_cheap, p_dear):
        check(any(abs(num(r['price_usd']) - num(price)) < 0.005 for r in rows),
              f'{family}: price ${price} is not in the TSV')
    check(num(p_cheap) < num(p_dear), f'{family}: cheaper column is not cheaper')
    # the two rows the article calls by name must actually share this count
    named = [r for r in rows if r['reviews'] == count]
    check(len({r['product'] for r in named}) > 1,
          f'{family}: count {count} is not shared in the data')

# ---- literals that appear more than once ------------------------------------
# Several figures recur in the frontmatter and the EN body. An `in` test passes when
# only one of them is edited, which is how a half-applied figure survives a build.
# These are pinned by count across the whole file instead. The site is English-only:
# the KR and ES sections were removed on 2 December 2026, so these counts are now
# what the English text alone carries.
PINNED = {
    'fifteen': 4,        # seo_desc x1, key_fact x1, EN x2
    '**156 reviews**': 1,
    '**$399.51**': 2,    # EN x1, fun_fact x1
    '**63**': 2,         # EN x1, fun_fact x1
    '**833**': 1,
    '**834**': 2,        # EN x1, fun_fact x1
}
for lit, want in PINNED.items():
    got = src.count(lit)
    check(got == want, f'{lit!r} appears {got} times, expected {want}')

# The superseded Belltech price must be absent everywhere, not merely rare.
check('$499.51' not in src, 'superseded Belltech price present')

# ---- house style -------------------------------------------------------------
check('## Sources' in src, 'missing ## Sources')
# The site publishes one language. Leftover KR/ES sections would be 645 KB of
# unreviewed translation that no page renders, and a stale copy of every figure.
for gone in ('## KR', '## ES'):
    check(gone not in src, f'{gone} section should have been removed')
check('commission' not in src.lower(), 'commission language must not appear')
check('may earn' not in src.lower(), 'affiliate disclosure must not appear')
_m = re.search(r'^status:\s*(\S+)\s*$', src, re.M)
check(_m is not None and _m.group(1) in ('draft', 'published'), 'bad status')
check(re.search(r'^slug:\s*silverado-shock-review-count-shared\s*$', src, re.M) is not None,
      'slug missing or wrong')
check(re.search(r'^vehicle:\s*truck\s*$', src, re.M) is not None, 'vehicle should be truck')
check(re.search(r'^category:\s*Suspension\s*$', src, re.M) is not None, 'category should be Suspension')
for lit in ('1 December 2026', 'americantrucks.com/silverado-shocks-struts-2019.html',
            'suspension-dampers-2026-12-01.tsv'):
    check(lit in src, f'{lit!r} missing from sources')
check('## EN' in src, 'missing ## EN')
check(src.count('## EN') == 1, f"## EN appears {src.count('## EN')} times, expected 1")
# No frontmatter key may still carry a retired translation.
for key in ('  kr:', '  es:'):
    check(key not in src, f'retired frontmatter key {key!r} present')

# Every superseded figure from the first draft must be gone.
for stale in ('Every review count on the first page', 'Every single review count'):
    check(stale not in src, f'superseded overstatement still present: {stale!r}')

# ---- the retracted construction claim ----------------------------------------
# The first draft said the N3 "is a twin-tube ... and the brand's own listing says so".
# The N3's description never names any construction: no "twin-tube", no "monotube".
# Only two of thirty pages say twin-tube (both Rancho RS5000X), and neither is in the
# Rough Country family, so any twin-tube attribution to the N3 or to Mammoth is a
# fabrication the article must not carry.
specs = list(csv.DictReader(open('content/data/shock-spec-fields-2026-12-01.tsv',
                                 encoding='utf-8'), delimiter='\t'))
n3 = [r for r in specs if 'Premium N3' in r['product']]
check(len(n3) == 1, f'expected one N3 row, got {len(n3)}')
check(n3 and not n3[0]['prose_mono_phrase'] and not n3[0]['prose_twin_phrase'],
      'N3 page names a construction, so the retraction is wrong')
twins = [r for r in specs if r['prose_twin_phrase']]
check(len(twins) == 2, f'expected exactly 2 twin-tube pages, got {len(twins)}')
check(all('RS5000X' in r['product'] for r in twins),
      'a page outside the RS5000X pair claims twin-tube')
mons = [r for r in specs if r['prose_mono_phrase']]
check(len(mons) == 14 and 'Premium N3' not in ''.join(r['product'] for r in mons),
      'N3 must not be counted as stating monotube')
for stale in ('N3 is a twin-tube', 'N3 twin-tube', 'twin-tube', '트윈튜브', 'doble tubo'):
    check(stale not in src, f'retracted construction claim still present: {stale!r}')
# The Mammoth pair is monotube on both sides, so the article must not call one of them
# a bare "Trail Series" while implying a construction difference.
mam = [r for r in specs if r['product'].startswith('Mammoth Trail Series Rear')
       or r['product'].startswith('Mammoth Trail Series Premium')]
check(len(mam) == 2 and all(r['prose_mono_phrase'] for r in mam),
      'both Mammoth listings should state monotube')
# The article must make that comparison explicitly, in all three languages: it is the
# one pair where the two prices buy identical stated construction.
check('Mono Tube Gas Pressure Design' in src,
      'the Mammoth same-construction comparison is missing')
# $44.00 is the stated price gap; recompute it rather than trusting the prose.
mam_prices = sorted({num(r['price_usd']) for r in mam})
check(len(mam_prices) == 2, f'expected two Mammoth prices, got {mam_prices}')
check(abs((mam_prices[1] - mam_prices[0]) - 44.00) < 0.005,
      f'Mammoth gap is {mam_prices[1]-mam_prices[0]:.2f}, prose says $44.00')
# The gap is stated once, in the English body. A count pins it: an `in` test would
# pass if the sentence moved into the frontmatter and the body lost it.
check(src.count('$44.00') == 1, f'$44.00 should appear once, found {src.count("$44.00")}')
check('44,00' not in src, 'Spanish decimal format should be gone')
for stale in ('$40.00', '40,00 ', '$45.00'):
    check(stale not in src, f'superseded Mammoth gap {stale!r} present')
# The clause that carries the point must survive: dropping it leaves the paragraph
# asserting the same construction but no longer saying the count cannot judge it.
check('earns its premium' in src, 'the Mammoth premium clause was dropped')

words = [w for w in re.sub(r'[#|]', ' ', en).split() if w]
check(900 <= len(words) <= 2100, f'EN prose is {len(words)} words')

print(f'\n{checks} assertions, {fails} failures')
sys.exit(1 if fails else 0)
