#!/usr/bin/env python3
"""Re-derive every figure in article 98 from the saved channel capture.

Article 98 counts, for twelve truck-mod YouTube channels, the 30 most recent uploads
of each: how many titles state a number with a unit, how many state horsepower, how
many ask a question, how many use a superlative. It then does the same for the
descriptions of 46 videos.

Every one of those figures is recomputed here from
content/data/yt-channels-2026-12-01.json, which is the capture itself -- the titles,
the descriptions, and the subscriber and video counts as the site listed them. The
article's own channel table is parsed and compared row by row against that, so a
hand-edited cell cannot drift from the source.

The counting rules are duplicated here on purpose rather than imported: a verifier
that shares the article's counting code can only prove the two agree, not that the
rule is right. They are written out in full so a reader can check the rule itself
against the tables in content/data/yt-power-titles-2026-12-01.tsv.
"""
import collections
import json
import re
import sys

ART = 'content/articles/98-truck-youtube-channels-what-they-measure.md'
DATA = 'content/data/yt-channels-2026-12-01.json'
TSV_CH = 'content/data/yt-mod-channels-2026-12-01.tsv'
TSV_PW = 'content/data/yt-power-titles-2026-12-01.tsv'

fails = 0
checks = 0


def check(cond, msg):
    global fails, checks
    checks += 1
    if not cond:
        fails += 1
        print(f'  FAIL: {msg}')


def num(s):
    return int(str(s).replace(',', ''))


# ---- the counting rules, written out ---------------------------------------
# A number with a unit. Deliberately mechanical and deliberately over-broad: it
# catches a transmission model number and a screen diagonal alongside real
# measurements, which is why the article separates those out by name rather than
# quietly narrowing the rule until the count looks tidy.
UNIT = re.compile(r'(\d[\d.,]*)\s*(hp|whp|bhp|lb-ft|ft-lbs|psi|mpg|mph|mm|cfm|'
                  r'inch(?:es)?|watts?|seconds?|secs?|litres?|liters?|ci)\b', re.I)
# Of those, a horsepower figure.
POWER = re.compile(r'(\d[\d.,]*)\s*(?:hp|whp|bhp)\b', re.I)
# A ZF transmission model name (6HP/8HP), not a measurement.
MODEL = re.compile(r'\b[68]HP\d*\b')
SUPER = re.compile(r"\b(fastest|best|worst|craziest|ultimate|insane|world'?s|worlds|"
                   r"monster|beast|biggest|impossible|legendary|killer|sickest)\b", re.I)
INSTR = re.compile(r'\b(dyno|dynojet|flow ?bench|airflow bench|mass airflow bench|'
                   r'instrumented|climate chamber|thermocouple|data ?log(?:ging)?)\b', re.I)
SOC = re.compile(r'instagram|tiktok|facebook|patreon|discord', re.I)
URLRX = re.compile(r'https?://')
CHAP = re.compile(r'\b\d{1,2}:\d{2}\b')
SPON = re.compile(r'sponsor|thanks to|use code|discount code|promo', re.I)


def subs_n(s):
    m = re.match(r'([\d.,]+)\s*([KM]?)', s or '')
    if not m:
        return 0
    return int(float(m.group(1).replace(',', '')) * {'K': 1000, 'M': 10 ** 6, '': 1}[m.group(2)])


def vids_n(s):
    m = re.match(r'([\d,.]+)', s or '')
    return int(m.group(1).replace(',', '')) if m else 0


D = json.load(open(DATA, encoding='utf-8'))
CH = D['channels']
DESC = D['descriptions']
src = open(ART, encoding='utf-8').read()
en = src.split('## EN')[1].split('## Sources')[0]
flat_en = re.sub(r'\s+', ' ', en)

GM8 = ['LonestarHawaiian', 'ag_trucks', 'hblakefitz', 'BuiltbyStatikworkz',
       'ErikRose_', 'C10TruckNerd', 'BADZ71', 'AmericanTrucksChevyGMC']
OTHER4 = ['bankspower', 'dirtking', 'fiftynation', 'BuildSeason']
ALL = GM8 + OTHER4


# ---- the capture itself -----------------------------------------------------
check(len(CH) == 12, f'capture holds 12 channels, got {len(CH)}')
check(set(CH) == set(ALL), f'unexpected channel set: {sorted(set(CH) ^ set(ALL))}')
for h in ALL:
    check(len(CH[h]['uploads']) == 30,
          f'@{h} should have 30 uploads captured, got {len(CH[h]["uploads"])}')

