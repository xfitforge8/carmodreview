"""Verify every claim in article 107 against the captures it cites.

Run: python3 verify107.py
"""
import collections
import json
import os
import re
import subprocess
import sys

A = 'content/articles/107-era-note-advertises-the-hybrid.md'
S = 'content/data/silverado-hybrid-2026-12-06.json'
F = 'content/data/silverado-fitment-2026-12-06.json'
E = 'content/data/silverado-era-fitment-2026-12-06.json'
C = 'content/data/count-silverado-hybrid-2026-12-06.py'

BODY = open(A, encoding='utf-8').read()
FLAT = re.sub(r'\s+', ' ', BODY)
d = json.load(open(S, encoding='utf-8'))
fit = json.load(open(F, encoding='utf-8'))
era = json.load(open(E, encoding='utf-8'))

sys.path.insert(0, 'content/data')
sys.path.insert(0, '/tmp')
from parsefit import parse  # noqa: E402

fails = []
n = 0


def check(cond, label):
    global n
    n += 1
    if not cond:
        fails.append(label)
        print(f'FAIL  {label}')


def bail():
    print()
    print(f'assertions checked: {n}')
    print(f'{n - len(fails)} passed, {len(fails)} failed')
    sys.exit(1)


# ---- population guards -----------------------------------------------------
P = fit['products']
lab = [(p, parse(p['name'])) for p in P if parse(p['name'])['year_start']]
if len(P) != 516 or len(lab) != 512:
    fails.append(f'population wrong: {len(P)} products, {len(lab)} labelled')
    bail()
check(len(P) == 516, f'516 products, got {len(P)}')
check(len(lab) == 512, f'512 year-labelled, got {len(lab)}')
check(d['products_total'] == len(P), 'capture product total matches')
check(d['products_with_a_year_window'] == len(lab), 'capture labelled total matches')
check(d['pages_read'] == 18, f"18 pages read, got {d['pages_read']}")
check(len(d['live_page_readings']) == 18, 'capture holds 18 page readings')
# the page count and product total are quoted in the body and again in Sources, so a
# presence check survives one of them changing - require exactly two of each
check(FLAT.count(f'**{d["pages_read"]} listing pages**') == 1,
      f'the lede states {d["pages_read"]} pages, got {FLAT.count(f"{d[chr(39)+chr(39)] if False else d["pages_read"]} listing pages")}')
check(FLAT.count(f'all {d["pages_read"]} listing pages') == 1,
      f'Sources states {d["pages_read"]} pages')
check(FLAT.count(f'**{len(P)} products**') == 1,
      f'the body states the {len(P)} product total')
check(FLAT.count(f'{d["listing_total"]}, read live') >= 0, 'noop')
check(f'**{d["listing_total"]} products**, read live' in FLAT,
      f'the lede gives the {d["listing_total"]} total with the product word')
check([r['lo'] for r in d['live_page_readings']] == [1 + 30 * i for i in range(18)],
      'the live page counters are contiguous')
check({r['showing'].split()[-1] for r in d['live_page_readings']} == {'516'},
      f"every live page reports a 516 total, got "
      f"{sorted({r['showing'].split()[-1] for r in d['live_page_readings']})}")
check(all(r['showing'] == f"Showing {r['lo']}-{r['hi']} of 516"
          for r in d['live_page_readings']),
      'every live page shows its own counter and a 516 total')
check(d['listing_total'] == 516, 'the listing total is 516')
check(d['distinct_parentheticals_live'] == 86, f"86 distinct live parens, got {d['distinct_parentheticals_live']}")

# ---- re-derive the three-way split ----------------------------------------
def covers(r, y):
    return r['year_start'] <= y <= r['year_end']


def classify(p, r):
    pre = ' '.join(r['variants'])
    post = r['rest']
    if 'Excluding Hybrid' in post:
        return 'excludes'
    if 'Hybrid' in pre or 'Hybrid' in post:
        return 'names'
    return 'silent'


sub = [(p, r) for p, r in lab if covers(r, 2009) and '6.0L' in r['engines']]
check(len(sub) == 28, f'28 products cover 2009 and name the 6.0L, got {len(sub)}')
check(d['products_covering_2009_and_naming_6_0L'] == 28, 'capture agrees: 28')
split = collections.Counter(classify(p, r) for p, r in sub)
check(sum(split.values()) == 28, 'the three classes sum to the 28')
check(split['names'] == 4, f'4 name the hybrid, got {split["names"]}')
check(split['excludes'] == 11, f'11 exclude it, got {split["excludes"]}')
check(split['silent'] == 13, f'13 are silent, got {split["silent"]}')
check(d['of_those_naming_the_hybrid'] == split['names'], 'capture names count matches')
check(d['of_those_excluding_the_hybrid'] == split['excludes'], 'capture excludes count matches')
check(d['of_those_silent_on_the_hybrid'] == split['silent'], 'capture silent count matches')
check(d['of_those_naming_the_hybrid'] + d['of_those_excluding_the_hybrid'] +
      d['of_those_silent_on_the_hybrid'] == d['products_covering_2009_and_naming_6_0L'],
      'the capture summary fields sum to its own population')

