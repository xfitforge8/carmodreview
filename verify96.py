#!/usr/bin/env python3
"""Re-derive every figure in article 96 from the raw spec capture.

Article 96's claims are all countable: how many listings call themselves adjustable,
how many name a construction, how many spec fields exist, and how far the lift field
drifts from the title. Every one is recomputed here from
content/data/shock-spec-fields-2026-12-01.tsv. If the article and the file disagree, the
build fails.
"""
import csv
import re
import sys
from collections import Counter

ART = 'content/articles/96-silverado-shock-spec-field-wrong.md'
TSV = 'content/data/shock-spec-fields-2026-12-01.tsv'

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

check(len(rows) == 30, f'expected 30 rows, got {len(rows)}')


def find(sub):
    return [r for r in rows if sub.lower() in r['product'].lower()]


def prices(sub):
    return sorted({num(r['price_usd']) for r in find(sub)})


# ---- the Shock Type field ----------------------------------------------------
types = Counter(r['spec_shock_type'] for r in rows)
print(f'Shock Type: {dict(types)}')
check(types['Non-Adjustable'] == 26, f"expected 26 Non-Adjustable, got {types['Non-Adjustable']}")
check(types['Adjustable'] == 4, f"expected 4 Adjustable, got {types['Adjustable']}")

adj = [r for r in rows if r['spec_shock_type'] == 'Adjustable']
adj_prices = sorted(num(r['price_usd']) for r in adj)
print(f'Adjustable: {[f"${p:.2f}" for p in adj_prices]}')
for p in (899.95, 159.00, 184.80, 143.76):
    check(p in adj_prices, f'the {p:.2f} listing should be flagged Adjustable')
check(len(adj) == 4, f'expected four Adjustable listings, got {len(adj)}')

na = [num(r['price_usd']) for r in rows if r['spec_shock_type'] == 'Non-Adjustable']
print(f'Non-Adjustable span: ${min(na):.2f}-${max(na):.2f}')
check(min(na) == 70.30 and max(na) == 399.51,
      f'Non-Adjustable span should be 70.30-399.51, got {min(na)}-{max(na)}')
for lit in ('$70.30 to $399.51', '$899.95', '$159.00', '$184.80'):
    check(lit in en, f'figure {lit!r} missing from EN prose')
# The prose counts must equal the computed counts. Without these, changing "26" to "25"
# in the sentence leaves the data check green and the article wrong.
n_na, n_adj = types['Non-Adjustable'], types['Adjustable']
check(f'Twenty-six of the thirty listings' in en and n_na == 26,
      'the Non-Adjustable count sentence is missing')
check(f'Four read `Adjustable`' in en and n_adj == 4,
      'the Adjustable count sentence is missing')
check('Twenty-five of the thirty' not in en, 'superseded Non-Adjustable count present')
check('Five read `Adjustable`' not in en, 'superseded Adjustable count present')

# ---- the RS9000XL two-listing contradiction ----------------------------------
rs = find('RS9000XL')
check(len(rs) == 2, f'expected 2 RS9000XL listings, got {len(rs)}')
by_price = {num(r['price_usd']): r for r in rs}
check(set(by_price) == {143.76, 158.13}, f'RS9000XL prices wrong: {sorted(by_price)}')
cheap, dear = by_price[143.76], by_price[158.13]
check(dear['spec_shock_type'] == 'Non-Adjustable', 'the $158.13 RS9000XL must read Non-Adjustable')
check(cheap['spec_shock_type'] == 'Adjustable', 'the $143.76 RS9000XL must read Adjustable')
for lit in ('$158.13', 'Nine Position Manually Adjustable Ride Control',
            'Nine Levels Of Performance With Adjustable Knob'):
    check(lit in src, f'RS9000XL contradiction detail {lit!r} missing')
# The table is the article's central evidence. Parse it and compare cell by cell,
# so swapping Non-Adjustable and Adjustable cannot pass.
_t = re.findall(r'^\| RS9000XL, ([\d–-]+) truck \| \*\*\$([\d,\.]+)\*\* \| '
                r'\*\*([A-Za-z-]+)\*\* \|', en, re.M)
check(len(_t) == 2, f'expected 2 rows in the RS9000XL table, parsed {len(_t)}')
for _yr, _price, _flag in _t:
    _p = num(_price)
    _row = by_price.get(_p)
    check(_row is not None, f'RS9000XL table names ${_price}, not a real price')
    if _row:
        check(_row['spec_shock_type'] == _flag,
              f'RS9000XL ${_price}: table says {_flag}, data says '
              f"{_row['spec_shock_type']}")

