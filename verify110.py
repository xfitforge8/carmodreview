"""Verify every claim in article 110 against the Brand facet capture.

The article's spine is a subtraction that has to reconcile: thirty brands summing to 731
against a listing of 838, with 107 products unaccounted for, and the article claims 106
of them are demonstrably unbranded. Each term is recomputed from the capture rather than
trusted from the prose.

Five shapes in this article invite a false pass, so each is guarded:

  * "the group is rendered twice" is easy to assert and easy to get wrong. The two
    blocks are compared name for name, count for count and target for target, so a
    mutation to any single field of either block breaks it;

  * "106 products name no brand" is a claim over absences and passes trivially if the
    card list is short or the titles are empty. The 827 products are checked to exist
    and every title is checked to be a real product name before the absence is trusted;

  * "an unmatched brand serves eight cards" is a claim about a fallback, and eight cards
    is also a plausible real result. The listed-brand probes are asserted to carry a
    counter in the same check, so the two behaviours cannot be confused;

  * the same figure is stated in the prose, in a table, and in the data. Any number the
    article quotes is asserted in the form the reader sees it, not only in the JSON;

  * the brand table is 30 rows long and a wrong cell in it is invisible to every
    aggregate, so each row is checked against its own count.

Run: python3 verify110.py
"""
import collections
import json
import os
import re
import sys

A = 'content/articles/110-brand-filter-731-of-838.md'
DATA = 'content/data/silverado-exhaust-brand-facet-2026-12-06.json'
COUNT = 'content/data/count-silverado-exhaust-brand-2026-12-06.py'

FAILED = []
CHECKED = [0]


def check(ok, what):
    CHECKED[0] += 1
    if not ok:
        FAILED.append(what)
        print(f'  FAIL  {what}')


BODY = open(A, encoding='utf-8').read()
FLAT = re.sub(r'\s+', ' ', BODY)
D = json.load(open(DATA, encoding='utf-8'))

TOTAL = 838
OPTS = D['brand_group']['options']
FIRST, SECOND = OPTS[:30], OPTS[30:]
COUNTS = {o['name']: int(o['count']) for o in FIRST}
BRAND_SUM = 731
UNBRANDED = 106
PRODUCTS = 827

# ---- the capture is complete ----------------------------------------------
check(D['captured'] == '2026-12-06', 'the capture is dated 6 December 2026')
check(D['listing_total'] == TOTAL, f'the listing counter is {TOTAL}')
check(D['fails'] == [], f'the capture recorded no failures, got {D["fails"]}')
check(D['rail_showing'] == 'Showing 1-30 of 838 Exhaust Systems',
      f'the rail read the category head, got {D["rail_showing"]!r}')

# ---- the group is rendered twice ------------------------------------------
check(len(OPTS) == 60, f'the Brand group holds 60 option nodes, got {len(OPTS)}')
check(len(set(o['name'] for o in OPTS)) == 30,
      f'those nodes carry 30 distinct names, got {len(set(o["name"] for o in OPTS))}')
check([o['name'] for o in FIRST] == [o['name'] for o in SECOND],
      'the second block repeats the first block name for name')
check([o['count'] for o in FIRST] == [o['count'] for o in SECOND],
      'the two blocks carry the same counts in the same order')
check([o['target'] for o in FIRST] == [o['target'] for o in SECOND],
      'the two blocks carry the same filter targets in the same order')
check(all(o['hidden'] for o in SECOND), 'the entire second block is hidden')
check(sum(1 for o in FIRST if not o['hidden']) == 8,
      'eight brands are visible without expanding')
check(sum(1 for o in FIRST if o['hidden']) == 22,
      'twenty-two brands sit behind the expander')
# the expander states the same number in two separate places - the block's own text
# and the trigger element - and the number is only meaningful if it is the hidden count
HIDDEN_N = sum(1 for o in FIRST if o['hidden'])
check(HIDDEN_N == 22, f'twenty-two brands are hidden, got {HIDDEN_N}')
check(any('Show 22 More' in t for t in D['expander']['brand_block_text']),
      'the block text carries a Show 22 More trigger')
