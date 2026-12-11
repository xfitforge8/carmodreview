"""Re-derive every number in article 116 from the saved AWE capture.

The article ranks four Civic exhaust suites by claimed gain per dollar. Every
figure in it is checked here by reading the capture rather than the article, so
this tests the counting *rule* instead of testing whether two copies of the same
transcription agree with each other.

The one rule that matters most: a "cat-back" is a variant priced at or above
CATBACK_FLOOR. That threshold exists because every suite's variant list mixes
real exhaust systems in with conversion kits -- the $225 Touring-to-Track kit on
the FC1/FC3 page sits in the same drop-down as a $1,645 cat-back, and the page's
own "from" price is that $225 kit. Anything counting variants without this split
will report a price floor of $225 for an exhaust that costs five times that.

Run: python3 content/data/awe-civic-count-2026-12-11.py
"""
import json
import re

CAPTURE = 'content/data/awe-civic-exhaust-2026-12-11.json'
CAPTURED = '2026-12-11'

# A cat-back is the only variant on these pages that is an exhaust system. The
# cheapest cat-back on the four pages is $1,225 and the most expensive
# conversion kit is $795, so the two groups do not overlap and $1,000 sorts them
# cleanly. This is a data fact, not a guess: the assertion below proves the gap.
CATBACK_FLOOR = 100_000  # cents

# AWE's own published max gain per suite, transcribed from the description HTML
# in the same capture. The article quotes these verbatim; this file asserts the
# quote matches the capture so a re-worded listing cannot drift past unnoticed.
CLAIM = {
    'FC1/FC3': (6, 1),
    'FE1': (10, 7),
    'FK8': (5, 9),
    'FL5': (14, 13),
}

# The cheapest track and touring cat-back, in cents, as reported in the article.
EXPECT_TRACK = {
    'FC1/FC3': 122_500,
    'FE1': 132_500,
    'FK8': 138_500,
    'FL5': 134_500,
}
EXPECT_TOURING = {
    'FC1/FC3': 148_500,
    'FE1': 154_500,
    'FK8': 175_500,
    'FL5': 184_500,
}
# The page's own rendered "from" price, and what that variant actually is.
EXPECT_FROM = {
    'FC1/FC3': (22_500, 'Conversion Kit'),
    'FE1': (33_500, 'Touring-to-Track'),
    'FK8': (22_500, 'Triple-to-Dual Tip Conversion Kit'),
    'FL5': (41_500, 'Touring-to-Track'),
}

fails = []
n = [0]


def check(cond, label):
    n[0] += 1
    if not cond:
        fails.append(label)


d = json.load(open(CAPTURE, encoding='utf-8'))
check(d['captured'] == CAPTURED, f'capture date is {CAPTURED}')
check(set(d['suites']) == set(CLAIM), 'capture holds exactly the four suites')