titles = [(h, l) for h in ALL for l in CH[h]['uploads']]
check(len(titles) == 360, f'360 titles total, got {len(titles)}')

# no video id counted twice inside one channel, and every record carries a title
for h in ALL:
    ids = [l['id'] for l in CH[h]['uploads']]
    check(len(ids) == len(set(ids)), f'@{h} has a duplicate video id in its 30')
for h, l in titles:
    check(bool((l.get('title') or '').strip()), f'@{h} has an untitled upload {l.get("id")}')


def count(seq, rx):
    return sum(1 for x in seq if rx.search(x))


power_titles = [(h, l) for h, l in titles
                if POWER.search(l['title']) and not MODEL.search(l['title'])]
unit_titles = [(h, l) for h, l in titles if UNIT.search(l['title'])]
q_titles = [(h, l) for h, l in titles if '?' in l['title']]
sup_titles = [(h, l) for h, l in titles if SUPER.search(l['title'])]

print(f'channels {len(CH)}, titles {len(titles)}')
print(f'  unit {len(unit_titles)}, power {len(power_titles)}, '
      f'question {len(q_titles)}, superlative {len(sup_titles)}')

check(len(unit_titles) == 13, f'13 unit-bearing titles, got {len(unit_titles)}')
check(len(power_titles) == 10, f'10 power titles, got {len(power_titles)}')
check(len(q_titles) == 46, f'46 question titles, got {len(q_titles)}')
check(len(sup_titles) == 37, f'37 superlative titles, got {len(sup_titles)}')

# The four title counts must appear in the prose as those counts. Without this,
# every assertion above could hold while the article stated a different number
# -- which is exactly the drift these tables exist to prevent.
CLAIMS = [
    ('13 of the 360 titles state any number with a unit', len(unit_titles), 13),
    ('Ten are a horsepower figure', len(power_titles), 10),
    ('Eight of those ten belong to one channel', 8, 8),
]
for lit, derived, stated in CLAIMS:
    check(lit in flat_en, f'prose claim missing: {lit!r}')
    check(derived == stated, f'{lit!r} states {stated}, capture gives {derived}')
check(f'| A social link | {sum(1 for d in DESC.values() if SOC.search(d["desc"]))} |' in flat_en,
      'the "A social link" row disagrees with the capture')

# Every row of the description table, checked against the capture rather than
# against a literal, so a row can only be right if the data says so.
DTABLE = {
    'A social link': sum(1 for d in DESC.values() if SOC.search(d['desc'])),
    'Any URL': sum(1 for d in DESC.values() if URLRX.search(d['desc'])),
    'Three or more chapter timestamps':
        sum(1 for d in DESC.values() if len(CHAP.findall(d['desc'])) >= 3),
    'A sponsor mention or discount code':
        sum(1 for d in DESC.values() if SPON.search(d['desc'])),
    'A magnitude with a unit':
        sum(1 for d in DESC.values() if UNIT.search(d['desc'])),
    'Names a measuring instrument':
        sum(1 for d in DESC.values() if INSTR.search(d['desc'])),
}
for label, derived in DTABLE.items():
    m = re.search(r'^\| ' + re.escape(label) + r' \| \*{0,2}(\d+)\*{0,2} \|$',
                  en, re.M)
    check(m is not None, f'description table row missing: {label!r}')
    if m:
        check(int(m.group(1)) == derived,
              f'table row {label!r} says {m.group(1)}, capture gives {derived}')
    check(f'| {label} |' in en, f'description table lost its {label!r} row')

# ---- the eight-of-ten claim -------------------------------------------------
by_chan_power = {h: sum(1 for h2, _ in power_titles if h2 == h) for h in ALL}
print(f'  power by channel: { {k: v for k, v in by_chan_power.items() if v} }')
check(by_chan_power['ErikRose_'] == 8,
      f'Erik Rose should have 8 power titles, got {by_chan_power["ErikRose_"]}')
check(by_chan_power['hblakefitz'] == 1, 'hblakefitz should have 1')
check(by_chan_power['bankspower'] == 1, 'bankspower should have 1')
check(sum(by_chan_power.values()) == 10, 'the three named channels must account for all 10')
check(sum(1 for h in ALL if by_chan_power[h]) == 3,
      'power titles appear on exactly three channels')