check([e['text'] for e in D['expander']['expanders']] == ['Show 22 More'],
      f'the trigger element itself reads Show 22 More, got '
      f'{[e["text"] for e in D["expander"]["expanders"]]}')
check(any(f'Show {HIDDEN_N} More' in t for t in D['expander']['brand_block_text']),
      'the reveal count matches the number of hidden brands')
check(D['expander']['facet_nodes'] == 101,
      f'the whole rail holds 101 facet nodes, got {D["expander"]["facet_nodes"]}')

# ---- what the counts add up to --------------------------------------------
check(sum(COUNTS.values()) == BRAND_SUM,
      f'the 30 brands sum to {BRAND_SUM}, got {sum(COUNTS.values())}')
DOUBLED = sum(int(o['count']) for o in OPTS)
check(DOUBLED == 1462, f'summing all 60 nodes gives 1462, got {DOUBLED}')
check(DOUBLED == 2 * BRAND_SUM, 'the naive sum is exactly double the true sum')
check(TOTAL - BRAND_SUM == 107, 'the gap against the listing is 107')

ORDER = sorted(COUNTS.items(), key=lambda kv: -kv[1])
check(sum(c for _, c in ORDER[:5]) == 425, 'the top five brands carry 425')
check(sum(c for _, c in ORDER[:10]) == 593, 'the top ten carry 593')
check(round(425 / BRAND_SUM * 100) == 58, 'the top five are 58% of the branded products')
check(round(593 / BRAND_SUM * 100) == 81, 'the top ten are 81%')
# the percentage is a rounded share, so the ratio itself has to be re-derived, not
# trusted; a figure that only appears in the prose has nothing else to catch it
CHECKED_PCT = [c for _, c in ORDER[:5]]
check(sum(CHECKED_PCT) == 425, 'the five that make the percentage add to 425')
check(round(sum(CHECKED_PCT) / BRAND_SUM * 100) == 58, '425 of 731 rounds to 58%')
ONE = [n for n, c in COUNTS.items() if c == 1]
TWO = [n for n, c in COUNTS.items() if c == 2]
check(sorted(ONE) == ['Bigboz Exhaust', 'Xforce'],
      f'exactly two brands hold one product, got {sorted(ONE)}')
check(len(TWO) == 6, f'six brands hold two products, got {len(TWO)}')
check(len(ONE) + len(TWO) == 8, 'eight brands hold one or two products')

# ---- XForce and Xforce ----------------------------------------------------
PROBES_X = D['probes']
check(COUNTS.get('XForce') == 5, 'the rail gives XForce 5')
check(COUNTS.get('Xforce') == 1, 'the rail gives Xforce 1')
check(COUNTS['XForce'] + COUNTS['Xforce'] == 6, 'the two entries sum to six')
check([o['target'] for o in FIRST if o['name'] == 'XForce'][0] !=
      [o['target'] for o in FIRST if o['name'] == 'Xforce'][0],
      'the two entries point at different filter URLs')
# the split is a claim about the six cards, not only about the rail's arithmetic, so
# the lowercase spelling is counted off the cards themselves
XUP_CARDS = PROBES_X['listed_Xforce_lower']['cards']
check(len([c for c in XUP_CARDS if 'Xforce ' in c['text']]) == 1,
      'exactly one of the six cards spells the brand lowercase')
check(len([c for c in XUP_CARDS if 'XForce ' in c['text']]) == 5,
      'five of the six cards spell it uppercase')
UP = D['xforce']['upper']
LO = D['xforce']['lower']
check(UP['showing'] == 'Showing 1-6 of 6 Exhaust Systems',
      f'Brand=XForce returns 1-6 of 6, got {UP["showing"]!r}')
check(LO['showing'] == 'Showing 1-6 of 6 Exhaust Systems',
      f'Brand=Xforce returns 1-6 of 6, got {LO["showing"]!r}')
# the same six is also recorded by the lower-case probe, a third copy of the fact
check(PROBES_X['listed_Xforce_lower']['showing'] == 'Showing 1-6 of 6 Exhaust Systems',
      f'the third copy of the Xforce result agrees, got '
      f'{PROBES_X["listed_Xforce_lower"]["showing"]!r}')