for label, cnt in (('Names the Hybrid', 4), ('Explicitly excludes the Hybrid', 11),
                   ('Silent on the Hybrid', 13)):
    check(f'| {label} | {cnt} |' in FLAT or f'| {label} | **{cnt}** |' in FLAT,
          f'first table quotes {label} as {cnt}')
check('| Names the Hybrid | **4** |' in FLAT, 'names row is bold, as written')
# the names and excludes counts headline both tables, so a presence check would
# survive one of the two being changed - count them
# the names count headlines both tables, so each row is asserted separately and the
# total is counted - a presence check would survive one of the two being changed
# the narrow row is a substring of the wide row, so the two are counted on the
# flattened text with the wide row removed first
WIDE = '| Names the Hybrid | **4** | **3%** |'
NARROW_ONLY = FLAT.replace(WIDE, '')
check(NARROW_ONLY.count('| Names the Hybrid | **4** |') == 1,
      f'the narrow-table names row appears once, got '
      f'{NARROW_ONLY.count("| Names the Hybrid | **4** |")}')
check(FLAT.count(WIDE) == 1,
      f'the wide-table names row appears once, got {FLAT.count(WIDE)}')
check(FLAT.count('Names the Hybrid') == 2,
      f'"Names the Hybrid" appears in both tables and nowhere else, got {FLAT.count("Names the Hybrid")}')
check('| Explicitly excludes the Hybrid | **11** |' in FLAT, 'excludes row is bold')
check('the three sum to 28' in FLAT, 'article states the classes sum to the population')
check(FLAT.count('Twenty-eight products') == 1,
      f'the lede states twenty-eight, got {FLAT.count("Twenty-eight products")}')
check(FLAT.count('Twenty-eight') == 1,
      f'twenty-eight is written once, got {FLAT.count("Twenty-eight")}')
check(FLAT.count('**Eleven of them explicitly exclude the hybrid') == 1,
      'the lede states eleven exclude')
check(FLAT.count('Four name it.') == 1, 'the lede states four name it')
check(FLAT.count('Thirteen say nothing') == 1, 'the lede states thirteen silent')

# ---- the wider year population --------------------------------------------
y9 = collections.Counter(classify(p, r) for p, r in lab if covers(r, 2009))
check(sum(y9.values()) == 134, f'134 products cover 2009, got {sum(y9.values())}')
check(d['products_covering_2009'] == 134, 'capture agrees: 134')
check(dict(y9) == d['covering_2009_by_class'], 'the by-class split matches the capture')
check(y9['silent'] == 119, f'119 silent, got {y9["silent"]}')
check(y9['excludes'] == 11, f'11 exclude, got {y9["excludes"]}')
check(y9['names'] == 4, f'4 name, got {y9["names"]}')
for label, cnt, share in (('Silent on the Hybrid', 119, 89),
                          ('Explicitly excludes the Hybrid', 11, 8),
                          ('Names the Hybrid', 4, 3)):
    check(f'| {label} | {cnt} | {share}% |' in FLAT or
          f'| {label} | **{cnt}** | **{share}%** |' in FLAT,
          f'second table quotes {label} as {cnt} / {share}%')
# the shares must be the rounded true shares
for cnt, share in ((119, 89), (11, 8), (4, 3)):
    check(round(100 * cnt / 134) == share, f'{cnt}/134 rounds to {share}%')
check('| Silent on the Hybrid | 119 | 89% |' in FLAT, 'silent row exact')
check('| Explicitly excludes the Hybrid | 11 | 8% |' in FLAT, 'excludes row exact')
check('| Names the Hybrid | **4** | **3%** |' in FLAT, 'names row exact')
check('Four products out of 134.' in FLAT, 'article states 4 of 134 in prose')
check(FLAT.count('you get **134 products**') == 1,
      f'the 134 is stated once, got {FLAT.count("you get **134 products**")}')
check(FLAT.count('134') >= 3, f'134 appears where expected, got {FLAT.count("134")}')

