"""Assertions for article 100.

Three Range Technology product pages plus two supporting sources, read
2 December 2026. Every structural claim in the article is re-derived here from
the saved JSON capture, with the counting rules written out separately from the
article so this tests the rule rather than the agreement between two copies of
the same mistake.
"""
import json
import re

A = 'content/articles/100-corvette-afm-dfm-disabler-verdict.md'
J = 'content/data/corvette-afm-2026-12-02.json'
CAPTURED = '2026-12-02'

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
      f'drafts only: article 100 is not published by the owner, got {meta.get("status")!r}')
check(meta.get('slug') == 'corvette-afm-dfm-disabler-verdict',
      f'slug, got {meta.get("slug")!r}')
check(str(meta.get('published')) == CAPTURED, 'published date is the capture date')
check(str(meta.get('last_updated')) == CAPTURED, 'last_updated is the capture date')
check(meta.get('category') == 'Engine', f'category Engine, got {meta.get("category")!r}')
check(meta.get('vehicle') == 'sports-car', f'vehicle sports-car, got {meta.get("vehicle")!r}')
check('truck' in (meta.get('vehicle_also') or []), 'vehicle_also includes truck')
check('suv' in (meta.get('vehicle_also') or []), 'vehicle_also includes suv')

for key in ('title', 'seo_title', 'seo_desc', 'key_fact', 'fun_fact'):
    v = meta.get(key)
    check(isinstance(v, dict) and isinstance(v.get('en'), str) and v['en'].strip(),
          f'{key}.en is a non-empty string')
check(len(meta.get('key_fact', {}).get('en', '')) > 100, 'key_fact carries real prose')
check(len(meta.get('fun_fact', {}).get('en', '')) > 100, 'fun_fact carries real prose')

# ---- body sections ---------------------------------------------------------
check('## EN' in src, 'has an EN section')
for gone in ('## KR', '## ES'):
    check(gone not in src, f'retired section {gone} must not be present')
for lang in ('kr', 'es'):
    check(re.search(r'^  %s:' % lang, head, re.M) is None,
          f'retired frontmatter key {lang} is absent')

FLAT = re.sub(r'\s+', ' ', src)

# ---- the capture -----------------------------------------------------------
d = json.load(open(J, encoding='utf-8'))
check(d.get('captured') == CAPTURED, 'the capture is dated 2 December 2026')
P = d['products']
check(len(P) == 3, f'3 products in the capture, got {len(P)}')
check(set(P) == {'RA003B', 'RA007', 'RA002'},
      f'the three part numbers are the ones compared, got {sorted(P)}')

# ---- claim 1: three products ----------------------------------------------
check('Range sells three relevant part numbers' in FLAT,
      'the article states it compares three part numbers')
# The comparison table must carry all three part numbers as headers.
row = re.search(r'\| \| RA003B \| RA007 \| RA002 \|', FLAT)
check(row is not None, 'the comparison table is keyed by the three part numbers')

# ---- claim 2: exactly one product publishes a Corvette fitment -------------
# Rule: a product "publishes a Corvette fitment" iff one of its captured
# corvette_lines names a Corvette year range or says the model is supported.
with_corv = [pid for pid, p in P.items()
             if any(re.search(r'Corvette', l or '', re.I)
                    for l in (p.get('corvette_lines') or []))]
check(len(with_corv) == 1, f'one product publishes a Corvette fitment, got {with_corv}')
check(with_corv == ['RA003B'], f'the Corvette product is RA003B, got {with_corv}')

years = re.search(r'(20\d\d)-(20\d\d)\s+Corvette',
                  ' '.join(P['RA003B']['corvette_lines']), re.I)
check(years is not None, 'the C7 fitment line carries a year range')
check(years and years.group(1) == '2014' and years.group(2) == '2019',
      f'the published range is 2014-2019, got {years.groups() if years else None}')
check('2014-2019 Corvette C7 models are supported' in FLAT,
      'the fitment line is quoted verbatim')
# The line is quoted more than once (lede and Sources). Checking merely that it
# appears somewhere let one copy drift to 2020 while the other held. Require
# that every Corvette year range printed anywhere is the one the page publishes.
_ranges = set(re.findall(r'(20\d\d)\s*-\s*(20\d\d)\s+Corvette', FLAT))
check(_ranges == {('2014', '2019')},
      f'every printed Corvette year range is 2014-2019, got {sorted(_ranges)}')