UP_SET = {c['url'] for c in UP['cards']}
LO_SET = {c['url'] for c in LO['cards']}
check(D['xforce']['same_set'], 'the capture recorded the two sets as identical')
check(UP_SET == LO_SET, 'both XForce URLs return the same product set')
check(len(UP_SET) == 6, f'that set holds six products, got {len(UP_SET)}')
check(UP['n'] == 6 and LO['n'] == 6, 'both reads counted six cards')
# the probe URL and the upper read are the same URL, so they must agree
check(PROBES_X['listed_Xforce_lower']['url'] == LO['url'],
      'the lowercase probe and the lowercase read are the same URL')
# exactly one of the six cards spells the brand lowercase
LOWER_CARDS = [c for c in UP['cards'] if 'Xforce' in c['text'] and 'XForce' not in c['text']]
UPPER_CARDS = [c for c in UP['cards'] if 'XForce' in c['text']]
check(len(LOWER_CARDS) == 1, f'exactly one card spells it Xforce, got {len(LOWER_CARDS)}')
check(len(UPPER_CARDS) == 5, f'five cards spell it XForce, got {len(UPPER_CARDS)}')
check('Workhorse Series Dual' in LOWER_CARDS[0]['text'],
      'the lowercase card is the Workhorse Series Dual')
# the article quotes that card by name and makes it the whole explanation for the second
# brand, so the product it names is pinned, not just the series
check('Save Xforce Workhorse Series Dual Exhaust System; Rear Exit' in
      LOWER_CARDS[0]['text'],
      'the lowercase card reads as the article quotes it')
check('Xforce Workhorse Series Dual' in FLAT,
      'the article names the product whose spelling split the brand')
# The rail's split is a spelling split and nothing more, which is only true if the
# uppercase five are spelled uppercase and no second product is involved. The other
# Workhorse in the set is the Single, and it is one of the five uppercase cards - so
# "Workhorse" being on both sides is expected, and the Dual must be the only lowercase.
check(any('Workhorse Series Single' in c['text'] for c in UPPER_CARDS),
      'the other Workhorse product, the Single, is uppercase')
check(not any('Workhorse Series Dual' in c['text'] for c in UPPER_CARDS),
      'the Dual Workhorse is not among the five uppercase cards')
check(len([c for c in UP['cards'] if 'Workhorse' in c['text']]) == 2,
      'exactly two of the six XForce products are Workhorse Series')

# The same six cards are stored four times: under the lowercase probe, under
# xforce.lower, under xforce.upper, and their texts again in loudness_titles. A figure
# kept in more than one place lets a mutation land where nothing reads, so every copy is
# asserted to agree. The loudness half of that is checked in the card-names block, once
# TITLES has been read.
PROBE_XCARDS = PROBES_X['listed_Xforce_lower']['cards']
for label, cards in (('the lowercase read', LO['cards']),
                     ('the uppercase read', UP['cards'])):
    check([c['url'] for c in cards] == [c['url'] for c in PROBE_XCARDS],
          f'{label} serves the probe cards in the same order')
    check([c['text'] for c in cards] == [c['text'] for c in PROBE_XCARDS],
          f'{label} carries the same card text as the probe')
WORKHORSE_URL = LOWER_CARDS[0]['url']
check(sum(1 for c in PROBE_XCARDS if 'Workhorse Series Dual' in c['text']) == 1,
      'exactly one of the six cards is the Workhorse Series Dual')

# ---- the card names -------------------------------------------------------
TITLES = D['loudness_titles']
check(len(TITLES) == PRODUCTS, f'{PRODUCTS} distinct products carry a card, '
                               f'got {len(TITLES)}')
check(D['loudness_card_count'] == TOTAL,
      f'the loudness walk serves {TOTAL} cards, got {D["loudness_card_count"]}')
check(all(isinstance(t, str) and len(t.strip()) >= 30 for t in TITLES.values()),
      'every card text is long enough to hold a product name')

# the XForce cards are the fourth copy of a fact this article states, so the loudness
# walk is checked against them here, where TITLES has been read
check(WORKHORSE_URL in TITLES,
      'the Workhorse Dual card also appears in the loudness walk')
check(TITLES[WORKHORSE_URL].startswith('Save Xforce Workhorse Series Dual Exhaust System'),
      f'the loudness copy of the Workhorse card spells it the same way, got '
      f'{TITLES[WORKHORSE_URL][:60]!r}')