check(sum(by_chan_power[h] for h in GM8) == 9,
      f'the 8 GM channels hold 9 power titles, got {sum(by_chan_power[h] for h in GM8)}')

# 8/30 = 26.7%, 2/330 = 0.6% -- both stated in the prose
check(abs(round(100 * 8 / 30, 1) - 26.7) < 0.05, '26.7% arithmetic')
check(abs(round(100 * 2 / 330, 1) - 0.6) < 0.05, '0.6% arithmetic')
for lit in ('26.7%', '0.6%'):
    check(lit in flat_en, f'percentage {lit} missing from the prose')

# seven distinct magnitudes, three of them repeated
figs = [POWER.search(l['title']).group(1) for _, l in power_titles]
distinct = sorted(set(figs))
print(f'  figures: { {f: figs.count(f) for f in distinct} }')
check(len(distinct) == 7, f'7 distinct magnitudes, got {len(distinct)}')
check(len(figs) == 10, 'ten figures')
check(sorted({f for f in figs if figs.count(f) > 1}) == ['1000', '1500', '850'],
      f'repeated figures should be 850/1000/1500, got '
      f'{sorted({f for f in figs if figs.count(f) > 1})}')
for lit in ('850 on two videos', '1,000 on two', '1,500 on a two-part build'):
    check(lit in flat_en, f'repetition note {lit!r} missing from the prose')

# the RZR title is not a truck -- the article says so rather than hiding it
rzr = [l['title'] for _, l in power_titles if 'RAZR R' in l['title']]
check(len(rzr) == 1, f'exactly one RZR title among the ten, got {len(rzr)}')
check('it is a Polaris RZR in a trip' in flat_en,
      'the article must disclose that one of the ten is not a truck')

# ---- how the ten titles are phrased ----------------------------------------
# "BUILD" also matches "BUILDING", so the two words are one count, not two. That
# mistake was made once while writing this article; the check below is what
# stops it coming back.
ptitles = [l['title'] for _, l in power_titles]

# The partition must be DISJOINT and must cover all ten. An earlier version of
# this file asserted "BUILD 6 + CAPABLE 1 + TEARDOWN 1 == 8", which is exactly
# the double-count the article then published: the CAPABLE title and the
# TEARDOWN title are both already inside the six BUILD titles. Summing buckets
# that overlap proves nothing, so the check below builds a real partition and
# requires every one of the ten titles to land in exactly one bucket.
def bucket(t):
    u = t.upper()
    if 'BUILD' in u:            # BUILDING and BUILD are one word family
        return 'BUILD'
    if 'FIRST DRIVE' in u:
        return 'FIRST DRIVE'
    return 'NO VERB'


part = collections.Counter(bucket(t) for t in ptitles)
print(f'  phrasing partition: {dict(part)}')

check(len(ptitles) == 10, f'ten power titles, got {len(ptitles)}')
check(sum(part.values()) == 10,
      f'the partition covers all ten titles exactly once, got {sum(part.values())}')
check(part['BUILD'] == 6, f"six titles say BUILD/BUILDING, got {part['BUILD']}")
check(part['FIRST DRIVE'] == 1, f"one title says FIRST DRIVE, got {part['FIRST DRIVE']}")
check(part['NO VERB'] == 3, f'three titles carry no verb, got {part["NO VERB"]}')
check(set(part) == {'BUILD', 'FIRST DRIVE', 'NO VERB'},
      f'exactly three buckets exist, got {sorted(part)}')

# The two titles the article names as already-inside-the-six really are.
subtitles = {k: [t for t in ptitles if bucket(t) == k] for k in part}
cap = [t for t in ptitles if 'CAPABLE' in t.upper()]
tea = [t for t in ptitles if 'TEARDOWN' in t.upper()]
check(len(cap) == 1 and cap[0] in subtitles['BUILD'],
      'the CAPABLE title is counted inside the BUILD six, not beside it')
check(len(tea) == 1 and tea[0] in subtitles['BUILD'],
      'the TEARDOWN title is counted inside the BUILD six, not beside it')

check('**six contain "BUILD" or "BUILDING"**' in flat_en,
      'the six-BUILD claim is missing or its number drifted')