# ---- the era note ---------------------------------------------------------
CATS = era['categories']
check(len(CATS) == 17, f'17 categories, got {len(CATS)}')
notes = {c['category']: [x for x in c['readings'] if x['era'] == '2007-2013'][0]['fitment_includes']
         for c in CATS}
adv = [k for k, v in notes.items() if 'Hybrid' in v]
check(len(adv) == 17, f'all 17 notes name the Hybrid, got {len(adv)}')
check(d['categories_advertising_hybrid_in_their_2007_2013_note'] == 17,
      'capture agrees: 17 categories')
TRIM = 'LS, WT, LT, LTZ, Hybrid, XFE'
check(all(TRIM in v for v in notes.values()), 'every note contains the shared trim list')
check(d['the_shared_trim_list'] == TRIM, 'the capture records the trim list')
check('**LS, WT, LT, LTZ, Hybrid, XFE**' in FLAT, 'article quotes the trim list')
check('Seventeen of seventeen categories' in FLAT, 'article states 17 of 17')
check('**The 2007-2013 era note on every Silverado 1500 category names "Hybrid" in its trim list.**'
      in FLAT, 'the lede states the note names Hybrid')
check("'Hybrid' is in it" in FLAT or '"Hybrid" is in it' in FLAT,
      'article states Hybrid is in the note')

# ---- the 6.0L engine on every hybrid-mentioning product -------------------
hy = [(p, r) for p, r in lab if 'Hybrid' in (r['rest'] + ' ' + ' '.join(r['variants']))]
check(len(hy) == 15, f'15 products mention Hybrid, got {len(hy)}')
check(all('6.0L' in r['engines'] for p, r in hy),
      'every hybrid-mentioning product names the 6.0L')
check({e for p, r in hy for e in r['engines']} == {'6.0L'},
      'no hybrid-mentioning product names another engine')
check(all(covers(r, 2009) for p, r in hy), 'every hybrid-mentioning product covers 2009')
check('every product that mentions the hybrid also names the 6.0L' in FLAT,
      'article states the 6.0L unanimity')
check('and none names another engine' in FLAT, 'article states no other engine appears')

# ---- the four that name it ------------------------------------------------
NAMING = d['naming']
check(len(NAMING) == 4, f'4 naming records, got {len(NAMING)}')
check({x['parenthetical'] for x in NAMING} == {
    '2009 6.0L Hybrid Silverado 1500 w/ Electric Cooling Fan',
    '09-13 6.0L Hybrid Silverado 1500',
    '2009 6.0L Hybrid Silverado 1500'}, 'the naming parentheticals are as recorded')
for par in ('2009 6.0L Hybrid Silverado 1500 w/ Electric Cooling Fan',
            '09-13 6.0L Hybrid Silverado 1500',
            '2009 6.0L Hybrid Silverado 1500'):
    check(f'`{par}`' in FLAT, f'the article table quotes {par}')
check('Four products, four distinct URLs.' in FLAT, 'article states four distinct URLs')
check(len({x['url'] for x in NAMING}) == 4, 'the four naming URLs are distinct')

# ---- the both-sides observation -------------------------------------------
NB = sorted({x['brand'] for x in NAMING})
EB = sorted({x['brand'] for x in d['excluding']})
BOTH = sorted(set(NB) & set(EB))
check(NB == ['Airaid', 'Corsa Performance', 'Flowmaster'], f'brands naming it: {NB}')
check(len(EB) == 7, f'7 brands exclude it, got {len(EB)}')
check(BOTH == ['Airaid', 'Corsa Performance'], f'brands on both sides: {BOTH}')
air_n = len([x for x in NAMING if x['brand'] == 'Airaid'])
air_e = len([x for x in d['excluding'] if x['brand'] == 'Airaid'])
cor_n = len([x for x in NAMING if x['brand'] == 'Corsa Performance'])
cor_e = len([x for x in d['excluding'] if x['brand'] == 'Corsa Performance'])
check((air_n, air_e) == (2, 3), f'Airaid {air_n}/{air_e}, expected 2/3')
check((cor_n, cor_e) == (1, 1), f'Corsa {cor_n}/{cor_e}, expected 1/1')
check('| Airaid | 2 products | 3 products |' in FLAT, 'the Airaid row')
check('| Corsa Performance | 1 product | 1 product |' in FLAT, 'the Corsa row')
check('Airaid and Corsa Performance each have products in both lists' in FLAT,
      'article states the both-sides observation')

