"""Re-derive every number in the F-150 chip-tune article from the captures.

Two captures back this article:
    content/data/f150-tuner-listing-2026-12-11.json  the category page, 5 pages
    content/data/f150-tuner-claims-2026-12-11.json   six product pages

The article makes three kinds of claim and each is checked here: counts and
prices (from the listing), the absence of any product actually named a "chip"
(from the listing), and the per-device emissions and gain wording (from the
product pages). Nothing is asserted from prose alone.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LISTING = os.path.join(ROOT, 'content/data/f150-tuner-listing-2026-12-11.json')
CLAIMS = os.path.join(ROOT, 'content/data/f150-tuner-claims-2026-12-11.json')
ARTICLE = os.path.join(ROOT, 'content/articles/117-f150-chip-tune-guide.md')

n = [0]
fails = []


def check(ok, label):
    n[0] += 1
    if not ok:
        fails.append(label)


def cents(s):
    return int(round(float(s.replace('$', '').replace(',', '')) * 100))


listing = json.load(open(LISTING, encoding='utf-8'))
claims = json.load(open(CLAIMS, encoding='utf-8'))
body = open(ARTICLE, encoding='utf-8').read()

products = listing['products']
named = [p for p in products if p['name'].strip()]
priced = [p for p in named if p['price'] and p['price'] != '$0.00']

ACC = re.compile(r'windshield mount|vent mount|accessport mount|pod adapter|'
                 r'universal cable|analog input cable|2 to 1 obdii|mirror-mate|splitter', re.I)
# The first version of this file only separated "accessories" from everything
# else, which silently put throttle boosters, EGT kits and speedometer
# calibrators into the tune-device bucket and produced a "$149.99" price floor
# for a bucket whose real floor was $30.00. A price range that wrong survived
# because the assertion pinned the bucket's *count* and never its floor. Every
# bucket below is now named, counted and priced.
CATEGORIES = [
    ('mounts_cables', re.compile(
        r'windshield mount|vent mount|accessport mount|pod adapter|universal cable|'
        r'analog input cable|2 to 1 obdii|mirror-mate|splitter', re.I)),
    ('throttle', re.compile(
        r'throttle (?:booster|controller|enhancer)|pedal ?box|pedal commander|amp.d 2\.0',
        re.I)),
    ('gauges', re.compile(r'EGT|gauge|monitor|probe', re.I)),
    ('calibrator', re.compile(r'speedometer calibrator|tire size|rev.?per.?mile', re.I)),
    ('bluetooth', re.compile(r'bluetooth module|sniper', re.I)),
]


def bucket(name):
    for key, rx in CATEGORIES:
        if rx.search(name):
            return key
    return 'tune'


accessories = [p for p in priced if bucket(p['name']) == 'mounts_cables']
devices = [p for p in priced if bucket(p['name']) == 'tune']
grouped = {}
for p in priced:
    grouped.setdefault(bucket(p['name']), []).append(p)

# --- the category's own count ------------------------------------------------
check(len(products) == 134, f'unique products captured is {len(products)}, expected 134')
check(listing['total_matching'] == '133',
      f"site reported total is {listing['total_matching']!r}, expected '133'")
check(len(named) == 104, f'named products is {len(named)}, expected 104')

# --- no product is actually named a chip -------------------------------------
chip_named = [p for p in named if re.search(r'\bchip', p['name'], re.I)]
check(len(chip_named) == 0, f'{len(chip_named)} products name a chip, expected 0')
# The category heading is a page fact, not a capture fact, so it is pinned
# against the article. The previous line here compared a literal to itself,
# which could never fail and is why the "chip phrase removed" mutation was
# reported as missed.
check('Performance Chips & Tuners' in body,
      'article no longer names the category as Performance Chips & Tuners')
check(chip_named == [], 'chip-named product list should be empty')
check(len(accessories) == 10, f'accessories is {len(accessories)}, expected 10')
check(len(devices) == 78, f'tune devices/packages is {len(devices)}, expected 78')

# The article prints a non-tune count of 23 and a tune range starting at
# $149.99. Both are asserted here, floor included, because a bucket count with
# an unpinned floor is exactly how a wrong $149.99 reached the draft.
EXPECT = {
    'mounts_cables': (10, 1_995, 9_500),
    'throttle': (8, 26_800, 43_999),
    'gauges': (2, 17_005, 17_995),
    'calibrator': (2, 25_995, 27_999),
    'bluetooth': (1, 23_795, 23_795),
    'tune': (78, 14_999, 265_500),
}
for key, (cnt, lo, hi) in EXPECT.items():
    got = sorted(cents(p['price']) for p in grouped.get(key, []))
    check(len(got) == cnt, f'{key} count is {len(got)}, expected {cnt}')
    check(got and got[0] == lo, f'{key} floor is {got[0] if got else None}, expected {lo}')
    check(got and got[-1] == hi, f'{key} ceiling is {got[-1] if got else None}, expected {hi}')

non_tune = sum(len(v) for k, v in grouped.items() if k != 'tune')
check(non_tune == 23, f'non-tune priced listings is {non_tune}, expected 23')
check(len(priced) == 101, f'priced non-zero listings is {len(priced)}, expected 101')

# the three unpriced/zero named listings
zero = [p for p in named if p['price'] == '$0.00']
check(len(zero) == 2, f'{len(zero)} listings at $0.00, expected 2')
check(len([p for p in named if not p['price']]) == 1,
      'expected exactly one named listing with no price at all')

# accessories are cheap and are not tune devices
check(max(cents(p['price']) for p in accessories) == 9_500,
      f"most expensive accessory is {max(cents(p['price']) for p in accessories)} cents")
check(min(cents(p['price']) for p in accessories) == 1_995,
      f"cheapest accessory is {min(cents(p['price']) for p in accessories)} cents")

# --- the six devices the article tabulates -----------------------------------
SIX = {
    'T641706': (41_900, False),
    'T646792': (59_995, False),
    'T653681': (71_999, False),
    'T601263': (73_499, False),
    'T579221': (77_000, True),
    'T578514-35': (77_999, False),
}
byitem = {p['item']: p for p in claims['pdps']}
check(len(byitem) == 6, f'captured {len(byitem)} product pages, expected 6')
for item, (price, has_eo) in SIX.items():
    check(item in byitem, f'{item} missing from the claims capture')
    if item not in byitem:
        continue
    rec = byitem[item]
    check(cents(rec['price']) == price,
          f'{item} price is {cents(rec["price"])} cents, expected {price}')
    check(bool(rec['eo']) == has_eo,
          f'{item} EO presence is {bool(rec["eo"])}, expected {has_eo}')

# exactly one of the six publishes an EO number, and it is D-660-121
with_eo = [p for p in claims['pdps'] if p['eo']]
check(len(with_eo) == 1, f'{len(with_eo)} devices publish an EO, expected 1')
check(with_eo and with_eo[0]['item'] == 'T579221',
      'the EO-publishing device is not the COBB Accessport')
check(with_eo and with_eo[0]['eo'] == ['D-660-121'],
      f'EO code is {with_eo[0]["eo"] if with_eo else None}, expected D-660-121')

# --- the California exclusions ------------------------------------------------
not_ca = {p['item']: p['not_ca'] for p in claims['pdps']}
check(not_ca.get('T601263', 0) > 0, 'TruControl TC202016 no longer says not for sale in California')
check(not_ca.get('T653681', 0) > 0, 'TruControl V2 no longer says not for sale in California')
for item in ('T579221', 'T641706', 'T646792', 'T578514-35'):
    check(not_ca.get(item, 0) == 0,
          f'{item} unexpectedly carries a California exclusion ({not_ca.get(item)})')

# --- Bully Dog's title years vs its own bullet --------------------------------
bully = byitem.get('T641706')
check(bully is not None, 'Bully Dog page missing')
if bully:
    title_years = re.search(r'\((\d\d)-(\d\d)', bully['title'])
    check(title_years is not None, 'Bully Dog title carries no year window')
    check(title_years and title_years.group(0) == '(21-26',
          f'Bully Dog title window is {title_years.group(0) if title_years else None}')
    pre = [b for b in bully['bullets'] if 'Pre-Configured' in b]
    check(len(pre) == 1, f'{len(pre)} pre-configured bullets, expected 1')
    check(pre and '2021-2025' in pre[0],
          f'pre-configured tunes bullet reads {pre[0] if pre else None!r}')

# --- the gain claims the article quotes ---------------------------------------
def bullets(item, needle):
    rec = byitem.get(item)
    if not rec:
        return []
    return [b for b in rec['bullets'] if needle.lower() in b.lower()]


check(bullets('T579221', 'Peak Gains'), 'COBB peak gain bullet missing')
check(bullets('T579221', 'Curve Gains'), 'COBB curve gain bullet missing')
check(any('14 RWHP' in b and '16 RWTQ' in b for b in bullets('T579221', 'Peak Gains')),
      'COBB peak figures are not 14 RWHP / 16 RWTQ')
check(any('125' in b for b in bullets('T578514-35', 'Horsepower')),
      'Livernois 125 hp claim missing')
check(any('81' in b for b in bullets('T601263', 'Maximum Gains')),
      'TruControl 81 whp claim missing')
check(any('56' in b for b in bullets('T653681', 'Maximum gains')),
      'TruControl V2 56 whp claim missing')

# COBB and Livernois fit the SAME engine and publish different peak numbers
cobb_title = byitem['T579221']['title']
liv_title = byitem['T578514-35']['title']
check('3.5L EcoBoost' in cobb_title and '3.5L EcoBoost' in liv_title,
      'COBB and Livernois no longer share the 3.5L EcoBoost fitment')
check('Excluding Raptor' in cobb_title and 'Excluding Raptor' in liv_title,
      'COBB and Livernois no longer share the Raptor exclusion')

# --- the article prose must actually say these things -------------------------
for phrase in ('D-660-121', 'TruControl', 'Not for sale in California',
               'Pre-Configured Bully Dog Tunes', '81 Whp'):
    check(phrase in body, f'article never mentions {phrase!r}')

# The assertions above only prove the words appear somewhere. These pin the
# exact figures the article prints, so changing a number in the prose fails
# here rather than sliding through -- which is how the $149.99 floor survived
# the first draft. Numbers are re-derived from the capture, never retyped.
def money(cents_v):
    return f'${cents_v // 100:,}.{cents_v % 100:02d}'


tune_prices = sorted(cents(p['price']) for p in grouped['tune'])
mount_prices = sorted(cents(p['price']) for p in grouped['mounts_cables'])
lo, hi = tune_prices[0], tune_prices[-1]
check(f'**{money(lo)} – {money(hi)}**' in body,
      f'article does not print the tune range {money(lo)} - {money(hi)}')
check(f'**{money(mount_prices[0])} – {money(mount_prices[-1])}**' in body,
      f'article does not print the mount range {money(mount_prices[0])} - {money(mount_prices[-1])}')

# every bucket count and range printed in the table must match the capture
LABEL = {
    'mounts_cables': 'Mounts, vent mounts, OBD cables and splitters',
    'throttle': 'Throttle boosters and pedal controllers',
    'gauges': 'EGT and gauge kits',
    'calibrator': 'Speedometer calibrators',
}
for key, label in LABEL.items():
    rows = sorted(cents(p['price']) for p in grouped[key])
    want = f'| {label} | **{len(rows)}** | **{money(rows[0])} – {money(rows[-1])}** |'
    check(want in body, f'table row for {key} is not exactly {want!r}')

check(f'| Priced non-zero listings | **{len(priced)}** |' in body,
      f'article does not print the priced total {len(priced)}')
check(f'| Named but at $0.00 or no price | {len(named) - len(priced)} |' in body,
      f'article does not print the unpriced count {len(named) - len(priced)}')
check(f'| Products with a name | **{len(named)}** |' in body,
      f'article does not print the named total {len(named)}')
check(f'**{non_tune} are not tune devices at all**' in body,
      f'article does not say {non_tune} listings are not tune devices')

# the six-device table, straight from the claims capture
SHORT = {
    'T579221': 'COBB Accessport V3',
    'T641706': 'Bully Dog BDX 40470',
    'T646792': 'HP Tuners MPVI4 + 4 credits',
    'T653681': 'TruControl V2 Inline',
    'T601263': 'TruControl Inline TC202016',
    'T578514-35': 'Livernois MyCalibrator',
}
for item, label in SHORT.items():
    rec = byitem.get(item)
    if not rec:
        check(False, f'{item} missing from claims capture')
        continue
    price = cents(rec['price'])
    eo_cell = f"**Yes — {rec['eo'][0]}**" if rec['eo'] else 'No'
    check(f'| {label} | **{money(price)}** | {eo_cell} |' in body,
          f'EO table row wrong or missing for {item}: expected {label} / {money(price)} / {eo_cell}')

# the California column must read for exactly the two TruControl rows
check('| TruControl V2 Inline | **$719.99** | No | **Not for sale in California** |' in body,
      'TruControl V2 California exclusion row is wrong')
check('| TruControl Inline TC202016 | **$734.99** | No | **Not for sale in California** |' in body,
      'TruControl TC202016 California exclusion row is wrong')
check('| COBB Accessport V3 | **$770.00** | **Yes — D-660-121** | None |' in body,
      'COBB row must not carry a California exclusion')

check(body.count('D-660-121') >= 2,
      'the EO code should appear in both the table and the prose')
check('exactly one publishes a CARB' in body,
      'article no longer states that exactly one device publishes an EO')

# Bully Dog's two conflicting windows must both be quoted
check('> Pre-Configured Bully Dog Tunes (**2021-2025 Model Years Only**)' in body,
      'Bully Dog pre-configured tune window is not quoted as 2021-2025')
check('> For use with **2021-2026** 5.0L F-150 Models' in body,
      'Bully Dog fitment bullet is not quoted as 2021-2026')

# gain figures
check('**14 RWHP / 16 RWTQ**' in body, 'COBB peak figure is not 14 RWHP / 16 RWTQ')
check('"up to **125 horsepower** gains' in body, 'Livernois 125 hp claim not quoted')
check('**56 WHP / 67 lb-ft**' in body, 'TruControl V2 figure is not 56 WHP / 67 lb-ft')
check('**81 Whp / 79 lb-ft**' in body, 'TruControl figure is not 81 Whp / 79 lb-ft')

# the article must not claim a physical chip swap exists
check(not re.search(r'\bwe (?:installed|chipped|socketed)\b', body, re.I),
      'article claims first-hand installation')
check(not re.search(r'\b(?:our|my) (?:own )?truck\b', body, re.I),
      'article describes our own truck')
# The seo_desc and key_fact are what a search result shows, so they carry the
# same counts as the body and are pinned here too. The seo_desc said "nine are
# mounts and cables" for a while after the body had been corrected to ten,
# because nothing checked the front matter.
check('23 of the priced ones are not tune devices at all' in body,
      'seo_desc no longer carries the non-tune count')
check(not re.search(r'nine are mounts', body, re.I),
      'seo_desc still describes the old nine-accessory count')
check('not one product title contains the word' in body,
      'article no longer states no product title contains "chip"')

print(f'assertions checked: {n[0]}')
if fails:
    print(f'FAILURES: {len(fails)}')
    for f in fails:
        print('  -', f)
    # Exit non-zero on failure. Without this the script printed FAILURES and
    # still returned 0, so any harness that keys off the exit code -- including
    # verify117_mutations.py -- read every mutation as a pass.
    raise SystemExit(1)
else:
    print('0 failures')