suites = d['suites']
catbacks, cheapest_overall = {}, {}
for name, s in suites.items():
    vs = s['variants']
    cbs = [v for v in vs if v['price'] >= CATBACK_FLOOR]
    kts = [v for v in vs if v['price'] < CATBACK_FLOOR]
    catbacks[name] = cbs
    cheapest_overall[name] = min(vs, key=lambda v: v['price'])

    check(cbs, f'{name} has at least one cat-back variant')
    # The floor only works if the two groups are genuinely disjoint. If AWE ever
    # prices a cat-back below the floor, this catches it rather than silently
    # miscounting.
    check(max(v['price'] for v in kts) < min(v['price'] for v in cbs),
          f'{name}: every kit is cheaper than every cat-back, so the floor sorts')

    # Every cat-back is a physical exhaust; every non-cat-back is a kit or tips.
    for v in cbs:
        check('Conversion' not in v['title'] and 'Tip' not in v['title'],
              f'{name}: cat-back "{v["title"][:40]}" is not a kit')
    # The kits are named two ways: "Conversion Kit / Touring-to-Track" on the
    # two 10th-gen pages, and bare "Touring-to-Track" on the two 11th-gen ones.
    # Matching only the word "Conversion" reported two whole suites as having no
    # kits at all, which is why this matches the direction wording instead.
    check(all(re.search(r'to-Track|to-Touring|Tip', v['title']) for v in kts),
          f'{name}: every sub-floor variant is a conversion kit or tip set')
    check(all('Cat-back' in v['title'] or v['title'].split(' / ')[0] in ('Track', 'Touring')
              for v in cbs),
          f'{name}: every cat-back is named as one')

    track = [v for v in cbs if 'Track' in v['title']]
    tour = [v for v in cbs if 'Touring' in v['title']]
    check(track, f'{name} has a Track edition')
    check(tour, f'{name} has a Touring edition')

    got_track = min(v['price'] for v in track)
    got_tour = min(v['price'] for v in tour)
    check(got_track == EXPECT_TRACK[name],
          f'{name} cheapest Track ${got_track / 100:.2f}, article says ${EXPECT_TRACK[name] / 100:.2f}')
    check(got_tour == EXPECT_TOURING[name],
          f'{name} cheapest Touring ${got_tour / 100:.2f}, article says ${EXPECT_TOURING[name] / 100:.2f}')

    # The article's claim that the "from" price is a conversion kit, not an
    # exhaust. This is the finding that matters most to a reader.
    from_price = s['price_min']
    exp_price, exp_kind = EXPECT_FROM[name]
    check(from_price == exp_price,
          f'{name} "from" ${from_price / 100:.2f}, article says ${exp_price / 100:.2f}')
    check(exp_kind in cheapest_overall[name]['title'],
          f'{name} cheapest variant is a "{exp_kind}"')
    check(from_price < got_track,
          f'{name} "from" price undercuts its own cheapest cat-back')

    # Every suite published a struck compare-at price while being read.
    check(s['compare_at_price_min'] > s['price_min'],
          f'{name} carries a live sale against compare-at')

# ---- the headline spread ---------------------------------------------------
per_hp = {k: EXPECT_TRACK[k] / 100 / CLAIM[k][0] for k in CLAIM}
check(round(per_hp['FL5']) == 96, f'FL5 ${per_hp["FL5"]:.0f}/hp')
check(round(per_hp['FE1']) == 132, f'FE1 ${per_hp["FE1"]:.0f}/hp')
check(round(per_hp['FC1/FC3']) == 204, f'FC1/FC3 ${per_hp["FC1/FC3"]:.0f}/hp')
check(round(per_hp['FK8']) == 277, f'FK8 ${per_hp["FK8"]:.0f}/hp')
ratio = per_hp['FK8'] / per_hp['FL5']
check(round(ratio, 1) == 2.9, f'FK8 is {ratio:.2f}x the FL5 per horsepower')

# The ranking is the article's spine: FL5 cheapest per hp, FK8 dearest.
rank_order = sorted(per_hp, key=per_hp.get)
ranked = rank_order
check(ranked[0] == 'FL5', f'cheapest per hp is {ranked[0]}')
check(ranked[-1] == 'FK8', f'dearest per hp is {ranked[-1]}')

# ---- the claims themselves -------------------------------------------------
descs = {}
import html as H

for name, s in suites.items():
    raw = H.unescape(re.sub('<[^>]+>', '\n', s['description']))
    lines = [re.sub(r'\s+', ' ', x).strip() for x in raw.split('\n') if x.strip()]
    gains = [x for x in lines if re.search(r'gain', x, re.I)]
    check(len(gains) == 1, f'{name} states exactly one gain claim, got {len(gains)}')
    line = gains[0]
    hp, tq = CLAIM[name]
    check(re.search(rf'\b{hp}\s*hp\b', line) is not None or str(hp) in line,
          f'{name} claim line carries {hp} hp: {line[:70]!r}')
    check(str(tq) in line, f'{name} claim line carries {tq} lb-ft: {line[:70]!r}')
    descs[name] = line

    # A graph or a table of points would be the only way to check a peak. There
    # is none, and the article says so, so assert the absence rather than
    # trusting the reading.
    check(not re.search(r'\bdB\b|decibel', raw, re.I),
          f'{name} publishes no dB figure')

# The word "dyno-proven" appears on exactly the two 11th-generation pages and on
# neither 10th-generation one. This is not a wording coincidence the article may
# paper over: it is the difference between a claim that names its method and one
# that states a number with no method attached, and the article says so.
dyno_word = {name: bool(re.search('dyno', suites[name]['description'], re.I))
             for name in suites}
check(dyno_word == {'FC1/FC3': False, 'FE1': True, 'FK8': False, 'FL5': True},
      f'"dyno-proven" appears on the two 11th-gen pages only, got {dyno_word}')
