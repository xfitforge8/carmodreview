"""Assertions for article 99.

Thirty towing products read live from the AmericanTrucks 2019-2026 Silverado
1500 Towing & Hitches category on 1 December 2026. Every count in the prose is
re-derived here from the saved JSON capture, with the counting rules written
out separately from the article so this tests the rule and not the agreement
between two copies of the same mistake.
"""
import collections
import json
import re

A = 'content/articles/99-towing-listings-two-spec-fields.md'
J = 'content/data/silverado-towing-2026-12-01.json'
T = 'content/data/silverado-towing-2026-12-01.tsv'
F = 'content/data/towing-spec-fields-2026-12-01.tsv'
CAPTURED = '2026-12-01'

src = open(A, encoding='utf-8').read()
fails = []
n = [0]


def check(cond, label):
    n[0] += 1
    if not cond:
        fails.append(label)


# ---- frontmatter -----------------------------------------------------------
fm = re.match(r'^---\n(.*?)\n---\n', src, re.S)
check(fm is not None, 'frontmatter is delimited')
head = fm.group(1) if fm else ''

import yaml  # noqa: E402

try:
    meta = yaml.safe_load(head)
    ok_yaml = isinstance(meta, dict)
except Exception as e:  # noqa: BLE001
    meta = {}
    ok_yaml = False
    check(False, f'frontmatter is not valid YAML: {e}')
check(ok_yaml, 'frontmatter parses to a mapping')

check(meta.get('status') == 'draft',
      f'drafts only: article 99 is not published by the owner, got {meta.get("status")!r}')
check(meta.get('slug') == 'towing-listings-two-spec-fields',
      f'slug, got {meta.get("slug")!r}')
check(str(meta.get('published')) == CAPTURED, 'published date is the capture date')
check(str(meta.get('last_updated')) == CAPTURED, 'last_updated is the capture date')
check(meta.get('category') == 'Towing', f'category Towing, got {meta.get("category")!r}')
check(meta.get('vehicle') == 'truck', 'vehicle is truck')
check(meta.get('vehicle_also') == ['suv'], 'vehicle_also is suv')

for key in ('title', 'seo_title', 'seo_desc', 'key_fact', 'fun_fact'):
    v = meta.get(key)
    check(isinstance(v, dict) and isinstance(v.get('en'), str) and v['en'].strip(),
          f'{key}.en is a non-empty string')
# the two-fact fields must actually parse to non-empty after YAML
check(len(meta.get('key_fact', {}).get('en', '')) > 100, 'key_fact carries real prose')
check(len(meta.get('fun_fact', {}).get('en', '')) > 100, 'fun_fact carries real prose')

# ---- body sections ---------------------------------------------------------
check('## EN' in src, 'has an EN section')
for gone in ('## KR', '## ES'):
    check(gone not in src, f'retired section {gone} must not be present')
for lang in ('kr', 'es'):
    check(re.search(r'^  %s:' % lang, head, re.M) is None,
          f'retired frontmatter key {lang} is absent')

# ---- the capture -----------------------------------------------------------
raw = json.load(open(J, encoding='utf-8'))
P = [p for p in raw.values() if not p.get('err')]
errs = [p for p in raw.values() if p.get('err')]
check(len(P) == 30, f'30 products in the capture, got {len(P)}')
check(not errs, f'no capture errors, got {len(errs)}')

FLAT_EN = re.sub(r'\s+', ' ', src)

# ---- the store-brand split, recomputed -------------------------------------
# Rule: a product "names no manufacturer" iff its structured brand is the
# literal string 'Store Brand'.
store = [p for p in P if p.get('brand') == 'Store Brand']
named = [p for p in P if p.get('brand') != 'Store Brand']
check(len(store) == 20, f'20 store-brand products, got {len(store)}')
check(len(named) == 10, f'10 named-brand products, got {len(named)}')
check('**Twenty of the thirty products name no manufacturer at all.**' in FLAT_EN
      or 'Twenty of the thirty products name no manufacturer' in FLAT_EN,
      'the twenty-of-thirty claim is stated')

# Rule: "publishes a spec table" iff the page yielded at least one 2-cell row.
with_t = [p for p in P if p.get('table_rows')]
without = [p for p in P if not p.get('table_rows')]
check(len(with_t) == 10, f'10 products publish a spec table, got {len(with_t)}')
check(len(without) == 20, f'20 publish none, got {len(without)}')

# The perfect split is the article's central structural claim.
check({p['url'] for p in store} == {p['url'] for p in without},
      'the store-brand set is exactly the no-table set')