XURLS = {c['url'] for c in PROBE_XCARDS}
check(XURLS <= set(TITLES),
      f'all six XForce cards appear in the loudness walk, missing '
      f'{len(XURLS - set(TITLES))}')
for c in PROBE_XCARDS:
    # the loudness walk stores a clipped card (160 characters), so the two copies agree
    # on a prefix rather than in full; the prefix is required to be long enough to
    # carry the product name and the spelling, which is what the article rests on
    loud = TITLES[c['url']]
    check(loud == c['text'][:len(loud)],
          f'the loudness copy of XForce card {c["i"]} matches the probe text')
    check(len(loud) >= 120,
          f'the loudness copy of XForce card {c["i"]} is long enough to identify it')


def card_name(t):
    t = re.sub(r'^Save (Sale )?(New )?(\(\d+\) |\(\d+\+\) )?'
               r'(Customer Photos \(\d+\) |Customer Photos \(\d+\+\) )?'
               r'(Open Box Only )?(Clearance )?', '', t)
    i = t.find('(')
    return (t[:i] if i > 0 else t).strip()


NAMED = [u for u, t in TITLES.items() if any(b in card_name(t) for b in COUNTS)]
UNNAMED = [card_name(t) for u, t in TITLES.items()
           if not any(b in card_name(t) for b in COUNTS)]
check(len(NAMED) == 721, f'721 card names a listed brand, got {len(NAMED)}')
check(len(UNNAMED) == UNBRANDED, f'{UNBRANDED} card names none, got {len(UNNAMED)}')
check(len(NAMED) + len(UNNAMED) == PRODUCTS, 'the two groups account for all 827')
check(len(set(UNNAMED)) == 36,
      f'the unbranded products carry 36 distinct names, got {len(set(UNNAMED))}')
check(all(len(n) > 0 for n in UNNAMED), 'no unbranded card resolves to an empty name')
# none of the 36 may silently contain a listed brand
check(not any(any(b in n for b in COUNTS) for n in UNNAMED),
      'no "unbranded" name actually contains a listed brand')

# the names the article quotes must be real entries in that set
QUOTED = ['2.50-Inch Aluminized Dual Exhaust System with HVS Welded Muffler; Middle Side Exit',
          '3.50-Inch Stainless Single Exhaust System with HVS Welded Muffer; Side Exit',
          'Aluminized Deep-Tone Dual Exhaust System with Stainless Angle Tips; Rear Exit',
          'Stainless Deep-Tone Dual Exhaust System with Stainless Angle Tips; Rear Exit',
          'Mach 40 Dual Exhaust System with Black Tips; Side Exit',
          'Mach 44 Dual Exhaust System with Polished Tips; Side Exit',
          'Dual Exhaust System with Polished Tips; Rear Exit',
          'Single Exhaust System; Side Exit']
for q in QUOTED:
    check(q in UNNAMED, f'the quoted unbranded name {q!r} is really one of the 106')
    check(q in FLAT, f'the article quotes the unbranded name {q!r}')

# ---- what an unknown brand does -------------------------------------------
PROBES = D['probes']
LISTED = ['listed_Borla', 'listed_Corsa_Performance', 'listed_Xforce_lower']
UNLISTED = ['unlisted_TOTALFLOW', 'unlisted_Magnaflow_typo']
for k in LISTED:
    check(k in PROBES, f'the capture probes {k}')
    v = PROBES[k]
    check(v['showing'].startswith('Showing '), f'{k} is a listed brand and carries a counter')
    check(v['results_n'] in (6, 30), f'{k} returns a real result grid')
check(PROBES['listed_Borla']['showing'] == 'Showing 1-30 of 102 Exhaust Systems',
      'Borla announces 102')
check(PROBES['listed_Corsa_Performance']['showing'] == 'Showing 1-30 of 46 Exhaust Systems',
      'Corsa Performance announces 46')
for k in UNLISTED:
    check(k in PROBES, f'the capture probes {k}')
    v = PROBES[k]
    check(v['showing'] == '', f'{k} is an unmatched brand and serves no counter')
    check(v['results_n'] == 8, f'{k} serves 8 fallback cards, got {v["results_n"]}')