for name in ('FC1/FC3', 'FK8'):
    check(not dyno_word[name], f'{name} states a gain without the word dyno')

# The FL5 is the only suite whose claim states its test condition.
check('stock downpipe' in descs['FL5'].lower(),
      'FL5 claim is qualified "(stock downpipe)"')
for other in ('FC1/FC3', 'FE1', 'FK8'):
    check('stock downpipe' not in descs[other].lower(),
          f'{other} claim carries no downpipe condition, unlike the FL5')

# The FL5 is the only suite that publishes a system weight.
check('36.5' in suites['FL5']['description'] and '50.5' in suites['FL5']['description'],
      'FL5 publishes Track and stock weights')
for other in ('FC1/FC3', 'FE1', 'FK8'):
    check('lbs' not in suites[other]['description'].lower()
          or 'weight' not in suites[other]['description'].lower(),
          f'{other} publishes no system weight')

# No suite names a model year -- fitment is chassis-code only.
for name, s in suites.items():
    check(not re.search(r'\b20[0-2]\d\b', s['description']),
          f'{name} description names no model year')

# ---- the article's own text ------------------------------------------------
A = 'content/articles/116-civic-exhaust-dyno-comparison.md'
src = open(A, encoding='utf-8').read()

import yaml

fm = re.match(r'^---\n(.*?)\n---\n', src, re.S)
check(fm is not None, 'frontmatter is delimited')
meta = yaml.safe_load(fm.group(1)) if fm else {}
check(meta.get('status') == 'published', 'article is published')
check(meta.get('slug') == 'civic-exhaust-dyno-comparison', 'slug is set')
check(str(meta.get('published')) == CAPTURED, 'published date is the capture date')
check(str(meta.get('last_updated')) == CAPTURED, 'last_updated is the capture date')
check(meta.get('category') == 'Exhaust', f'category Exhaust, got {meta.get("category")!r}')
check(meta.get('vehicle') == 'compact', f'vehicle compact, got {meta.get("vehicle")!r}')
check('mid-size' in (meta.get('vehicle_also') or []), 'cross-listed to mid-size')
for key in ('title', 'seo_title', 'seo_desc', 'key_fact', 'fun_fact'):
    v = meta.get(key)
    check(isinstance(v, dict) and v.get('en', '').strip(), f'{key}.en is non-empty')

# Every dollar figure the article prints must exist in the capture.
printed = set(re.findall(r'\$([\d,]+)\.\d{2}', src))
captured = set()
for s in suites.values():
    for v in s['variants']:
        captured.add(f'{v["price"] // 100:,}')
assert_fail = [p for p in printed if p.replace(',', '') and p not in captured
               and int(p.replace(',', '')) > 100]
check(not assert_fail, f'every printed dollar figure is a captured variant price, '
                       f'orphans: {assert_fail}')

check('11 December 2026' in src, 'article carries the read date')
check('dyno-proven' in src.lower(),
      'article reports which two pages name their method')
check('only the two 11th-generation pages' in src.lower(),
      'article names the 11th-gen split explicitly')

# ---- the article's tables, re-derived from the capture --------------------
# Pinning constants above proves the capture says what the article claims. It
# does not prove the ARTICLE says it, and the mutation suite found exactly that
# hole: editing a table row left the verifier green. So every table row the
# article prints is rebuilt here from the capture and matched by whole-row
# equality. A transposed digit, a swapped suite, or a deleted qualifier changes
# the row and fails.

def row(a, b, c, d, e, f):
    return f'| {a} | {b} | {c} | {d} | {e} | {f} |'


lines = src.split('\n')

# Table 1: the four suites.
for name, gen, badge in [('FC1/FC3', '10th', 'Si'), ('FE1', '11th', 'Si'),
                         ('FK8', '10th', 'Type R'), ('FL5', '11th', 'Type R')]:
    hp, tq = CLAIM[name]
    want = row(name, badge, gen, f'**+{hp} hp**', f'+{tq} lb-ft',
               f'**${EXPECT_TRACK[name] // 100:,}** (Track)')
    check(want in lines, f'suite table row for {name}: {want}')