check(len(re.findall(r'2014-2019 Corvette C7 models are supported', FLAT)) >= 2,
      'the fitment line is quoted in both the lede and the Sources')

# the other two products must publish NO Corvette line
for pid in ('RA007', 'RA002'):
    check(not (P[pid].get('corvette_lines') or []),
          f'{pid} publishes no Corvette fitment line')
check('The word Corvette does not appear on the page' in FLAT,
      'the article states that RA007 never mentions Corvette')

# ---- claim 3: emission codes ----------------------------------------------
codes = {pid: str(p['emission_code']) for pid, p in P.items()}
ec7 = sorted(pid for pid, c in codes.items() if c == '7')
ec1 = sorted(pid for pid, c in codes.items() if c == '1')
check(ec7 == ['RA002', 'RA003B'], f'two products are Emission Code 7, got {ec7}')
check(ec1 == ['RA007'], f'one product is Emission Code 1, got {ec1}')

# The code digit must be backed by the panel sentence, not merely by itself.
for pid in ec7:
    check('NOT LEGAL FOR SALE OR USE IN THE STATE OF CALIFORNIA'
          in (P[pid].get('emissions_text') or ''),
          f'{pid} Emission Code 7 panel states the California prohibition')
    check('Executive Order (EO) number' not in (P[pid].get('emissions_text') or ''),
          f'{pid} panel does not claim an EO')
for pid in ec1:
    check('Executive Order (EO) number' in (P[pid].get('emissions_text') or ''),
          f'{pid} Emission Code 1 panel states the EO basis')
    check('NOT LEGAL FOR SALE OR USE IN THE STATE OF CALIFORNIA'
          not in (P[pid].get('emissions_text') or ''),
          f'{pid} panel does not carry the California prohibition')

check('NOT LEGAL FOR SALE OR USE IN THE STATE OF CALIFORNIA' in FLAT,
      'the prohibition sentence is quoted in the article')
check('D-115-35' in FLAT, 'the EO number is stated')

# ---- parse the comparison table itself -------------------------------------
# The table is where a reader gets the central claim, so it is checked cell by
# cell against the capture. Without this, a swapped table passes every other
# assertion in this file: the prose would still say the right thing while the
# table showed the opposite.
tbl = re.search(r'\|\s*\|\s*RA003B\s*\|\s*RA007\s*\|\s*RA002\s*\|'
                r'(.+?)\n\n', src, re.S)
check(tbl is not None, 'the comparison table is locatable')
rows = {}
if tbl:
    for line in tbl.group(1).splitlines():
        line = line.strip()
        if not line.startswith('|'):
            continue
        cells = [c.strip() for c in line.strip('|').split('|')]
        if len(cells) == 4:
            rows[cells[0]] = dict(zip(('RA003B', 'RA007', 'RA002'), cells[1:]))
print(f'  table rows parsed: {sorted(rows)}')
check(len(rows) >= 6, f'the table carries its rows, got {len(rows)}')

# emission-code row must agree with the capture
if 'Emission Code' in rows:
    for pid in ('RA003B', 'RA007', 'RA002'):
        want = str(P[pid]['emission_code'])
        got = re.sub(r'[^0-9]', '', rows['Emission Code'][pid])
        check(got == want, f'table Emission Code {pid} is {want}, got {got!r}')

# price row must agree with the capture
if 'Price' in rows:
    for pid in ('RA003B', 'RA007', 'RA002'):
        want = f"${float(P[pid]['price']):.2f}"
        check(want in rows['Price'][pid],
              f'table Price {pid} shows {want}, got {rows["Price"][pid]!r}')

# the fitment row must attribute the fitment to the same product the capture does
fit_row = next((v for k, v in rows.items() if 'fitment' in k.lower()), None)
check(fit_row is not None, 'the table has a Corvette-fitment row')
if fit_row:
    has_yes = {pid for pid, cell in fit_row.items() if re.search(r'\byes\b', cell, re.I)}
    check(has_yes == set(with_corv),
          f'the table attributes the fitment to {set(with_corv)}, got {has_yes}')
    check(re.search(r'2014-2019', fit_row['RA003B']) is not None,
          'the table states the 2014-2019 range')