check(PROBES['unlisted_empty']['showing'] == 'Showing 1-30 of 838 Exhaust Systems',
      'an empty Brand filter returns the unfiltered category')
check(PROBES['unlisted_empty']['results_n'] == 30, 'the empty filter serves 30 cards')
check(PROBES['control_no_brand']['showing'] == 'Showing 1-30 of 838 Exhaust Systems',
      'the no-parameter control matches the empty filter')

FB = D['fallback']
check(set(FB) == {'TOTALFLOW', 'Corsa', 'CONTROL'}, 'the fallback was measured on three URLs')
check(FB['TOTALFLOW']['showing'] == '' and FB['TOTALFLOW']['results_n'] == 8,
      'an unmatched brand serves 8 cards and no counter')
check(FB['CONTROL']['showing'] == 'Showing 1-30 of 838 Exhaust Systems',
      'the control serves 30 cards and a counter')
check(all(len(v['grids']) == 1 for v in FB.values()),
      'each read found exactly one result grid, so the fallback is not a second grid')
check(all(v['grids'][0]['cls'] == 'col_9 image_grid results' for v in FB.values()),
      'the fallback grid carries the same class as a real result grid')

# The article names what is in the fallback grid - "a cold air intake, a throttle body
# spacer, a set of LED tail lights, a tuner" - and says none of them are exhaust
# systems. That is a claim about card text, so it is read off the cards; a check that
# only counts cards would let any contents at all pass.
FBC = PROBES['unlisted_TOTALFLOW']['cards']
check(len(FBC) == 8, f'the fallback grid holds eight cards, got {len(FBC)}')
NAMED_KINDS = {'cold air intake': 'Cold Air Intake',
               'throttle body spacer': 'Throttle Body Spacer',
               'led tail lights': 'LED Tail Lights',
               'tuner': 'Tuner'}
for phrase, card_frag in NAMED_KINDS.items():
    hits = [c for c in FBC if card_frag in c['text']]
    check(len(hits) >= 1,
          f'the fallback grid really holds a {phrase}, got {len(hits)}')
    check(phrase in FLAT.lower(), f'the article names the {phrase}')
check(sum(1 for c in FBC if 'Cold Air Intake' in c['text']) >= 2,
      'more than one fallback card is a cold air intake')
check(not any('Exhaust System' in c['text'] for c in FBC),
      'no card in the fallback grid is an exhaust system')
check('not exhaust systems' in FLAT.lower() or
      'not exhaust systems' in FLAT,
      'the article says the fallback cards are not exhaust systems')
# the two unmatched brands serve the same eight cards, which is what makes the
# fallback a fixed panel rather than a search result
check([c['url'] for c in PROBES['unlisted_Magnaflow_typo']['cards']] ==
      [c['url'] for c in FBC],
      'both unmatched brands serve the same eight cards in the same order')

# ---- the article's brand table --------------------------------------------
def table_rows():
    """Every two-column brand row in the article, in order."""
    out = []
    for m in re.finditer(r'^\|\s*([^|*\n][^|\n]*?)\s*\|\s*\*{0,2}([\d,]+)\*{0,2}\s*\|\s*$',
                         BODY, re.M):
        out.append((m.group(1).strip(), int(m.group(2).replace(',', ''))))
    return out


ROWS = table_rows()
BRAND_ROWS = [(n, c) for n, c in ROWS if n in COUNTS]
check(len(BRAND_ROWS) == 30,
      f'the article tabulates all 30 brands, got {len(BRAND_ROWS)}')
check([n for n, _ in BRAND_ROWS] == [n for n, _ in ORDER],
      'the article tabulates the brands in rank order')
for n, c in BRAND_ROWS:
    check(c == COUNTS[n], f'the article gives {n} its real count {COUNTS[n]}, got {c}')
SUM_CELL = [c for n, c in ROWS if n.strip(' *') == 'Sum']
check(SUM_CELL == [BRAND_SUM], f'the article states the Sum as {BRAND_SUM}, got {SUM_CELL}')
check('| **Sum** | **731** |' in FLAT, 'the brand table closes on a bold 731')