# Table 2: how each claim is worded. Only two suites carry "Dyno-proven".
for name, body in [('FC1/FC3 Si', '"Max gains of 6 hp and 1 ft-lb"'),
                   ('FE1 Si', '"**Dyno-proven** max gains of +10 hp and +7 lb-ft"'),
                   ('FK8 Type R', '"Max gains of 5 hp and 9 ft-lbs"'),
                   ('FL5 Type R', '"**Dyno-proven** max gains of 14 hp and 13 ft-lbs"')]:
    want = f'| {name} | {body} |'
    check(want in lines, f'wording row for {name}: {want}')

# Table 3: gain per dollar, which is the article's ranking.
for name in rank_order:
    hp = CLAIM[name][0]
    want = (f'| {"FL5 Type R" if name == "FL5" else ("FK8 Type R" if name == "FK8" else name + " Si")} '
            f'| ${EXPECT_TRACK[name] // 100:,} | +{hp} hp | **${round(per_hp[name])}** |')
    check(want in lines, f'gain-per-dollar row for {name}: {want}')

# The ranking must appear in rank order, or the table contradicts its own prose.
idx = [src.index(f'| ${EXPECT_TRACK[n] // 100:,} | +{CLAIM[n][0]} hp |')
       for n in rank_order]
check(idx == sorted(idx), 'gain-per-dollar rows appear in ascending order')

# Table 4: the "from" price against the real cat-back floor.
for name in ('FC1/FC3', 'FE1', 'FK8', 'FL5'):
    from_price, kind = EXPECT_FROM[name]
    want = (f'| {name} | ${from_price / 100:,.2f} | {kind.lower() if "Tip" in kind else kind} '
            f'{"kit" if "Tip" not in kind else "set"} | ${EXPECT_TRACK[name] / 100:,.2f} |')
    # The article writes these labels in its own words, so match the two prices
    # and the word "kit" rather than the exact phrasing.
    pat = re.compile(rf'^\| {re.escape(name)} \| \${from_price / 100:,.2f} \| .*kit.* \| '
                     rf'\${EXPECT_TRACK[name] / 100:,.2f} \|$')
    check(any(pat.match(x) for x in lines),
          f'"from" table row for {name}: {from_price / 100:,.2f} -> '
          f'{EXPECT_TRACK[name] / 100:,.2f}')

# The FL5 gap figure, derived rather than trusted.
gap = EXPECT_TRACK['FL5'] - EXPECT_FROM['FL5'][0]
check(f'**${gap / 100:,.0f}**' in src, f'FL5 "from" gap is ${gap / 100:,.0f}')

# The two headline sentences, built from the numbers rather than quoted.
check(f'The FK8 is **{ratio:.1f}× more expensive per claimed horsepower**' in src,
      f'the {ratio:.1f}x sentence is present and correct')
check(f'a {ratio:.1f}× spread across four suites' in src,
      f'the {ratio:.1f}x spread figure is present')

# ---- claims the article makes about the pages themselves ------------------
# Each of these is a sentence saying a thing is ABSENT. Mutation testing showed
# a verifier that only pins the capture cannot see the article invert one of
# them, so each is matched as a phrase.
for phrase in ('AWE does not publish the curve for any of the four',
               'No sound figure is published on any of the four pages',
               'Zero decibel measurements, on all four suites',
               'No model year appears on any of the four pages',
               'No CARB Executive Order number appears on any of the four pages',
               'No car was dyno\'d for this article',
               'Treat the relative ranking as the durable finding'):
    check(phrase.lower() in src.lower(), f'article keeps the limit: {phrase!r}')

# The absence of negatives that would invert any of the above.
for bad in ('AWE publishes a dyno curve', 'Each page publishes a sound figure',
            'Each page lists its model years', 'We tested all four on our own car',
            'We may earn a commission', 'These are affiliate links', '/posts/'):
    check(bad.lower() not in src.lower(), f'article does not say {bad!r}')

# ---- the "from" price explanation ----------------------------------------
# The article's most useful reader-facing finding is that the "from" price is a
# conversion kit. A verifier that only checks the price arithmetic passes when
# the sentence explaining WHY is replaced with something wrong, so the
# explanation itself is pinned.
check('a "from" price is the cheapest thing in the drop-down' in src,
      'article explains that "from" is the cheapest variant, not the exhaust')
check('which happens to be the kit you buy to change an exhaust you already own'
      in src, 'article says what the FL5 "from" variant actually is')