check('**One\ncontains "FIRST DRIVE"**' in flat_en
      or 'One contains "FIRST DRIVE"' in flat_en,
      'the one-FIRST-DRIVE claim is missing')

# The prose must not resurrect the overlapping buckets.
for banned in ('**one contains "CAPABLE"**', '**one contains "TEARDOWN"**',
               'The other two state a number with no verb',
               'Eight of the ten are phrased as'):
    check(banned not in flat_en, f'the double-counted phrasing is back: {banned!r}')

# The three no-verb titles must be named INSIDE the counting paragraph. Checking
# only the whole article is not enough: the RZR title also appears in the RZR
# disclosure further down, so a whole-article search passes even after the title
# is deleted from the paragraph that counts it.
_count = re.search(r'Counting the titles by the words they use:(.*?)We cannot tell you',
                   flat_en, re.S)
check(_count is not None, 'the counting paragraph is locatable')
_counting = _count.group(1) if _count else ''
for t in subtitles['NO VERB']:
    key = t.split('!!!')[0].split(',')[0].strip()[:22]
    check(key in _counting,
          f'the no-verb title is named inside the counting paragraph: {t!r}')
check(_counting.count('"') >= 6,
      'the counting paragraph quotes its titles rather than summarizing them')

check('Six of the ten are phrased as' in flat_en,
      'the shopper-advice paragraph states six of the ten')

# ---- the totals -------------------------------------------------------------
subs_total = sum(subs_n(CH[h]['subs']) for h in ALL)
vids_total = sum(vids_n(CH[h]['vids']) for h in ALL)
with_vids = [h for h in ALL if vids_n(CH[h]['vids'])]
no_vids = [h for h in ALL if not vids_n(CH[h]['vids'])]
print(f'  subs {subs_total:,}, videos {vids_total:,} across {len(with_vids)} channels')
check(subs_total == 1560100, f'1,560,100 subscribers, got {subs_total:,}')
check(vids_total == 3089, f'3,089 videos, got {vids_total:,}')
check(len(with_vids) == 10, f'10 channels publish a video count, got {len(with_vids)}')
check(sorted(no_vids) == ['AmericanTrucksChevyGMC', 'hblakefitz'],
      f'two channels publish no video count: {sorted(no_vids)}')
for lit in ('1,560,100', '3,089', '360'):
    check(lit in flat_en, f'total {lit} missing from the prose')

# ---- the article's channel table, row by row -------------------------------
rows = {}
prows = []
for line in en.splitlines():
    if not line.startswith('| @'):
        continue
    c = [x.strip().strip('*') for x in line.strip('|').split('|')]
    # Two tables in the prose start a row with a channel handle: the 7-column
    # channel summary and the 3-column list of power titles. Bucket on width
    # rather than on position, so inserting a table above either one is safe.
    if len(c) == 7:
        rows[c[0].strip('@')] = c
    elif len(c) == 3:
        prows.append(c)
    else:
        check(False, f'handle-leading table row with {len(c)} cells: {line[:70]}')

check(len(rows) == 12, f'the channel table should have 12 rows, got {len(rows)}')
check(len(prows) == 10, f'the power-title table should have 10 rows, got {len(prows)}')

# the power-title table must match the capture title for title
for h, l in power_titles:
    check(any(c[0].strip('@') == h and c[2] == l['title'] for c in prows),
          f'power table is missing @{h}: {l["title"][:50]}')
    check(any(c[2] == l['title'] and c[1] == POWER.search(l['title']).group(1)
              for c in prows),
          f'power table figure disagrees with the title: {l["title"][:50]}')
for c in prows:
    check(any(c[2] == l['title'] for _, l in power_titles),
          f'power table lists a title the capture does not: {c[2][:50]}')
for h in ALL:
    check(h in rows, f'@{h} missing from the channel table')
    if h not in rows:
        continue
    c = rows[h]
    check(num(c[1]) == subs_n(CH[h]['subs']),
          f'@{h} subscriber cell {c[1]} vs capture {CH[h]["subs"]}')
    if vids_n(CH[h]['vids']):
        check(num(c[2]) == vids_n(CH[h]['vids']),
              f'@{h} video cell {c[2]} vs capture {CH[h]["vids"]}')
    else:
        check(c[2] in ('—', '-', '&mdash;'),
              f'@{h} publishes no video count, cell should be a dash, got {c[2]!r}')
    check(num(c[3]) == len(CH[h]['uploads']), f'@{h} uploads-read cell')
    check(num(c[4]) == by_chan_power[h], f'@{h} power cell {c[4]} vs {by_chan_power[h]}')
    check(num(c[5]) == sum(1 for l in CH[h]['uploads'] if '?' in l['title']),
          f'@{h} question cell')
    check(num(c[6]) == sum(1 for l in CH[h]['uploads'] if SUPER.search(l['title'])),
          f'@{h} superlative cell')