# the California-legal row must agree with the EO product
ca_row = next((v for k, v in rows.items() if 'California' in k), None)
check(ca_row is not None, 'the table has a California-legal row')
if ca_row:
    legal = {pid for pid, cell in ca_row.items()
             if re.search(r'\byes\b|D-115-35', cell, re.I)}
    check(legal == set(ec1),
          f'the table says only {set(ec1)} is California legal, got {legal}')

# the rating row must agree with the capture
rat_row = next((v for k, v in rows.items() if 'Rating' in k), None)
check(rat_row is not None, 'the table has a rating row')
if rat_row:
    check('4.8 / 12' in re.sub(r'\s+', ' ', rat_row['RA003B']),
          f'table RA003B rating is 4.8 / 12, got {rat_row["RA003B"]!r}')
    check('5.0 / 21' in re.sub(r'\s+', ' ', rat_row['RA007']),
          f'table RA007 rating is 5.0 / 21, got {rat_row["RA007"]!r}')

# ---- claim 4: the EO and the fitment are on different products -------------
# The central finding. If these ever overlap the verdict inverts, so assert it.
check(not (set(ec1) & set(with_corv)),
      'the product with the CARB EO is NOT the product with the Corvette fitment')
check(ec1 == ['RA007'] and with_corv == ['RA003B'],
      'the article\'s assignment is RA007 = EO, RA003B = fitment')
check('The module that fits a Corvette is not California-legal; '
      'the module that is California-legal does not list a Corvette' in FLAT,
      'the article states the central finding in that form')

# ---- the coasting disclosure ----------------------------------------------
with_disc = [pid for pid, p in P.items() if p.get('coasting_quote')]
check(with_disc == ['RA007'],
      f'only RA007 carries the 2-3 MPG coasting disclosure, got {with_disc}')
check(not (set(with_disc) & set(with_corv)),
      'the MPG disclosure is NOT on the Corvette-fitment product')
q = P['RA007']['coasting_quote']
check('2-3 MPG' in q, 'the disclosure states 2-3 MPG')
check('2-3 MPG' in FLAT, 'the article quotes the 2-3 MPG figure')
check('harder braking' in q, 'the disclosure mentions harder braking')
check('harder braking' in FLAT, 'the article carries the harder-braking consequence')
check('The MPG disclosure is on the wrong product' in FLAT,
      'the article states the disclosure is on the wrong product')
# The heading alone is not enough: the sentence beneath it must bind the
# disclosure to RA007 by part number. Checking only the heading let a mutation
# swap the part number and still pass.
check('It is attached to **RA007**.' in FLAT,
      'the disclosure sentence names RA007 as the product carrying it')
check('It is attached to **RA003B**.' not in FLAT,
      'the disclosure sentence must not be moved onto the fitting product')
# and it must not overclaim what that means
check('We are not claiming RA003B behaves worse than RA007' in FLAT,
      'the article declines to claim RA003B behaves worse')

# ---- prices ----------------------------------------------------------------
for pid, want in (('RA003B', 280.95), ('RA007', 264.95), ('RA002', 251.95)):
    check(abs(float(P[pid]['price']) - want) < 0.005,
          f'{pid} is ${want}, got {P[pid]["price"]}')
    check(f'${want:.2f}' in FLAT, f'{pid} price ${want:.2f} appears in the article')

listed = {round(float(p['price']), 2) for p in P.values()}
quoted = {float(x.replace(',', '')) for x in re.findall(r'\$([\d,]+\.\d\d)', src)}
unexplained = sorted(qq for qq in quoted if qq not in listed)
check(not unexplained, f'no unexplained dollar figure: {unexplained}')
probe = {float(x.replace(',', '')) for x in re.findall(r'\$([\d,]+\.\d\d)', '$9,123.45')}
check([x for x in probe if x not in listed],
      'the unexplained-price check is vacuous: it accepted an invented figure')

# ---- ratings are reported as displayed, not as a reliability estimate -----
check(P['RA003B'].get('rating') == '4.8', 'RA003B rating is 4.8')
check(P['RA003B'].get('reviews') == '12', 'RA003B has 12 reviews')
check(P['RA007'].get('rating') == '5', 'RA007 rating is 5')
check(P['RA007'].get('reviews') == '21', 'RA007 has 21 reviews')
check('4.8 / 12' in FLAT, 'the RA003B rating is reported as displayed')
check('5.0 / 21' in FLAT, 'the RA007 rating is reported as displayed')
check('small sample' in FLAT, 'the ratings are disclosed as small samples')