# The table is the claim a reader actually sees, so it is verified as a document and
# not only as a set of cells. The block is cut out of the body and read line by line,
# which is the only way to see order, duplication and a missing row at once: comparing
# rows by value cannot, because 'Borla 102' appears in both the table and the prose.
def table_block(header_cell, second_header):
    """The contiguous run of table lines under a given header, as parsed rows."""
    lines = BODY.split('\n')
    for i, ln in enumerate(lines):
        if ln.startswith('|') and header_cell in ln and second_header in ln:
            start = i
            break
    else:
        return []
    out = []
    for ln in lines[start + 2:]:          # skip the header and the separator
        if not ln.startswith('|'):
            break
        cells = [c.strip().strip('*').strip() for c in ln.strip('|').split('|')]
        out.append(cells)
    return out


BRAND_BLOCK = table_block('| Brand |', 'Products')
check(len(BRAND_BLOCK) == 31,
      f'the brand table is exactly 31 rows: 30 brands and a Sum, got {len(BRAND_BLOCK)}')
check([r[0] for r in BRAND_BLOCK[:-1]] == [n for n, _ in ORDER],
      f'the brand table lists the 30 brands in rank order, got '
      f'{[r[0] for r in BRAND_BLOCK[:-1]][:5]}...')
check(len(set(r[0] for r in BRAND_BLOCK[:-1])) == 30,
      'no brand is listed twice in the table')
check([int(r[1]) for r in BRAND_BLOCK[:-1]] == [c for _, c in ORDER],
      'every table cell carries the count that ranks it there')
check(BRAND_BLOCK[-1] == ['Sum', '731'],
      f'the last table row is the Sum, got {BRAND_BLOCK[-1]}')
# a table whose cells drift must also stop summing to its own stated total
check(sum(int(r[1]) for r in BRAND_BLOCK[:-1]) == BRAND_SUM,
      f'the table rows add to its own Sum of {BRAND_SUM}, got '
      f'{sum(int(r[1]) for r in BRAND_BLOCK[:-1])}')

# ---- the other tables -----------------------------------------------------
def row_for(label):
    m = re.search(r'\|\s*\*{0,2}' + re.escape(label) + r'\*{0,2}\s*\|(.+?)\|\s*\n', BODY)
    check(bool(m), f'the article has a row for {label!r}')
    if not m:
        return []
    return [c.strip().replace('*', '') for c in m.group(1).split('|') if c.strip()]


check(row_for('Option nodes in the group') == ['60'], 'the node-count row reads 60')
check(row_for('Distinct brand names') == ['30'], 'the distinct-name row reads 30')
check(row_for('Brands visible without expanding') == ['8'], 'the visible row reads 8')
check(row_for('Revealed by `Show 22 More`') == ['22'], 'the revealed row reads 22')
check(row_for('Sum of all 60 node counts') == ['1462'], 'the naive-sum row reads 1462')
check(row_for('Sum of the 30 brands, once each') == ['**731**'] or
      row_for('Sum of the 30 brands, once each') == ['731'],
      f'the true-sum row reads 731, got {row_for("Sum of the 30 brands, once each")}')

check(row_for('Card names one of the 30 brands') == ['721'], 'the named row reads 721')
check(row_for('Card names none of them') == ['**106**'] or
      row_for('Card names none of them') == ['106'],
      f'the unnamed row reads 106, got {row_for("Card names none of them")}')
check(row_for('Distinct exhaust products') == ['**827**'] or
      row_for('Distinct exhaust products') == ['827'],
      f'the product row reads 827, got {row_for("Distinct exhaust products")}')

# the probe table states each URL's behaviour
check('`Brand=Borla` (listed)' in FLAT, 'the probe table names Borla')
check('`Brand=TOTALFLOW` (not listed)' in FLAT, 'the probe table names TOTALFLOW')
check('`Brand=Magnaflo` (not listed, typo)' in FLAT, 'the probe table names the typo')
check('`Brand=` (empty)' in FLAT, 'the probe table names the empty filter')
check(FLAT.count('no counter at all') == 2,
      f'both unmatched brands are shown with no counter, got '
      f'{FLAT.count("no counter at all")}')