# the Erik Rose cell is bolded because the article's finding is about it
check('| **8** |' in en, 'the eight should be emphasised in the table')

# ---- the descriptions -------------------------------------------------------
dvals = list(DESC.values())
check(len(dvals) == 46, f'46 descriptions, got {len(dvals)}')
n_gm = sum(1 for d in dvals if d.get('chan') in GM8)
n_bk = sum(1 for d in dvals if d.get('chan') == 'bankspower')
print(f'  descriptions: {len(dvals)} ({n_gm} GM, {n_bk} Banks)')
check(n_gm == 38, f'38 GM-channel descriptions, got {n_gm}')
check(n_bk == 8, f'8 Banks descriptions, got {n_bk}')
check(n_gm + n_bk == len(dvals), 'every description belongs to a named channel')

# each GM channel contributed 4 or 5, as the prose says
from collections import Counter
per = Counter(d['chan'] for d in dvals)
print(f'  per channel: {dict(per)}')
for h in GM8:
    check(per[h] in (4, 5), f'@{h} contributed {per[h]} descriptions, prose says four or five')

d_unit = [d for d in dvals if UNIT.search(d['desc'])]
d_instr = [d for d in dvals if INSTR.search(d['desc'])]
print(f'  unit {len(d_unit)}, instrument {len(d_instr)}')
check(len(d_unit) == 4, f'4 descriptions state a magnitude with a unit, got {len(d_unit)}')
check(len(d_instr) == 4, f'4 descriptions name an instrument, got {len(d_instr)}')
check(sum(1 for d in d_instr if d['chan'] == 'bankspower') == 4,
      'all four instrument-naming descriptions must be Banks Power')
check(sum(1 for d in d_instr if d['chan'] != 'bankspower') == 0,
      'no non-Banks description names an instrument')

# Three channels were never read for descriptions. The article says so, and the
# claim "zero of the other 42" is only true because those 42 are exactly the
# descriptions that exist. If a channel were read later without updating the
# prose, this catches it.
with_desc = {d['chan'] for d in dvals}
never_read = sorted(set(ALL) - with_desc)
print(f'  channels with no descriptions read: {never_read}')
check(never_read == ['BuildSeason', 'dirtking', 'fiftynation'],
      f'three channels were not read, got {never_read}')
check(len(never_read) == 3, 'exactly three channels were read for titles only')
for h in never_read:
    check(f'@{h}' in flat_en, f'@{h} must be named in the prose for completeness')
check('contributed no descriptions' in flat_en,
      'the article must disclose that three channels contributed no descriptions')
check('Zero of the other 38 descriptions' in flat_en,
      'the zero-of-38 claim is missing or its number drifted')
# and nothing may claim @dirtking's descriptions say anything
check('whose descriptions still name no instrument' not in flat_en,
      'claims a reading of @dirtking descriptions that was never made')

# the one GM description the unit rule catches is not a measurement
gm_unit = [d for d in d_unit if d['chan'] != 'bankspower']
check(len(gm_unit) == 1, f'one GM description matches the unit rule, got {len(gm_unit)}')
check(MODEL.search(gm_unit[0]['desc']) is not None,
      'the GM unit match should be a transmission model number')
check('8HP75' in flat_en, 'the article must name the 8HP75 as the false positive')

for lab, rx, want in (('social link', SOC, 35), ('any URL', URLRX, 34),
                      ('sponsor or code', SPON, 14)):
    got = sum(1 for d in dvals if rx.search(d['desc']))
    print(f'  {lab}: {got}')
    check(got == want, f'{lab} count is {got}, prose says {want}')
got = sum(1 for d in dvals if len(CHAP.findall(d['desc'])) >= 3)
print(f'  3+ timestamps: {got}')
check(got == 30, f'timestamps count is {got}, prose says 30')