# ---- the verdict is actually present --------------------------------------
check('### The verdict: without a disabler' in FLAT,
      'the without-a-disabler verdict section exists')
check('### The verdict: with a disabler' in FLAT,
      'the with-a-disabler verdict section exists')
check('In California: don' in FLAT, 'the California verdict is stated plainly')
check('**Outside California, on a C7: it works' in FLAT,
      'the outside-California verdict is stated plainly')
check('**On a C8: there is nothing to buy.**' in FLAT,
      'the C8 verdict is stated plainly')

# ---- no unverified model-year sweep ---------------------------------------
# An earlier draft said "Every Corvette from 2014 to 2026 has cylinder
# deactivation". Only the 2020 LT2 line was verified live; the C7 was verified
# as a fitment range, not as a spec sheet. The article must not turn a two-point
# check into an eleven-year claim.
check('Every Corvette from 2014 to 2026' not in FLAT,
      'the unverified eleven-year Corvette sweep is back')
check('2014 to 2026' not in FLAT, 'no 2014-to-2026 range is claimed')
check('Both Corvette generations sold since 2014 have cylinder deactivation' in FLAT,
      'the model-year claim is scoped to the two generations actually checked')

# ---- the C8 claim ---------------------------------------------------------
check('Active Fuel Management (cylinder deactivation)' in FLAT,
      'the GM LT2 specification line is quoted')
check('2020' in FLAT and 'LT2' in FLAT, 'the LT2 and model year are named')
check('No Range product publishes a C8 fitment' in FLAT,
      'the article states no C8 fitment is published')
check('absence of evidence' in FLAT,
      'the article discloses that a missing fitment is not proof of incompatibility')

# ---- the warranty / legal position ---------------------------------------
check('no recall' in FLAT, 'the absence of a recall is stated')
check('no payout' in FLAT or 'no payout.' in FLAT, 'the absence of a payout is stated')
check('2014-2019 Chevrolet Corvette' in FLAT,
      'the class-action vehicle list is quoted')
check('E.D. Mich' in FLAT or 'Eastern District of Michigan' in FLAT,
      'the court is named')
check('December 2021' in FLAT, 'the filing date is stated')

# ---- things the article must not do --------------------------------------
for banned in ('may earn a commission', 'we tested', 'we measured',
               'we installed', 'we drove', 'We installed', 'We drove',
               'We weighed', 'We fitted one', 'we fitted', '<iframe'):
    check(banned not in src, f'must not appear: {banned!r}')

check('We did not fit one, drive one, or test one' in FLAT,
      'discloses that nothing was fitted or driven')
check('No figure in this article was supplied by a retailer' in FLAT,
      'the no-supplied-figures line is present')
check('reasoning, not data' in FLAT,
      'discloses that the truck-comparison argument is reasoning')

# ---- the counting script agrees -------------------------------------------
import subprocess  # noqa: E402
import sys  # noqa: E402

r = subprocess.run([sys.executable, 'content/data/count-corvette-afm-2026-12-02.py'],
                   capture_output=True, text=True)
check(r.returncode == 0, f'the counting script runs clean: {r.stderr[:200]}')
out = r.stdout
check('products in the capture: 3' in out, 'the script counts 3 products')
check('products publishing a Corvette fitment line: 1' in out,
      'the script counts 1 Corvette fitment')
check('Emission Code 7 (not California legal): 2' in out,
      'the script counts 2 Code 7 products')
check('they are disjoint: True' in out,
      'the script confirms the EO and the fitment are disjoint')
check('is the disclosure on the Corvette-fitment product? False' in out,
      'the script confirms the disclosure is on the other product')

# ---- data filename and date consistency -----------------------------------
check('corvette-afm-2026-12-02.json' in src, 'the data file is cited by name')
check('count-corvette-afm-2026-12-02.py' in src, 'the counting script is cited')
check('2026-12-01' not in src, 'no drifted capture date')


print()
print(f'assertions checked: {n[0]}')
if fails:
    print(f'FAILURES: {len(fails)}')
    for f in fails:
        print(f'  FAIL {f}')
    raise SystemExit(1)
print('0 failures')