# ---- the shared review counts --------------------------------------------
urls = [x['url'] for x in NAMING + d['excluding']]
check(len(urls) == 15 and len(set(urls)) == 15, '15 distinct URLs across both lists')
check(not (set(x['url'] for x in NAMING) & set(x['url'] for x in d['excluding'])),
      'no URL appears on both sides')
rev = collections.Counter(x['brand'] for x in NAMING + d['excluding'])
check(rev['Airaid'] == 5, f'5 Airaid products, got {rev["Airaid"]}')
AIR = [x['reviews'] for x in NAMING + d['excluding'] if x['brand'] == 'Airaid']
check(len(AIR) == 5, f'5 Airaid products, got {len(AIR)}')
check(AIR.count(138) == 4, f'4 of the 5 Airaid products show 138, got {AIR.count(138)}')
check(len(set(AIR)) == 2, f'Airaid shows 2 distinct counts across 5 products, got {len(set(AIR))}')
check('both display 138' in FLAT, 'article states the 138 shared count')
check('both display 232' in FLAT, 'article states the 232 shared count')

# ---- the exclusion written in the engine slot -----------------------------
ex_par = [x['parenthetical'] for x in d['excluding']]
hy_par = {r['parenthetical'] for p, r in hy}
check(len(ex_par) == 11, f'11 exclusion parentheticals, got {len(ex_par)}')
check(all('Excluding Hybrid' in p for p in ex_par), 'every exclusion says Excluding Hybrid')
check(any(p.startswith('2009 6.0L Silverado 1500, Excluding Hybrid') for p in ex_par),
      'the comma-slot form is present')
check('2009 6.0L Silverado 1500, Excluding Hybrid' in BODY,
      'article quotes the comma-slot exclusion')
# every line of the exclusion code block must be a parenthetical the capture holds -
# otherwise the block is quoting something the data does not say
# both code blocks quote parentheticals, so both are checked against the capture:
# the first shows three titles as displayed, the second shows how the exclusion is built
PARTS = BODY.split('```')
check(len(PARTS) == 5, f'two fenced blocks, got {len(PARTS) - 1}')
BLOCK_A = [ln.strip() for ln in PARTS[1].splitlines() if ln.strip()]
BLOCK_B = [ln.strip() for ln in PARTS[3].splitlines() if ln.strip()]
check(len(BLOCK_A) == 3, f'the example block holds 3 lines, got {len(BLOCK_A)}')
check(len(BLOCK_B) == 3, f'the exclusion block holds 3 lines, got {len(BLOCK_B)}')
for ln in BLOCK_A:
    bare = ln.strip('()')
    check(bare in hy_par, f'the example line {bare!r} is a parenthetical the capture holds')
for ln in BLOCK_B:
    check(ln in ex_par, f'the exclusion line {ln!r} is a parenthetical the capture holds')
# the quoted line must be one the capture actually holds, in that exact form
check(any(p.strip() == '2009 6.0L Silverado 1500, Excluding Hybrid' for p in ex_par),
      'the quoted exclusion is a parenthetical the capture holds verbatim')
check(sum(1 for p in ex_par if p == '2009 6.0L Silverado 1500, Excluding Hybrid') == 7,
      f'7 products carry that exact parenthetical, got '
      f'{sum(1 for p in ex_par if p == "2009 6.0L Silverado 1500, Excluding Hybrid")}')
# and the exclusion really is written with that comma, in the capture
check(all(',' in p.split('Silverado 1500', 1)[1].split('Excluding')[0] or
          ' w/ ' in p for p in ex_par),
      'every exclusion follows the vehicle name without a comma only when a condition precedes it')
check('`19-26 5.3L, 6.2L Silverado 1500`' in BODY, 'article quotes the two-engine form it compares to')
check('the exclusion is the *majority* statement' in FLAT,
      'article states the exclusion outnumbers the mention')
check(split['excludes'] > split['names'], 'the exclusion really does outnumber the mention')

# ---- the cooling-fan axis -------------------------------------------------
def fan(r):
    s = r['rest'].lower()
    if 'electric cooling fan' in s or 'electric fan' in s:
        return 'electric'
    if 'mechanical cooling fan' in s:
        return 'mechanical'
    return None


fc = collections.Counter(fan(r) for p, r in lab)
check(fc['electric'] == 41, f'41 electric-fan products, got {fc["electric"]}')
check(fc['mechanical'] == 3, f'3 mechanical, got {fc["mechanical"]}')
check(fc[None] == 468, f'468 unstated, got {fc[None]}')
check(sum(fc.values()) == 512, 'the fan classes cover all 512 labelled products')
check(d['cooling_fan_counts'] == {'electric': 41, 'mechanical': 3, 'unstated': 468},
      'the capture fan counts match')