# ---- the spec field set -------------------------------------------------------
fcounts = Counter(r['spec_field_count'] for r in rows)
print(f'spec field counts: {dict(fcounts)}')
check(fcounts['3'] == 29, f"expected 29 pages with 3 spec fields, got {fcounts['3']}")
check(fcounts['2'] == 1, f"expected 1 page with 2 spec fields, got {fcounts['2']}")
# The column set itself proves no construction field exists: there is no column that
# could hold one, so the claim is structural rather than counted.
COLS = set(rows[0])
check(not any('construct' in c or c in ('bore', 'reservoir') for c in COLS),
      'a construction column appeared in the TSV')
check('exactly three' in en.replace('\n', ' '), 'the three-field claim is missing')

# ---- construction disclosure --------------------------------------------------
mono = [r for r in rows if r['prose_mono_phrase']]
twin = [r for r in rows if r['prose_twin_phrase']]
neither = [r for r in rows if not r['prose_mono_phrase'] and not r['prose_twin_phrase']]
both = [r for r in rows if r['prose_mono_phrase'] and r['prose_twin_phrase']]
print(f'monotube={len(mono)} twin={len(twin)} neither={len(neither)} both={len(both)}')
check(len(both) == 0, f'{len(both)} pages state both constructions')
check(len(mono) == 14, f'expected 14 monotube pages, got {len(mono)}')
check(len(twin) == 2, f'expected 2 twin-tube pages, got {len(twin)}')
check(len(neither) == 14, f'expected 14 pages stating neither, got {len(neither)}')
check(all('RS5000X' in r['product'] for r in twin),
      'both twin-tube pages should be the RS5000X pair')
stated = len(mono) + len(twin)
check(stated == 16, f'{stated} pages state a construction, not 16')
# The prose must name both halves, and name them correctly.
flat = en.replace('\n', ' ')
check('Sixteen of 30 pages state a construction' in flat,
      'the sixteen-page disclosure total is missing or wrong')
check('Fourteen of 30 state neither' in flat,
      'the fourteen-page silence total is missing or wrong')
check('fourteen say monotube' in flat.lower() or 'Fourteen say monotube' in flat,
      'the monotube/twin split is not stated')

# ---- the lift field drift -----------------------------------------------------
def norm(s):
    """Reduce a lift/drop range to its numbers only, so '2 to 5-Inch Drop' == '2 to 5'."""
    s = str(s).lower().replace('for ', '').replace('inch', '')
    s = s.replace('lift', '').replace('drop', '').replace('-', ' ')
    return re.sub(r'\s+', ' ', s).strip()


def title_range(name):
    """The numeric range in the product title, or None. Type (Lift/Drop) is ignored:
    the same numbers describe the same fitment window either way."""
    m = re.search(r'for\s+([\d.]+(?:\s*(?:to|-)\s*[\d.]+)?)-Inch\s+(Lift|Drop)', name)
    return m.group(1) if m else None


agree = disagree = nolift = 0
drift = []
for r in rows:
    t = title_range(r['product'])
    if not t:
        nolift += 1
        continue
    if norm(t) == norm(r['spec_lift_height']):
        agree += 1
    else:
        disagree += 1
        drift.append((r, t, r['spec_lift_height']))

print(f'lift: title has a range on {30-nolift}, numbers agree on {agree}, disagree on {disagree}')
for r, t, sp in drift:
    print(f'   drift ${r["price_usd"]:>7s}: title {t:16s} field {sp}')
check(nolift == 9, f'expected 9 listings with no lift range in title, got {nolift}')
check(agree == 17, f'expected 17 numeric agreements, got {agree}')
check(disagree == 4, f'expected 4 numeric disagreements, got {disagree}')

# Direction-label drift: a lowering kit whose field says "Lift". This is a distinct
# defect from a numeric mismatch and must be counted separately.
label_bad = []
for r in rows:
    m = re.search(r'for\s+[\d.]+(?:\s*to\s*[\d.]+)?-Inch\s+(Lift|Drop)', r['product'])
    if m and m.group(1) == 'Drop' and 'lift' in r['spec_lift_height'].lower():
        label_bad.append(r)
print(f'drop-labelled-as-lift: {len(label_bad)}')
check(len(label_bad) == 2, f'expected 2 drop-as-lift listings, got {len(label_bad)}')
check(all('Belltech' in r['product'] for r in label_bad),
      'the drop-as-lift listings should both be Belltech')
total_bad = disagree + len(label_bad)
check(total_bad == 6, f'expected 6 total lift-field defects, got {total_bad}')

flat_en = en.replace('\n', ' ')
for lit in ('Seventeen of the twenty-one', '0 to 5-Inch Lift', '5 to 7-Inch Lift'):
    check(lit in flat_en, f'lift-drift detail {lit!r} missing from EN prose')
# "six of the" is a substring of "twenty-six of the", which is how the mutation from six
# to five slipped through. Match the whole clause.
check(re.search(r'title on six of the twenty-one', flat_en) is not None,
      'the six-defect lift count is missing or wrong')
check(re.search(r'on five of the twenty-one', flat_en) is None,
      'superseded five-defect lift count present')