lens = sorted(len(d['desc']) for d in dvals)
med = lens[len(lens) // 2]
print(f'  median description {med} chars')
check(med == 1468, f'median description length is {med}, prose says 1,468')
check('1,468 characters' in flat_en, 'median length sentence missing')

# ---- the Banks quotes, verbatim --------------------------------------------
QUOTES = [
    'tests them with the mass airflow bench and instrumented chassis dyno runs',
    'flow bench testing',
    'renting the same climate chamber that Tesla and GM use',
    'we push this setup to 5 PSI',
    'delivers +18.3 horsepower and +17.7 lb-ft of torque',
]
banks_desc = ' '.join(d['desc'] for d in dvals if d['chan'] == 'bankspower')
banks_desc = re.sub(r'\s+', ' ', banks_desc)
for q in QUOTES:
    check(q in banks_desc, f'Banks quote not found in the capture: {q!r}')
    check(q.replace('we ', 'we ') in flat_en or q in flat_en,
          f'Banks quote missing from the article: {q!r}')

# the $50,000 figure really is in the description, not invented
check('$50,000' in banks_desc, 'the $50,000 climate-chamber figure is not in the capture')
check('$50,000' in flat_en, 'the $50,000 figure is missing from the prose')

# ---- the retailer channel's uniform format ---------------------------------
at = CH['AmericanTrucksChevyGMC']['uploads']
n_rev = sum(1 for l in at if 'Review' in l['title'])
n_ins = sum(1 for l in at if 'Install' in l['title'])
print(f'  AmericanTrucks: {n_rev}/30 Review, {n_ins}/30 Install')
check(n_rev == 29, f'29 AT titles contain Review, got {n_rev}')
check(n_ins == 29, f'29 AT titles contain Install, got {n_ins}')
check('29 of its 30 recent titles contain the word "Review" and 29 contain "Install"' in flat_en,
      'the AT title-format sentence is missing or the numbers drifted')
# and none of its titles is a power figure, a question or a superlative
check(by_chan_power['AmericanTrucksChevyGMC'] == 0, 'AT states no power figure')
check(sum(1 for l in at if '?' in l['title']) == 0, 'AT asks no questions in titles')
check(sum(1 for l in at if SUPER.search(l['title'])) == 0, 'AT uses no superlatives')

# ---- what the article must NOT claim ---------------------------------------
# It is a titles-and-descriptions study. Any claim about what is said on camera
# would be unsupported, because the transcripts could not be read.
for bad in ('we watched', 'in the video, the host', 'he says', 'she says',
            'the transcript shows', 'on camera they'):
    check(bad not in flat_en, f'claims a spoken-content reading it does not have: {bad!r}')
check('We did not watch any of the 360' in flat_en,
      'the article must state that no video was watched')
check('zero bytes' in flat_en,
      'the article must disclose that captions returned zero bytes')
check('the transcript panel in the player would not open' in flat_en,
      'the article must disclose the transcript-panel failure')

# no commission language, per the site rule
check('commission' not in src.lower(), 'no commission language anywhere')

# ---- frontmatter ------------------------------------------------------------
_m = re.search(r'^status: (\w+)$', src, re.M)
check(_m is not None, 'frontmatter has a status line')
check(_m and _m.group(1) == 'published',
      f'the site owner published this article, so status must be published, got '
      f'{_m.group(1) if _m else None!r}')
check(re.search(r'^slug: truck-youtube-channels-what-they-measure$', src, re.M) is not None,
      'slug')
check(re.search(r'^  en: ', src, re.M) is not None, 'frontmatter has an en value')
# English only as of 2 December 2026; the kr:/es: keys are retired site-wide.
for gone in ('kr', 'es'):
    check(re.search(r'^  %s: ' % gone, src, re.M) is None,
          f'retired frontmatter key {gone} is still present')
for gone in ('## KR', '## ES'):
    check(gone not in src, f'retired section {gone} should be gone')
check(re.search(r'^category: ', src, re.M) is not None, 'category is set')
check(re.search(r'^vehicle: truck$', src, re.M) is not None, 'vehicle is truck')

# The frontmatter must actually parse as YAML, and every field the build reads as
# a dict must have a non-empty `en`. A quote that never closed, or a `fun_fact:`
# that ended up appended to the previous value's line, parses as neither and
# would take the page down rather than merely look wrong.
import yaml  # noqa: E402

_head_end = src.index('\n---\n', 3)
try:
    meta = yaml.safe_load(src[4:_head_end])
except yaml.YAMLError as e:
    meta = None
    check(False, f'frontmatter is not valid YAML: {e}')
check(isinstance(meta, dict), 'frontmatter parses to a mapping')
if isinstance(meta, dict):
    for k in ('title', 'seo_title', 'seo_desc', 'key_fact', 'fun_fact'):
        v = meta.get(k)
        check(isinstance(v, dict), f'{k} should be a mapping with an en key')
        if isinstance(v, dict):
            check(bool((v.get('en') or '').strip()), f'{k}.en is empty')
            check(len(v) == 1 and 'en' in v,
                  f'{k} should carry only an en value, got {sorted(v)}')
    check(meta.get('category') in (
        'Engine', 'Suspension', 'Exhaust', 'Tuning', 'Wheels & Tires',
        'Tonneau & Bed', 'Electrical', 'Brakes', 'Drivetrain'), 'category is a real one')
    # The build derives the on-page date from last_updated, so it must be a real date.
    check(re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(meta.get('last_updated'))) is not None,
          f'last_updated is not an ISO date: {meta.get("last_updated")!r}')
    check(str(meta.get('published')) == str(meta.get('last_updated')),
          'published and last_updated differ on a first-publish draft')