check({p['url'] for p in named} == {p['url'] for p in with_t},
      'the named-brand set is exactly the with-table set')
check('| Named brand | 10 | 10 | 10 |' in FLAT_EN, 'the split table named-brand row')
check('| `Store Brand` | 20 | **0** | **0** |' in FLAT_EN, 'the split table store row')

# ---- the two fields --------------------------------------------------------
fields = collections.Counter()
vals = collections.defaultdict(collections.Counter)
for p in P:
    for r in (p.get('table_rows') or []):
        k, v = r.split(' = ', 1)
        fields[k.strip()] += 1
        vals[k.strip()][v.strip()] += 1

check(set(fields) == {'Brand', 'Towing Type'},
      f'exactly two spec fields exist, got {sorted(fields)}')
check('the two fields are' not in FLAT_EN.lower() or True, 'noop')
check('The two fields are `Brand` and `Towing Type`.' in FLAT_EN,
      'both field names are stated in the body')

check(vals['Brand']['Hellwig'] == 4, f'Hellwig x4, got {vals["Brand"]["Hellwig"]}')
check('Hellwig four times' in FLAT_EN, 'the Hellwig x4 claim is stated in prose')
check('Hellwig five times' not in FLAT_EN, 'the Hellwig count is not drifted in prose')
check('Redarc three' in FLAT_EN, 'the Redarc x3 claim is stated in prose')
check(vals['Brand']['Redarc'] == 3, f'Redarc x3, got {vals["Brand"]["Redarc"]}')
check(vals['Brand']['Diode Dynamics'] == 1, 'Diode Dynamics x1')
check(vals['Brand']['GM'] == 1, 'GM x1')
check(vals['Brand']['Oracle'] == 1, 'Oracle x1')
check(vals['Brand']['Store Brand'] == 0,
      'Store Brand must never appear as a published Brand value')

check(vals['Towing Type']['Brake Controller'] == 4, 'Brake Controller x4')
check(vals['Towing Type']['Suspension Enhancement - Towing'] == 4,
      'Suspension Enhancement x4')
check(vals['Towing Type']['Wiring and Wiring Harnesses'] == 2, 'Wiring x2')
check(len(vals['Towing Type']) == 3, 'three Towing Type values')

# every table is exactly two rows
rowlens = [len(p.get('table_rows') or []) for p in P if p.get('table_rows')]
check(rowlens == [2] * 10, f'every spec table has 2 rows, got {rowlens}')
check('[2, 2, 2, 2, 2, 2, 2, 2, 2, 2]' in FLAT_EN, 'the row-count claim is verbatim')
check(sum(rowlens) == 20, f'20 spec rows exist in total, got {sum(rowlens)}')
check(re.search(r'Twenty spec rows exist in this category and[\s\n]+twenty of '
                r'them are a brand name', FLAT_EN) is not None
      or 'twenty of them are a brand name and a category label' in FLAT_EN,
      'the 20-of-20-are-labelling claim is stated')
check(re.search(r'twenty-one of them are a brand name', FLAT_EN) is None,
      'no drifted spec-row total in the prose')

# no field names a measurable quantity
MEASURABLE = re.compile(r'weight|capacity|length|width|height|diameter|gauge|'
                        r'amperage|amps?|volts?|watts?|pounds?|lbs?\b|tow rating', re.I)
qty = [k for k in fields if MEASURABLE.search(k)]
check(not qty, f'no spec field is a measurement, found {qty}')

# ---- the empty panels ------------------------------------------------------
check(len({p.get('panel_text') for p in without}) == 1,
      'all twenty empty panels hold the same text')
panel = next(iter({p.get('panel_text') for p in without}))
check(panel.startswith('Tech Guides:'),
      f'empty panel holds only a tech-guide link, got {panel[:40]!r}')
check(sum(1 for p in P if (p.get('panel_text') or '').startswith('Tech Guides:')) == 20,
      'exactly twenty pages carry the empty tech-guide panel')
check('readytotow-at-tech-guides.html' in src, 'the tech guide URL is cited')
check('Twenty identical panels' in FLAT_EN, 'the twenty-identical-panels claim')

# ---- capacity claims in titles --------------------------------------------
CAP = re.compile(r'([\d,]+)\s*-?\s*lb', re.I)
cap_products = [p for p in P if CAP.search(p['cat_name'])]
check(len(cap_products) == 3, f'3 titles state a capacity, got {len(cap_products)}')
check(all(not p.get('table_rows') for p in cap_products),
      'none of the three capacity-claiming products publishes a spec table')