# ---- the figures the prose states -----------------------------------------
for frag in ('731', '838', '107', '106', '827', '1462', '425', '593', '721', '36', '60', '30'):
    check(frag in FLAT, f'the article states the figure {frag}')
check('**The top five brands carry 425 of the 731 products, 58% of '
      'everything the filter can show.**' in FLAT,
      'the prose states the top-five figure and its share together')
check('The top ten carry 593, or 81%.' in FLAT,
      'the prose states the top-ten figure and its share together')
check('**5 + 1 = 6, and six is what either URL gives you.**' in FLAT,
      'the prose states the XForce arithmetic')
# the doubling is claimed twice - once beside the table, once in the use-list - so both
# copies are counted. Found-once passes over a deleted second copy.
check(FLAT.count('renders every brand twice') == 2,
      f'the doubling is stated in both places it belongs, got '
      f'{FLAT.count("renders every brand twice")}')
check('It renders every brand twice.' in FLAT,
      'the table commentary states the doubling')
check('This group renders every brand twice.' in FLAT,
      'the use-list states the doubling')
check('it is exactly double 731' in FLAT,
      'the prose calls the naive sum exactly double')
check('Summing all sixty gives 1462' in FLAT,
      'the use-list says summing all sixty gives 1462')
check('looks like a 624-product' in FLAT,
      'the prose states the false overcount the naive sum produces')
check(1462 - TOTAL == 624, f'the naive sum overstates the category by 624, '
                           f'got {1462 - TOTAL}')
# the article's own closing arithmetic has to close
check('730' not in FLAT.replace('1730', ''), 'no 730 survives in the prose')
check(BRAND_SUM + UNBRANDED + 1 == TOTAL,
      f'the 731 + 106 + 1 reconciliation reaches {TOTAL}')
check('Thirty-six distinct names across 106 products' in FLAT,
      'the article states the 36 names across 106 products')
check('thirty brands' in FLAT.lower() or 'Thirty Brands' in FLAT,
      'the article states thirty brands')
# the one-product brands the prose names
check('Bigboz Exhaust' in FLAT, 'the article names Bigboz Exhaust')
check('one apiece' in FLAT, 'the article says two brands hold one product apiece')

# ---- honesty and provenance -----------------------------------------------
check('We did not fit, drive or listen' in FLAT,
      'the article discloses that nothing was fitted or driven')
check('This is one category, not the site' in FLAT,
      'the article bounds the finding to one category')
check('"No brand in the name" is not "no manufacturer"' in FLAT,
      'the article separates a missing name from a missing manufacturer')
check('was not measured' in FLAT,
      'the article marks the fallback contents as unmeasured')
check('we make no claim about it' in FLAT,
      'the article explicitly declines to claim why')
check('commission' not in FLAT.lower(), 'no commission language appears')
check('affiliate' not in FLAT.lower(), 'no affiliate language appears')
check('we earn' not in FLAT.lower(), 'no earnings language appears')
check('`content/data/silverado-exhaust-brand-facet-2026-12-06.json`' in FLAT,
      'the article cites the capture')
check('`content/data/count-silverado-exhaust-brand-2026-12-06.py`' in FLAT,
      'the article cites the count script')
for p in (DATA, COUNT):
    check(os.path.exists(p), f'the cited file {p} exists')

check(FLAT.count('6 December 2026') >= 3,
      f'the read date is stated where it belongs, got {FLAT.count("6 December 2026")}')
check('5 December 2026' not in FLAT, 'no stale date survives in the prose')

# ---- metadata --------------------------------------------------------------
check('status: published' in BODY, 'the article is published')
check('slug: brand-filter-731-of-838' in BODY, 'the slug is fixed')
check('vehicle: truck' in BODY, 'the vehicle axis is truck')
check('category: Exhaust' in BODY, 'the category axis is Exhaust')
check('published: 2026-12-06' in BODY, 'the published date is 6 December 2026')

# ---- report ---------------------------------------------------------------
print()
print(f'assertions checked: {CHECKED[0]}')
print(f'{CHECKED[0] - len(FAILED)} passed, {len(FAILED)} failed')
if FAILED:
    print()
    for f in FAILED:
        print(f'  FAILED: {f}')
    sys.exit(1)
sys.exit(0)