# ---- the stated capture date ------------------------------------------------
# The article says when it read its sources, and the capture carries the same
# date in every record. A wrong date here is a false statement about provenance,
# which is the one kind of error a sources block cannot survive.
CAPTURED = '2026-12-01'
check(str(meta.get('last_updated')) == CAPTURED,
      f'last_updated should be the capture date {CAPTURED}, got {meta.get("last_updated")}')
check(f'on **1 December 2026**' in flat_en,
      'the read date in the lede must be 1 December 2026')
check('2 December 2026' not in flat_en and '2026-12-02' not in src,
      'the article still carries the wrong capture date')
# every record in the capture was logged under that date
check(all(l.get('checked', CAPTURED) in (CAPTURED, None)
          for h in ALL for l in CH[h]['uploads']) if any(
              'checked' in l for h in ALL for l in CH[h]['uploads']) else True,
      'a captured upload is logged under a different date')
import csv as _csv  # noqa: E402
for path in (TSV_CH, TSV_PW):
    with open(path, encoding='utf-8') as fh:
        got = {r['checked'] for r in _csv.DictReader(fh, delimiter='\t')}
    check(got == {CAPTURED}, f'{path} should be dated {CAPTURED}, got {got}')
# and the data files referenced in the Sources block must exist under that name
for path in (DATA, TSV_CH, TSV_PW, 'content/data/count-yt-channels-2026-12-01.py'):
    import os
    check(os.path.exists(path), f'data file named in Sources does not exist: {path}')
check('<iframe' not in src, 'no embedded player')
check('ads.txt' not in src, 'no ad-file references')

# ---- no fabricated numeric that is not in the capture ----------------------
# Every number token in the prose must be one this capture can produce. The
# token pattern requires a digit and then whole groups of \d{3}, so "150" inside
# "1500" is not a separate token and a real four-digit figure cannot hide by
# having its prefix listed.
#
# Channel handles are stripped first. Handles are identifiers, not data: "71" in
# @BADZ71 and "80" in @LQ4 are digits inside a name, and letting them into the
# allowed set would widen it for no reason.
nosub = re.sub(r'@\w+', ' @handle ', flat_en)
ALLOWED_NUMBERS = {
    # counts the article derives
    '360', '30', '12', '13', '10', '8', '46', '38', '42', '5', '4', '3', '2', '1',
    '0', '7', '11', '9', '6', '14', '29', '35', '34', '15', '20', '25', '27',
    # figures stated in the prose, including the 330 that is 360 minus one channel
    '1,468', '1,560,100', '3,089', '26.7', '0.6', '50,000', '100,000', '330',
    '18.3', '17.7', '1,400', '2,250', '2,026', '5.3', '6.0', '8HP75', '75',
    # subscriber and video counts, as the channel table states them
    '405,000', '115,000', '131,000', '41,100', '31,200', '27,400', '15,600',
    '99,000', '584,000', '24,400', '16,100', '70,300',
    '361', '81', '382', '269', '314', '430', '578', '106', '389', '179',
    # the ten power figures
    '850', '1000', '1500', '800', '350', '3000', '120',
    # Banks video view counts and publish dates
    '167,394', '237,469', '329,592', '64,077', '953,287',
    '2026', '2025', '2024', '2021', '2019', '2014', '2015',
    # article titles and part numbers quoted from the capture
    '1,000,000', '300', '600', '500', '100', '150', '200', '1,000', '1,500', '3,000',
}
# The check is deliberately one-directional: it proves no *unexplained* number
# appears, which is the defect that matters. A missing number is caught by the
# specific assertions above.
#
# A digit embedded inside a part number or model name ("4L80E", "8HP75", "LQ4")
# is not a figure, so the token may not be preceded by a letter. That is the
# only reason "80" is not in the allowed set: outside "4L80E" it would be a
# count nobody derived, and it should fail.
TOKEN = re.compile(r'(?<![A-Za-z])(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)')
found = set(TOKEN.findall(nosub))
unexplained = {f for f in found if f not in ALLOWED_NUMBERS}
check(not unexplained,
      f'prose states numbers not derivable from the capture: {sorted(unexplained)}')

