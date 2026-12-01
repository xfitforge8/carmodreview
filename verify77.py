"""Assertions for article 77.

Twenty-four engine mount listings read live from Summit Racing on 23 November
2026. Every price, count, style, bushing value and per-unit figure in the prose
is re-derived from the saved TSV dump, so a hand-edited number cannot drift.
"""
import re

A = 'content/articles/77-engine-mount-listing-field-guide.md'
T = 'content/data/engine-mounts-2026-11-23.tsv'
s = open(A, encoding='utf-8').read()
flat = re.sub(r'\s+', ' ', s)
fails = []
n = [0]


def ck(cond, label):
    n[0] += 1
    if not cond:
        fails.append(label)


def has(x, label=None):
    ck(x in flat, label or ('missing: %r' % x[:70]))


def no(x, label=None):
    ck(x not in flat, label or ('must not appear: %r' % x[:70]))


COLS = ['item', 'brand', 'mpn', 'summit', 'title', 'price', 'style', 'attach',
        'bush', 'bushc', 'bracket', 'bmat', 'bcol', 'trans', 'qty', 'upc',
        'notes', 'url']
rows = []
for line in open(T, encoding='utf-8').read().splitlines()[1:]:
    if not line.strip():
        continue
    f = line.split('|')
    rows.append(dict(zip(COLS, f)))
ck(len(rows) == 24, '24 listings in the dump, got %d' % len(rows))

# --- frontmatter -------------------------------------------------------
ck(re.search(r'^status: published$', s, re.M) is not None, 'status must be published')
ck(re.search(r'^slug: engine-mount-listing-field-guide$', s, re.M) is not None,
   'slug')
ck(re.search(r'^  en: ', s, re.M) is not None, 'frontmatter has an en value')
# The site publishes English only as of 2 December 2026; kr:/es: keys are retired.
for lang in ('kr', 'es'):
    ck(re.search(r'^  %s: ' % lang, s, re.M) is None,
       'retired frontmatter key %s is still present' % lang)
fk = re.search(r'^fun_fact:\n  en: "(.*?)"\n', s, re.M | re.S)
ck(fk is not None, 'fun_fact en present')
if fk:
    no('an $14.99', 'fun_fact grammar: no "an $14.99"')

# --- the article must not claim things the site does not do ------------
no('may earn a commission', 'AdSense-only site: no commission line')
no('<iframe', 'no iframe')
no('we tested', 'does not claim our testing')
no('we measured', 'does not claim our measuring')

# --- every price quoted must be a listed price or a derived one --------
listed = {r['price'] for r in rows}
derived = set()
for r in rows:
    p = float(r['price'])
    if 'pair' in r['qty']:
        derived.add('%.2f' % (p / 2))
# 2142 price difference
p2142 = sorted(float(r['price']) for r in rows if r['mpn'] == '2142')
derived.add('%.2f' % (p2142[1] - p2142[0]))

quoted = set(re.findall(r'\$([\d,]+\.\d\d)', s))
quoted = {q.replace(',', '') for q in quoted}
extra = quoted - listed - derived
ck(not extra, 'no price in the prose is unaccounted for: %s' % sorted(extra))

# every listing price must appear at least once
for r in rows:
    has('$%s' % r['price'], 'listing price cited: $%s (%s)' % (r['price'], r['title']))

# every listing gets a source link
links = re.findall(r'\]\((https://www\.summitracing\.com/part/[^)]+)\)', s)
ck(len(links) == 24, '24 source links, got %d' % len(links))
for r in rows:
    ck(r['url'] in links, 'source link for %s' % r['title'][:40])

# --- counts re-derived from the dump ----------------------------------
from collections import Counter
qc = Counter(r['qty'] for r in rows)
ck(qc['Sold individually.'] == 12, 'twelve individually, got %d'
   % qc['Sold individually.'])
ck(qc['Sold as a pair.'] == 8, 'eight pairs, got %d' % qc['Sold as a pair.'])
ck(qc['Sold as a kit.'] == 4, 'four kits, got %d' % qc['Sold as a kit.'])
for phrase in ('Twelve of these twenty-four', 'Eight are `Sold as a pair.`',
               'Four are `Sold as a kit.`'):
    has(phrase, 'quantity prose: %s' % phrase)

# --- the 2142 collision ------------------------------------------------
a = [r for r in rows if r['mpn'] == '2142']
ck(len(a) == 2, 'two listings share part number 2142')
ck(sorted(float(r['price']) for r in a) == [11.99, 18.99], '2142 prices')
ck(abs((p2142[1] - p2142[0]) - 7.00) < 0.005, '2142 gap is $7.00')
common = [k for k in ('style', 'attach', 'bush', 'bushc', 'bracket', 'trans',
                      'qty', 'notes')
          if a[0][k] and a[1][k] and a[0][k] == a[1][k]]