check(flat_en.lower().count('lowering') >= 2,
      f"the article should explain the lowering-kit defect twice, found "
      f"{flat_en.lower().count('lowering')}")

# The FOX contradiction: title says 0 to 2, field says 2.50 to 4.
fox = [r for r in rows if 'for-0-to-2-inch-lift' in r['source_url']]
check(len(fox) == 1, f'expected the one FOX 0-2 listing, got {len(fox)}')
if fox:
    check(fox[0]['spec_lift_height'] == '2.50 to 4-Inch Lift',
          f"FOX field should read 2.50 to 4, got {fox[0]['spec_lift_height']}")
    check(title_range(fox[0]['product']) == '0 to 2', 'FOX title should say 0 to 2')
check('2.50 to 4-Inch Lift' in en, 'the FOX lift contradiction is not stated in the body')

# The Bilstein 1.85 vs 1.75 contradiction.
bil = [r for r in rows if 'for-0-to-185-inch-lift' in r['source_url']]
check(len(bil) == 1, f'expected the one Bilstein 1.85 listing, got {len(bil)}')
if bil:
    check(bil[0]['spec_lift_height'] == '0 to 1.75-Inch Lift',
          f"Bilstein field should read 1.75, got {bil[0]['spec_lift_height']}")
check('0 to 1.75' in src, 'the Bilstein lift contradiction is not stated')

# ---- house style -------------------------------------------------------------
check('## Sources' in src, 'missing ## Sources')
# The site publishes one language. Leftover KR/ES sections would be unreviewed
# translation that no page renders, holding a stale copy of every figure.
for gone in ('## KR', '## ES'):
    check(gone not in src, f'{gone} section should have been removed')
check('commission' not in src.lower(), 'commission language must not appear')
check('may earn' not in src.lower(), 'affiliate disclosure must not appear')
_m = re.search(r'^status:\s*(\S+)\s*$', src, re.M)
check(_m and _m.group(1) == 'published', 'status must be published')
check(re.search(r'^slug:\s*silverado-shock-spec-field-wrong\s*$', src, re.M) is not None,
      'slug missing or wrong')
check(re.search(r'^vehicle:\s*truck\s*$', src, re.M) is not None, 'vehicle should be truck')
check(re.search(r'^category:\s*Suspension\s*$', src, re.M) is not None,
      'category should be Suspension')
check('1 December 2026' in en, 'the EN body does not state the check date')
check('2 December 2026' not in src, 'wrong check date present')
for lit in ('shock-spec-fields-2026-12-01.tsv',
            'americantrucks.com/silverado-shocks-struts-2019.html'):
    check(lit in src, f'{lit!r} missing from sources')
check('## EN' in src, 'missing ## EN')
check(src.count('## EN') == 1, f"## EN appears {src.count('## EN')} times, expected 1")
for key in ('  kr:', '  es:'):
    check(key not in src, f'retired frontmatter key {key!r} present')

# Recurring literals: an `in` test passes when only one occurrence is edited. The two
# RS9000XL prices must each recur, in the summary block and the body, otherwise the
# contradiction now reads as a single listing. Counts are for English only -- the KR
# and ES sections were removed on 2 December 2026.
# Exact counts, not `>=`: a lower bound passes when a figure is added somewhere it does
# not belong, and $143.76 legitimately appears exactly once -- in the table row that
# makes the contradiction visible. Losing that row would leave the article claiming two
# listings disagree without showing the second one.
check(src.count('$158.13') == 4, f"$158.13 appears {src.count('$158.13')} times, expected 4")
check(src.count('$143.76') == 1, f"$143.76 appears {src.count('$143.76')} times, expected 1")
# Both price rows must sit in the same table, or the pair is no longer a pair.
_pair = re.search(r'^\| RS9000XL, 19.26 truck \| \*\*\$158\.13\*\* .*\n'
                  r'^\| RS9000XL, 07.18 truck \| \*\*\$143\.76\*\* ', en, re.M)
check(_pair is not None, 'the two RS9000XL rows are no longer adjacent in the table')
# Non-Adjustable is the literal spec value and must be quoted, not paraphrased.
check(src.count('Non-Adjustable') >= 5,
      f"the literal field value appears {src.count('Non-Adjustable')} times")

# Superseded claims from the first draft must be gone. The first version of this
# check was `if stale in src: pass`, which cannot fail; assert the absence instead.
for stale in ('Every listing publishes it', 'every product page carries a structured'):
    check(stale not in src, f'superseded claim {stale!r} present')
check('Not-Adjustable' not in src, 'typo present')

words = [w for w in re.sub(r'[#|]', ' ', en).split() if w]
check(900 <= len(words) <= 2300, f'EN prose is {len(words)} words')

print(f'\n{checks} assertions, {fails} failures')
sys.exit(1 if fails else 0)