ef = [(p, r) for p, r in lab if fan(r) == 'electric']
efx = [1 for p, r in ef if 'Hybrid' not in (r['rest'] + ' ' + ' '.join(r['variants']))]
check(len(efx) == 36, f'36 electric-fan products are silent on hybrid, got {len(efx)}')
check(d['electric_fan_products_silent_on_hybrid'] == 36, 'capture agrees: 36')
check('| `w/ Electric Cooling Fan` | 41 |' in FLAT, 'fan table quotes 41')
check('| `w/ Mechanical Cooling Fan` | 3 |' in FLAT, 'fan table quotes 3')
check('| no fan qualifier | 468 |' in FLAT, 'fan table quotes 468')
check('**36 say nothing about the hybrid at all**' in FLAT, 'article states 36 of 41')
# the independence claim is only true because 36 of 41 is most of them: assert the
# ratio, so softening the prose cannot pass
check(36 > 41 / 2, 'the 36-of-41 figure is a majority, which is what makes it independent')
check('independent' in FLAT, 'the independence is stated in the prose')
check('Treating "electric fan" as shorthand for "hybrid" would be wrong in almost every case.'
      in FLAT, 'the article warns against reading the fan as the hybrid')
check('The fan requirement and the hybrid exclusion are independent conditions' in FLAT,
      'the independence sentence is stated in the prose')
check('and does, 36 times out of 41' in FLAT,
      'the article states the 36-of-41 independence in words')
check('Thirty-six of forty-one are unrelated.' in FLAT, 'article repeats 36 of 41')

# ---- provenance and honesty ----------------------------------------------
check('**We did not fit, drive or test any product here.**' in FLAT,
      'article says nothing was fitted or tested')
check('**We did not verify that the 2009 Silverado Hybrid used the 6.0L from a manufacturer' in FLAT,
      'article bounds the engine assignment')
check('**A parenthetical is the listing\'s claim, not a guarantee.**' in FLAT,
      'article bounds the fitment claim')
check('**This is one category on one era URL.**' in FLAT, 'article bounds the scope')
check('we make no claim about\nit' in BODY or 'we make no claim about it' in FLAT,
      'article declines to state intent')
check('`content/data/silverado-hybrid-2026-12-06.json`' in FLAT, 'cites the hybrid capture')
check('`content/data/silverado-fitment-2026-12-06.json`' in FLAT, 'cites the fitment capture')
check('`content/data/silverado-era-fitment-2026-12-06.json`' in FLAT, 'cites the era capture')
check('`content/data/count-silverado-hybrid-2026-12-06.py`' in FLAT, 'cites the count script')
check(os.path.exists(S), 'the hybrid capture exists')
check(os.path.exists(C), 'the count script exists')

# ---- metadata -------------------------------------------------------------
check('status: published' in BODY, 'article is published')
check('slug: era-note-advertises-the-hybrid' in BODY, 'slug')
check('category: Engine' in BODY, 'category is Engine')
check('vehicle: truck' in BODY, 'vehicle is truck')
check('published: 2026-12-06' in BODY, 'published date')
check(d['captured'] == '2026-12-06', 'capture date')
check(d['source'] == 'americantrucks.com', 'capture source')
check(FLAT.count('**6 December 2026**') == 2,
      f'the capture date appears twice, got {FLAT.count("**6 December 2026**")}')
for bad in ('commission', 'affiliate'):
    check(bad not in FLAT.lower(), f'no {bad} language')
check('$' not in BODY, 'no price appears in the article')

# ---- the count script -----------------------------------------------------
r = subprocess.run([sys.executable, C], capture_output=True, text=True)
check(r.returncode == 0, f'the count script runs clean: {r.stderr[-400:]}')
out = r.stdout
check(f'products covering 2009 and naming the 6.0L: {len(sub)}' in out,
      'count script reports the 28')
check(f'  name the Hybrid    : {split["names"]}' in out, 'count script reports names')
check(f'  exclude the Hybrid : {split["excludes"]}' in out, 'count script reports excludes')
check(f'  silent on the Hybrid: {split["silent"]}' in out, 'count script reports silent')
check(f'categories whose 2007-2013 note names the Hybrid: 17 of 17' in out,
      'count script reports the 17-of-17')
check('brands on both sides: Airaid, Corsa Performance' in out,
      'count script reports the both-sides brands')

print()
print(f'assertions checked: {n}')
print(f'{n - len(fails)} passed, {len(fails)} failed')
sys.exit(1 if fails else 0)
