"""Canonical 131 parser. The article and verify131.py both read from here.

The capture turned out to publish weight ratings in five different forms, and
an earlier draft of this article got the headline wrong twice by only
recognising one of them. They are, in the order the classifier tests them:

  BOTH    a labelled tongue weight AND a labelled gross figure
          "1,500 lbs. Tongue Weight, 10,000 lbs. Gross Trailer Weight"
  GROSS   a labelled gross figure with no tongue weight above it
          "16,000 lbs. Gross Trailer, 7 1/2 in. Maximum Drop"
  GTWR    a parenthesised tongue/gross pair in a marketing suffix
          "(8K/18.5K GTWR)" -- Weigh Safe's house style; the first number is
          the tongue rating and the second the gross, but neither is labelled
  BARE    a pound figure with no label saying which rating it is at all
          "14,000 lbs., 6.75 in. Drop" (Husky), "10K RATED" (Blue Ox)
  NONE    no pound figure anywhere on the card

The exported figures are:
    BM n=154  BOTH=40 GROSS=10 GTWR=6 BARE=4 NONE=93
    WDH n=27  BOTH=20  (all of them CURT, Blue Ox or Gen-Y)
"""
import re

TSV = 'content/data/tow-mounts-2026-12-15.tsv'

LABELS = (r'(Tongue Weight|Tongue|Gross Trailer(?:\s+Weight)?|Gross Towing Weight'
          r'|Gross|Tow Weight|Tow Rating|Tow(?:ing)? Capacity|Trailer Weight|Max Trailer)')

WDH = re.compile(r'weight distribution|weight-distribution|swaypro|trunnion', re.I)
POUNDS = re.compile(r'\d[\d,]*(?:\.\d+)?\s*(?:lb|lbs|lbs\.|LB|LBS)\b')
KSHORT = re.compile(r'\b\d+(?:\.\d+)?\s*[Kk]\b')
GTWR = re.compile(r'\(([\d.]+)\s*[Kk]\s*/\s*([\d.]+)\s*[Kk]\s*GTWR\)', re.I)
GTWR_ONE = re.compile(r'\(([\d.]+)\s*[Kk]\s*GTWR\)', re.I)


def load(path=TSV):
    rows = []
    for ln in open(path, encoding='utf-8'):
        p = ln.rstrip('\n').split('|')
        if len(p) >= 10 and p[0].startswith('/part/'):
            rows.append(dict(url=p[0], line=p[1], desc=p[2], sku=p[3],
                             price=p[4], list=p[5], query=p[9]))
    return rows


def is_bm(r):
    t = r['line'] + ' ' + r['desc']
    return bool(re.search('ball mount', t, re.I)) and not WDH.search(t)


def extract(d, label):
    """Pound figure belonging to `label`, from within that label's own clause.

    Splitting on every known label is what makes this safe. A plain
    "number then label" regex misses the terse Gen-Y cards and a "label then
    number" regex reads the *next* field's number when a label carries no unit
    -- "Tongue Weight 2,000, Towing Capacity 16,000" produced a GTW of 2,000
    and thirteen impossible 1:1 pairs. Restricting each lookup to the segment
    its own label delimits fixes both.
    """
    parts = re.split(LABELS, d, flags=re.I)
    for i, p in enumerate(parts):
        if not re.match(label, p.strip(), re.I):
            continue
        after = parts[i + 1] if i + 1 < len(parts) else ''
        m = re.match(r'^\s*(?:is|:)?\s*([\d][\d,]*(?:\.\d+)?)\s*([Kk])?', after)
        if m:
            n = float(m.group(1).replace(',', ''))
            return int(n * 1000) if m.group(2) else int(n)
        before = parts[i - 1] if i > 0 else ''
        m = re.search(r'([\d][\d,]*(?:\.\d+)?)\s*([Kk])?\s*(?:lbs?[,.]?\s*)?(?:Max\s+)?$',
                      before, re.I)
        if m:
            n = float(m.group(1).replace(',', ''))
            return int(n * 1000) if m.group(2) else int(n)
    return None


def tw(r):
    return extract(r['desc'], r'Tongue Weight|Tongue')


def gtw(r):
    for lab in (r'Gross Trailer(?:\s+Weight)?', r'Gross Towing Weight', r'Tow Weight',
                r'Tow Rating', r'Tow(?:ing)? Capacity', r'Trailer Weight',
                r'Max Trailer', r'Gross'):
        v = extract(r['desc'], lab)
        if v:
            return v
    return None


def gtwr(r):
    """(tongue, gross) from a Weigh Safe style '(8K/18.5K GTWR)' suffix."""
    m = GTWR.search(r['desc'])
    if m:
        return int(float(m.group(1)) * 1000), int(float(m.group(2)) * 1000)
    m = GTWR_ONE.search(r['desc'])
    if m:
        return None, int(float(m.group(1)) * 1000)
    return None


def kind(r):
    """BOTH / GROSS / GTWR / BARE / NONE -- see module docstring."""
    if tw(r) and gtw(r):
        return 'BOTH'
    if gtw(r):
        return 'GROSS'
    if gtwr(r):
        return 'GTWR'
    if POUNDS.search(r['desc']) or KSHORT.search(r['desc']):
        return 'BARE'
    return 'NONE'


def price(r):
    m = re.search(r'\$([\d,]+\.\d{2})', r['price'])
    return float(m.group(1).replace(',', '')) if m else None


def brand(r):
    return r['sku'].split('-')[0]