ck(len(common) == 8, 'eight fields describe the same part, got %d' % len(common))
has('They agree on every field that describes the part itself',
    'field-agreement sentence (EN)')
for gone in ('## KR', '## ES'):
    ck(gone not in s, 'retired section %s should be gone' % gone)
no('Ten fields agree', 'stale field count removed')
for r in a:
    ck(r['style'] == 'Complete mount', '2142 style is Complete mount')
    ck(r['bush'] == 'Rubber', '2142 bushing is Rubber')
    ck(r['qty'] == 'Sold individually.', '2142 is sold individually')
ck(sum(1 for r in a if r['bmat'] == 'Steel') == 1,
   'exactly one 2142 publishes a steel bracket')
ck(sum(1 for r in a if not r['bmat']) == 1,
   'exactly one 2142 publishes no bracket material')

# --- the 2329 collision, which is not the same part -------------------
b = [r for r in rows if r['mpn'] == '2329']
ck(len(b) == 2, 'two listings share part number 2329')
pb = sorted(float(r['price']) for r in b)
ck(pb == [14.99, 125.99], '2329 prices %s' % pb)
ck(abs(round(pb[1] / pb[0], 1) - 8.4) < 0.05, '2329 ratio is 8.4x')
ck(len({r['style'] for r in b}) == 2, '2329 styles differ')
ck(len({r['bush'] for r in b}) == 2, '2329 bushing materials differ')
ck(len({r['qty'] for r in b}) == 2, '2329 sale units differ')
has('8.4 times the price', 'ratio in EN')
has('8.4', 'ratio is missing')
for gone in ('8.4배', '8,4 veces'):
    ck(gone not in s, 'retired-language ratio %r should be gone' % gone)

# --- per-unit arithmetic ----------------------------------------------
pairs = sorted(float(r['price']) / 2 for r in rows if 'pair' in r['qty'])
ck(abs(pairs[0] - 34.49) < 0.005, 'cheapest pair per mount 34.49')
ck(abs(pairs[-1] - 125.00) < 0.005, 'dearest pair per mount 125.00')
for v in ('34.49', '39.99', '62.99', '85.00', '95.00', '104.50', '125.00'):
    has('$%s' % v, 'per-unit figure $%s in the table' % v)

# --- the bushing and bracket gaps -------------------------------------
absent = [r for r in rows if not r['bush']]
ck(len(absent) == 7, 'seven listings omit Bushing Material, got %d' % len(absent))
ck(max(float(r['price']) for r in absent) == 249.99,
   'the dearest bushing-absent part is $249.99')
ck(any(float(r['price']) == 189.99 for r in absent), '$189.99 also omits it')
has('Seven listings do not say what the bushing is made of', 'bushing heading')
# the style values present with no bushing must all be described
for style in {r['style'] for r in absent}:
    has(style, 'style %r named in the prose' % style)

yes_no_bush = [r for r in rows if r['bracket'] == 'Yes' and not r['bush']]
ck(len(yes_no_bush) == 7, 'seven say bracket included with no bushing, got %d'
   % len(yes_no_bush))
has('seven listings read `Bracket Included: Yes` **and publish no `Bushing Material`**'
    .replace('seven', 'Seven'), 'bracket/bushing trap sentence')

no_bracket = [r for r in rows if r['bracket'] == 'No']
ck(len(no_bracket) == 5, 'five say bracket not included, got %d' % len(no_bracket))
ck(sum(1 for r in no_bracket if r['style'] == 'Insert') == 4,
   'four of the five no-bracket parts are inserts')

# --- ranges and extremes ----------------------------------------------
allp = sorted(float(r['price']) for r in rows)
ck(allp[0] == 11.99, 'cheapest part $11.99')
ck(allp[-1] == 249.99, 'dearest part $249.99')
has('$11.99 to $249.99', 'price range in the lede')
singles = sorted(float(r['price']) for r in rows
                 if 'individually' in r['qty'])
ck(singles[-1] == 46.99, 'dearest single-unit part is $46.99')
has('$46.99', 'the dearest single is named')

# --- things the article must NOT claim --------------------------------
for bad in ('durometer', 'load rating', 'deflection'):
    # named only to say the listings do not publish them
    has(bad, 'names %r among absent specs' % bad)
no('CARB EO number', 'does not invent a CARB EO')
has('None of these twenty-four listings carries a CARB or Executive Order field',
    'emissions claim is about field absence')
has('No torque figure is quoted anywhere in this article',
    'torque disclaimer present')

print('assertions checked: %d' % n[0])
print('listings in dump: %d' % len(rows))
if fails:
    print('FAILURES: %d' % len(fails))
    for f in fails:
        print('  FAIL', f)
    raise SystemExit(1)
print('0 failures')