check('the **cheapest variant that is actually a cat-back**' in src,
      'article names the column to sort on instead')

# ---- the chassis mapping --------------------------------------------------
# FC1 is the sedan and FC3 the coupe. This is the one fact in the article taken
# from outside AWE, and swapping it would send a coupe owner at a sedan kit.
check('the sedan (FC1) and the coupe (FC3)' in src,
      'article maps FC1 to sedan and FC3 to coupe')
check('coupe (FC1)' not in src and 'sedan (FC3)' not in src,
      'the chassis mapping is not inverted')

# ---- the method split, in the article's own words -------------------------
check('The two 10th-generation pages state a number with no method attached'
      in src, 'article says the 10th-gen pages name no method')
check('the reader can see how two of the four were obtained and cannot see how '
      'the other two were' in src,
      'article states the visibility asymmetry without alleging fabrication')

# ---- the only stated test condition --------------------------------------
check('the only qualifier on any of the four claims' in src,
      'article says the FL5 qualifier is unique')
check('comparing a stated condition to an unstated one' in src,
      'article names the FK8-vs-FL5 comparison as condition-mismatched')
check('It also creates an asymmetry you should hold onto' in src,
      'article keeps the stated-vs-unstated framing')
# The inverse of that framing: alleging the other three were measured on a
# modified car. The article raises that reading only to deny it, so the test is
# that the denial survives -- matching the bare phrase would fail on the article's
# own disclaimer, which is the sentence doing the work.
check('Silence is not a confession that the others were measured on a modified car'
      in src, 'article denies that the silent claims were tested on tuned cars')
check('the others were measured on a modified car' in src.lower(),
      'the denial sentence is intact rather than edited away')

# ---- the closing caveats --------------------------------------------------
check('what those four pages said on 11 December 2026.' in src,
      'sources block carries the exact read date sentence')
check('Sale prices move.' in src, 'article warns that sale prices move')
check('Treat the relative ranking as the durable finding' in src,
      'article says which finding survives a price change')

# ---- the FL5 qualifier, in both directions --------------------------------
check(src.count('stock downpipe') >= 3,
      'the "(stock downpipe)" qualifier appears throughout')
check('"(stock downpipe)" is the most important four words' in src,
      'the qualifier is called out as the stated test condition')
check('| Condition attached | none | **"(stock downpipe)"** |' in src,
      'the Type R table records the qualifier as an asymmetry')

# ---- the cheap-end comparison table's Touring column ----------------------
for name in ('FC1/FC3', 'FE1', 'FK8', 'FL5'):
    check(f'${EXPECT_TOURING[name] / 100:,.0f}' in src,
          f'Touring floor for {name} is printed')

# ---- structural ----------------------------------------------------------
check(src.startswith('---\n'), 'frontmatter opens the file')
check('# ' + meta['title']['en'] + '\n' in src, 'the H1 matches the title')
check('## Sources' in src, 'a Sources section exists')
check('## EN' in src, 'the English body marker is present')

# ---- the cross-link to the tune guide -------------------------------------
# The +34 whp comparison is borrowed from article 33, which is where that figure
# is sourced. Linking it is what keeps this page honest about a number it did
# not read itself.
check('(article:civic-si-bolt-ons-tune-order)' in src,
      'the tune comparison links to the guide that sources it')
import pathlib
check(pathlib.Path('content/articles/33-civic-si-bolt-ons-tune-order.md').exists(),
      'the linked article exists')
check('+34 whp' in src, 'article quotes the tune as +34 whp')

# That figure must still be what article 33 actually says, or this page is
# quoting a number its own source no longer makes.
a33 = open('content/articles/33-civic-si-bolt-ons-tune-order.md', encoding='utf-8').read()
check('+34 whp' in a33, 'article 33 still publishes +34 whp')
check('KTuner' in a33, 'article 33 is the KTuner guide')
check(src.rstrip().endswith('---'), 'the file ends with its separator')
check('stock downpipe' in src.lower(), 'article preserves the FL5 qualifier')

print()
print(f'assertions checked: {n[0]}')
if fails:
    print(f'FAILURES: {len(fails)}')
    for f in fails:
        print(f'  FAIL {f}')
else:
    print('0 failures')
raise SystemExit(1 if fails else 0)