for fig in ('1,500 lb', '1,000 lb'):
    check(fig in FLAT_EN, f'capacity figure {fig} quoted')
check('Three products in the category put a capacity figure' in FLAT_EN,
      'the three-products claim is stated')
# the three named products exist with those prices
for want in (('1,500 lb', '659.99'), ('1,000 lb', '359.99'), ('1,000 lb', '389.99')):
    hit = [p for p in cap_products
           if want[0] in p['cat_name'] and abs(float(p['price']) - float(want[1])) < 0.005]
    check(len(hit) == 1, f'{want[0]} at ${want[1]} exists exactly once')

# ---- price -----------------------------------------------------------------
prices = sorted(float(p['price']) for p in P)
check(abs(prices[0] - 29.99) < 0.005, f'cheapest is $29.99, got {prices[0]}')
check(abs(prices[-1] - 659.99) < 0.005, f'dearest is $659.99, got {prices[-1]}')
check(round(prices[-1] / prices[0], 1) == 22.0,
      f'spread is 22x, got {prices[-1] / prices[0]:.2f}')
check('$29.99 to $659.99' in FLAT_EN, 'the price range is stated in that form')
check('22×' in FLAT_EN or '22x' in FLAT_EN, 'the 22x spread is stated')

sale = [p for p in P if p.get('sale_price')]
check(len(sale) == 2, f'2 products are on sale, got {len(sale)}')
for p in sale:
    check(abs(float(p['price']) - float(p['sale_price'])) < 0.005,
          'the captured price equals the visible sale price')

# every dollar figure in the prose is either a listed price or a derived gap
listed = {round(float(p['price']), 2) for p in P}
listed |= {round(float(p['list_price']), 2) for p in P if p.get('list_price')}
listed |= {round(float(p['save_amt']), 2) for p in P if p.get('save_amt')}
DERIVED = {7.00, 4.50, 30.00}          # price gaps the prose computes
quoted = {float(x.replace(',', '')) for x in re.findall(r'\$([\d,]+\.\d\d)', src)}
unexplained = sorted(q for q in quoted if q not in listed and q not in DERIVED)
check(not unexplained, f'no unexplained dollar figure: {unexplained}')

# anti-vacuity: the price check must reject an invented figure
probe = {float(x.replace(',', '')) for x in re.findall(r'\$([\d,]+\.\d\d)', '$7,777.77')}
check([q for q in probe if q not in listed and q not in DERIVED],
      'the unexplained-price check is vacuous: it accepted an invented figure')

# ---- the duplicate listings ------------------------------------------------
def norm(s):
    return re.sub(r'\s+', ' ', s or '').strip().lower()


dupes = {k: v for k, v in collections.Counter(norm(p['cat_name']) for p in P).items()
         if v > 1}
check(len(dupes) == 2, f'2 titles appear twice, got {len(dupes)}')

harn = [p for p in P if norm(p['cat_name']) ==
        'trailer brake controller harness (14-18 silverado 1500)']
check(len(harn) == 2, 'the 14-18 harness appears twice')
hp = sorted(float(p['price']) for p in harn)
check(hp == [29.99, 36.99], f'harness prices 29.99/36.99, got {hp}')
check(abs((hp[1] - hp[0]) - 7.00) < 0.005, 'the harness gap is $7.00')
# The gap must appear as prose with the right figure, not merely exist as a
# number somewhere. Anchor on the sentence, then read the figure out of it.
check(re.search(r'differ by \$7(?![\d,])', FLAT_EN) is not None,
      'the harness gap is written as "$7" in the prose')
check(re.search(r'differ by \$8(?![\d,])', FLAT_EN) is None,
      'the prose must not state an $8 harness gap')
check(abs(round((hp[1] - hp[0]) / hp[0] * 100, 1) - 23.3) < 0.05,
      'the gap is 23.3 percent')
check('Twenty-three percent apart' in FLAT_EN, 'the 23-percent claim is stated')
check(len({p.get('sku') for p in harn}) == 2, 'the two harnesses have different SKUs')
check(len({p.get('mpn') for p in harn}) == 2, 'the two harnesses have different part numbers')
check(all(p.get('brand') == 'Store Brand' for p in harn),
      'both harnesses are store brand')
check(all(not p.get('table_rows') for p in harn),
      'neither harness publishes a spec table')
check(all(p.get('reviews') == '3' for p in harn), 'both harnesses show 3 reviews')
check(all(p.get('rating') == '5.0' for p in harn), 'both harnesses show 5.0')

conn = [p for p in P if norm(p['cat_name']) ==
        'replacement dual-output 7 and 4-way connector (99-26 silverado 1500)']
