"""Canonical classifier for the truck tuner capture (2026-12-22).

Two decisions are load-bearing and both were wrong in the first pass, so both
are asserted in verify132.py:

  * What counts as a tune device. The search matched loosely and the capture
    contains radios, lug nuts, wheels, camshafts and Holley Sniper EFI
    conversion kits. A Holley Sniper replaces the whole fuel system; it is not
    a device that reflashes a factory truck ECU, and counting it would put a
    $2,000 carburettor replacement in the price spread of handheld tuners.
  * Which truck a card names. The first pattern used `ram\\b|1500`, which
    matches "RAM 2500", "RAM 3500" and "1500 Classic" -- a heavy-duty diesel
    tuner would have been filed under the half-ton Ram 1500. Every pattern is
    anchored on the whole designation now, and heavy-duty trucks are a
    separate set rather than being folded into the nine half-ton names.
"""
import csv
import re

TSV = 'content/data/truck-tuners-2026-12-22.tsv'

# Half-ton trucks, the nine the article surveys.
TRUCK_PATTERNS = {
    'F-150':     r'\bf[\s-]?150\b',
    'Silverado': r'\bsilverado\b(?!\s*(2500|3500))',
    'Sierra':    r'\bsierra\b(?!\s*(2500|3500))',
    'Ram 1500':  r'\bram\s*1500\b(?!\s*classic)|\b1500\s*classic\b',
    'Tacoma':    r'\btacoma\b',
    'Tundra':    r'\btundra\b',
    'Ranger':    r'\branger\b',
    'Colorado':  r'\bcolorado\b',
    'Canyon':    r'\bcanyon\b',
}
# Heavy-duty, kept separate: a 2500/3500 diesel tuner is not a half-ton answer.
HEAVY = {
    'Super Duty':   r'\bf[\s-]?(250|350|450)\b|\bsuper\s?duty\b',
    'Silverado HD': r'\bsilverado\b\s*(2500|3500)|\b2500hd\b|\b3500hd\b',
    'Ram HD':       r'\bram\s*(2500|3500)\b',
    'Duramax':      r'\bduramax\b',
    'Cummins':      r'\bcummins\b',
    'Power Stroke': r'\bpower\s?stroke\b',
}

# Not a device that reflashes a factory truck ECU.
NOT_A_TUNER = re.compile(
    r'supercharg|procharger|e[- ]force|turbocharger|turbo kit|blow ?er|'
    r'sniper (efi|stealth)|fuel injection system|pro-flo|ez-street|'
    r'flashcal|speedometer (calibrator|tuner)|spline|lug nut|wheel lock|'
    r'\bradios?\b|\bcamshaft|pillar pod|window mount|pod adapter|'
    r'replacement .*cable|unlock cable|adapter cable|'
    r'programmer accessories|diesel switch|hptnet|temperature sensor|egt|'
    r'\bgauge', re.I)

TUNABLE = re.compile(
    r'programmer|tuner|handheld|flashpaq|accessport|\binTune\b|livewire|'
    r'\bbdx\b|\bx4\b|efi ?live|vcm ?suite|hp tuners|credit|custom tun|'
    r'pulsar|edge (insight|evolution|juice)|\bbully dog\b|diablosport|'
    r'superchips|\bsct\b|predator|trinity|evolution|evoht|'
    r'module|inline', re.I)


def load(path=TSV):
    return list(csv.DictReader(open(path, encoding='utf-8'), delimiter='|'))


def text(r):
    return (r['line'] + ' ' + r['desc'])


def kind(r):
    """'tuner', 'forced-induction', 'efi-conversion', or 'other'."""
    t = text(r)
    if re.search(r'supercharg|procharger|e[- ]force|turbocharger|turbo kit|blow ?er',
                 t, re.I):
        return 'forced-induction'
    if re.search(r'sniper (efi|stealth)|fuel injection system|pro-flo|ez-street',
                 t, re.I):
        return 'efi-conversion'
    if NOT_A_TUNER.search(t):
        return 'other'
    if TUNABLE.search(t):
        return 'tuner'
    return 'other'


def named_trucks(r):
    t = text(r).lower()
    return [k for k, pat in TRUCK_PATTERNS.items() if re.search(pat, t, re.I)]


def named_heavy(r):
    t = text(r).lower()
    return [k for k, pat in HEAVY.items() if re.search(pat, t, re.I)]


def price(r):
    """The card's current price. The field reads '$N$M(Save $S)' when discounted."""
    m = re.search(r'\$([\d,]+\.\d{2})', (r['price'] or '').replace('$$', ''))
    return float(m.group(1).replace(',', '')) if m else None


def list_price(r):
    """The pre-discount price, when the card shows one."""
    m = re.search(r'\$([\d,]+\.\d{2})\(Save', (r['price'] or '').replace('$$', ''))
    return float(m.group(1).replace(',', '')) if m else None


def mentions_carb(r):
    return bool(re.search(r'\bcarb\b|executive order|\bEO[ -]?D?\b|50[- ]state|'
                          r'california', text(r), re.I))


def brand(r):
    return r['sku'].split('-')[0]