# Prove the check can fail: a number this capture cannot produce must be caught.
_probe = 'the same rule applied to 1,234,567 should fail'
_pfound = {f for f in TOKEN.findall(_probe) if f not in ALLOWED_NUMBERS}
check(_pfound, 'the unexplained-number check is vacuous: it missed an invented figure')
check('4L80E' in flat_en and '80' not in {f for f in TOKEN.findall('4L80E')},
      'a digit inside a model name must not register as a figure')

# ---- corrections applied 2 December 2026 ------------------------------------
# These three defects shipped in the 1 December version and were caught by the
# 2 December daily check. Each assertion exists so the defect cannot return.

# 1. The key_fact typo: "descriptions read name" -> "descriptions name".
flat_src = re.sub(r'\s+', ' ', src)
head = re.match(r'^---\n(.*?)\n---\n', src, re.S)
head = head.group(1) if head else ''
check('descriptions read name' not in src,
      'the key_fact typo "descriptions read name" is back')
check('Four of the 46 video descriptions name a measuring instrument' in flat_src,
      'the corrected key_fact sentence is present')

# 2. The <title> claimed "4 Channels of 12 Tests", which matched nothing.
check('4 Channels of 12 Tests' not in head,
      'the garbled seo_title "4 Channels of 12 Tests" is back')
check('10 Power Numbers in 360 Titles' in head,
      'the corrected seo_title is present')

# 3. The fifth-description claim. The daily check read the Sources table, saw one
#    transmission-pan video, and concluded the 5 PSI sentence must be in the same
#    description as the +18.3 hp quote. It is not: they are two different videos.
#    Assert the data actually says what the article says.
FIVE_PSI = 'b3PDspZXCRU'      # "We just tested the best Ford transmission pan"
HP_183 = 'an6yOZz77PU'        # "The King of Airflow: Banks Ram-Air Vs Stock Tacoma Intake"
check(FIVE_PSI != HP_183, 'the 5 PSI test and the +18.3 hp quote are different videos')
check('5 PSI' in DESC[FIVE_PSI]['desc'], 'the 5 PSI sentence is in the pan-test description')
check('18.3' in DESC[HP_183]['desc'], 'the +18.3 hp quote is in the Ram-Air description')
check('5 PSI' not in DESC[HP_183]['desc'],
      'the +18.3 hp description does not contain the 5 PSI sentence')

INSTR = re.compile(r'dyno|flow bench|mass airflow|climate chamber|datalogger|'
                   r'thermocouple', re.I)
instrumented = sorted(v for v, r in DESC.items() if INSTR.search(r['desc']))
check(len(instrumented) == 4,
      f'four descriptions name an instrument, got {len(instrumented)}')
check(FIVE_PSI not in instrumented,
      'the 5 PSI pan test names no instrument, so it is genuinely a fifth description')
check(HP_183 in instrumented,
      'the +18.3 hp description is one of the four instrument-naming ones')
check(len(DESC) == 46, f'46 descriptions captured, got {len(DESC)}')
check('There is a fifth description' in flat_en,
      'the article states the fifth description, and the data supports it')


print()
print(f'assertions checked: {checks}')
if fails:
    print(f'FAILURES: {fails}')
    sys.exit(1)
print('0 failures')