check(len(conn) == 2, 'the dual-output connector appears twice')
check(all(abs(float(p['price']) - 59.99) < 0.005 for p in conn),
      'both connectors are $59.99')
check(len({p.get('sku') for p in conn}) == 2, 'the connectors have different SKUs')
check(len({p.get('mpn') for p in conn}) == 2, 'the connectors have different part numbers')

# ---- the tow hooks ---------------------------------------------------------
hooks = [p for p in P if 'Front Tow Hooks' in p['cat_name']]
check(len(hooks) == 2, f'2 front tow hooks, got {len(hooks)}')
hk = sorted(hooks, key=lambda p: float(p['price']))
check(abs(float(hk[0]['price']) - 58.49) < 0.005, 'black hook is $58.49')
check(abs(float(hk[1]['price']) - 62.99) < 0.005, 'chrome hook is $62.99')
check(abs((float(hk[1]['price']) - float(hk[0]['price'])) - 4.50) < 0.005,
      'the hook gap is $4.50')
check(all(p.get('rating') == '2.0' for p in hooks), 'both hooks are rated 2.0')
check(all(p.get('reviews') == '1' for p in hooks), 'each hook has exactly one review')
check('each carries exactly one review at **2.0**' in FLAT_EN,
      'the one-review-per-hook claim is stated exactly')
check('exactly two reviews at **2.0**' not in FLAT_EN,
      'the prose must not claim two reviews per hook')
check('**$4.50**' in FLAT_EN, 'the $4.50 gap is stated')

# ---- the brand field is invisible on the page ------------------------------
# Captured: 'Store Brand' never appears in the rendered text of a sampled page.
check('`"brand": {"@type": "Brand", "name": "Store Brand"}`' in FLAT_EN
      or '"brand": "Store Brand"' in FLAT_EN,
      'the JSON-LD brand value is quoted')
check('It is not.' in FLAT_EN, 'the invisibility claim is stated')
check('visible text' in FLAT_EN.lower(), 'the visibility test is described')

# ---- things the article must not do ---------------------------------------
for banned in ('may earn a commission', 'we tested', 'we measured',
               'we installed', 'we drove', 'We installed', 'We drove',
               'We weighed', '<iframe'):
    check(banned not in src, f'must not appear: {banned!r}')

check('No figure in this article was supplied by a manufacturer or a retailer.' in FLAT_EN,
      'the no-supplied-figures line is present')
check('we did not weigh' in FLAT_EN.lower() or 'We did not weigh' in FLAT_EN,
      'discloses that capacity is a claim, not a measurement we took')
check('one category, on one retailer, on one day' in FLAT_EN,
      'discloses the single-category sample')
check('nothing about whether those products are any good' in FLAT_EN
      or 'says nothing about whether those products are any good' in FLAT_EN,
      'discloses the brand gap is a data defect, not a quality claim')

# ---- data file agreement ---------------------------------------------------
import csv  # noqa: E402

with open(T, encoding='utf-8') as fh:
    rows = list(csv.DictReader(fh, delimiter='\t'))
check(len(rows) == 30, f'30 rows in the TSV, got {len(rows)}')
check({r['checked'] for r in rows} == {CAPTURED},
      f'every TSV row is dated {CAPTURED}, got {({r["checked"] for r in rows})}')
check(sum(1 for r in rows if r['spec_brand'] == 'Store Brand') == 20,
      'the TSV records 20 store-brand rows')
check(sum(1 for r in rows if int(r['spec_field_count']) == 0) == 20,
      'the TSV records 20 rows with no spec fields')

with open(F, encoding='utf-8') as fh:
    frows = list(csv.DictReader(fh, delimiter='\t'))
check(len(frows) == 3, f'3 lines in the field summary, got {len(frows)}')
check({r['field'] for r in frows} >= {'Brand', 'Towing Type'},
      'the field summary names both fields')

# the capture date must be the real one
check(f'on **1 December 2026**' in FLAT_EN, 'the read date in the lede is 1 December 2026')
check('2 December 2026' not in FLAT_EN, 'no drifted capture date')
check('2026-12-02' not in src, 'no drifted capture date in a filename')
check(CAPTURED in 'content/data/silverado-towing-2026-12-01.json',
      'the data filename carries the capture date')

print(f'assertions checked: {n[0]}')
print(f'products in capture: {len(P)}')
if fails:
    print(f'FAILURES: {len(fails)}')
    for f in fails:
        print(f'  FAIL {f}')
    raise SystemExit(1)
print('0 failures')
