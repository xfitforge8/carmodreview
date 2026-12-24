"""Canonical reader for the grille-light sources (2026-12-23).

Three captures, and the article's whole argument is about what is in which one:

  content/data/grill-light-video-2026-12-23.tsv        what the host says, timed
  content/data/grill-light-video-meta-2026-12-23.json  title, channel, counts, description
  content/data/grill-light-listing-text-2026-12-23.txt the product page, as text
  content/data/grill-light-variants-2026-12-23.tsv     the six SKUs and prices

Keeping the spoken track separate from the page is the point. A specification
that appears on the product page but never in the video is not a fact the
video told anyone, and collapsing the two would let this article credit the
install with numbers the host never said. Every count below is scoped to one
file on purpose.

The transcript is YouTube's auto-generated English track, fetched as VTT. Its
cues are a rolling window: each cue repeats the tail of the one before it, so a
naive join triples the word count and every per-word figure with it. `spoken()`
reduces the overlap before returning text; `segments()` keeps the timestamps
for the quotes that need one.
"""
import csv
import json
import re

VIDEO = 'content/data/grill-light-video-2026-12-23.tsv'
META = 'content/data/grill-light-video-meta-2026-12-23.json'
LISTING = 'content/data/grill-light-listing-text-2026-12-23.txt'
VARIANTS = 'content/data/grill-light-variants-2026-12-23.tsv'


def segments(path=VIDEO):
    """[(seconds, text)] with the auto-captions' rolling overlap removed."""
    rows = list(csv.DictReader(open(path, encoding='utf-8'), delimiter='|'))
    out, emitted = [], ''
    for r in rows:
        t = r['text'].strip()
        if not t:
            continue
        new = t
        if emitted:
            # A cue either repeats the tail of what has been emitted or adds to
            # it. Longest suffix/prefix overlap is the exact amount to drop.
            for k in range(min(len(emitted), len(t)), 0, -1):
                if emitted.endswith(t[:k]):
                    new = t[k:].strip()
                    break
        if new:
            out.append((float(r['sec']), new))
            emitted = (emitted + ' ' + new)[-400:]
    return out


def spoken(path=VIDEO):
    """The spoken track as one string, captions and stage directions removed."""
    t = ' '.join(x for _, x in segments(path))
    t = re.sub(r'\[[a-z ]{1,20}\]', ' ', t)      # [snorts], [laughter], [music]
    t = re.sub(r'>>', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()


def listing(path=LISTING):
    return open(path, encoding='utf-8').read()


def meta(path=META):
    return json.load(open(path, encoding='utf-8'))


def variants(path=VARIANTS):
    rows = list(csv.DictReader(open(path, encoding='utf-8'), delimiter='|'))
    return [{'title': r['title'].strip(), 'price': float(r['price']),
             'sku': r['sku'].strip(), 'available': r['available'].strip() == 'true'}
            for r in rows]


# --- the customer reviews -------------------------------------------------
# The full page carries a review block that the first, truncated capture cut
# off. It matters because it is the only place a user reports what the two
# headline claims do in practice: whether the 3M tape holds, and which fuse
# the park-light circuit actually is. The block runs from the rating histogram
# to the contact footer, so both ends are cut on distinctive strings rather
# than on a line count.
REVIEW_START = '5 stars: 15'
REVIEW_END = 'Phone:'


def reviews(path=LISTING):
    """The customer-review block, verbatim, or '' if the capture is truncated."""
    li = listing(path)
    if REVIEW_START not in li:
        return ''
    return li[li.index(REVIEW_START):li.index(REVIEW_END)] if REVIEW_END in li else ''


def histogram(path=LISTING):
    """{stars: (count, percent)} from the rating summary."""
    out = {}
    for m in re.finditer(r'(\d) stars?: (\d+) \((\d+)%\)', reviews(path)):
        out[int(m.group(1))] = (int(m.group(2)), int(m.group(3)))
    return out


# Reviews the article quotes, keyed by what each one is evidence for. Names are
# as the page prints them, misspellings and all -- "alchole" is the reviewer's,
# not a transcription slip. Seven distinct reviews from six reviewers: two of
# the quotes are the two halves of one review (Jason hott, on the tape).
REVIEWS = {
    'tape':      ('Jason hott',
                  "They work great but they won't stay stay on with the tape"),
    'promoter':  ('Jason hott',
                  'It is best to clean the surface with alchole and use adhesive promoter.'),
    'upfitter':  ('RAS',
                  'I Connected to uplifter switch instead of running lights.'),
    'addon':     ('Stephen Shelley',
                  'Would have preferred a mini fuse add on and a U negative ground connection.'),
    'fusepage':  ('Ghastly',
                  'plug into the park light mirror fuse - number 28 in the fuse box'),
    'fuse12v':   ('Kevin F Barnaby',
                  'all included except a fuse wire tap if that is how you wish to complete your install.'),
    'everything': ('RAS', 'Includes everything needed to install.'),
}

# Distinct reviewers behind those quotes, for the count the article prints.
REVIEWERS = {'Kevin F Barnaby', 'Ghastly', 'Jason hott', 'RAS', 'Stephen Shelley'}

# The two reviewer-supplied vehicles the article names.
REVIEW_VEHICLES = ['2026 Sierra 3.0L SLT', '2025 Ranger Raptor']


# Quantities a shopper shops these pods by. Each is searched for in BOTH files,
# so the article can say what the page publishes and the video omits.
SPECS = {
    'Wattage':      [r'\b30\s*W\b', r'\b30\s*watts?\b', r'\b2\s*W\b', r'\b2\s*watts?\b'],
    'Intensity':    [r'\b300\s*(?:lm|lumens?)\b'],
    'LED chips':    [r'\b15\s*(?:high-output\s+)?LED', r'\b15\s*chips?\b'],
    'Voltage':      [r'\b12\s*V\b', r'\b12\s*volts?\b'],
    'Dimensions':   [r'\b2\.25\b'],
    'IP rating':    [r'\bIP\s?6\d\b'],
    'Warranty':     [r'\b\d+\s*(?:year|yr)\s+warranty\b', r'\bwarranty\b'],
    'Price':        [r'\$\s?\d'],
    'Pod count':    [r'\b(?:3|4|5)[\s-]*(?:pod|light)\b',
                     r'\b(?:three|four|five)\s+(?:pods?|lights?)\b'],
}

# Words that would answer "can I run this on the road", which is the question the
# product page answers in one word and the video does not answer at all.
LEGAL = ['legal', 'law', 'DOT', 'SAE', 'FMVSS', 'highway', 'street',
         'inspect', 'regulation', 'certif', 'approv']

TRUCKS = ['Silverado', 'Sierra', 'Chevrolet', 'Chevy', 'GMC', 'Ford', 'Ram',
          'Toyota', 'Tacoma', 'F-150', 'Trail Boss', 'Colorado', 'Canyon']


def found(patterns, text):
    return any(re.search(p, text, re.I) for p in patterns)


def word(text, term):
    """Whole-word count. Bare substring counts collide: 'amp' inside 'example'."""
    return len(re.findall(r'(?<![A-Za-z0-9])' + re.escape(term) + r'(?![A-Za-z0-9])',
                          text, re.I))


def units(text):
    """Every number in the text that carries a unit. The count the article leans on."""
    pats = {
        'amp':    r'\b\d+(?:\.\d+)?[- ]?(?:amp|amps)\b',
        'second': r'\b\d+[- ]?(?:second|seconds)\b',
        'minute': r'\b\d+[- ]?(?:minute|minutes)\b',
        'volt':   r'\b\d+(?:\.\d+)?[- ]?(?:volt|volts|V)\b',
        'watt':   r'\b\d+(?:\.\d+)?[- ]?(?:watt|watts|W)\b',
        'lumen':  r'\b\d+(?:\.\d+)?[- ]?(?:lumen|lumens|lm)\b',
        'inch':   r'\b\d+(?:\.\d+)?[- ]?(?:inch|inches|in\.)\b',
        'degree': r'\b\d+[- ]?degrees?\b',
        'dollar': r'\$\s?\d',
        'gauge':  r'\b\d+[- ]?gauge\b',
        'mm':     r'\b\d+\s?mm\b',
        'foot':   r'\b\d+[- ]?(?:foot|feet|ft)\b',
        'pound':  r'\b\d+[- ]?(?:pound|pounds|lbs?)\b',
        'mph':    r'\b\d+[- ]?mph\b',
        'hour':   r'\b\d+[- ]?hours?\b',
    }
    out = []
    for kind, p in pats.items():
        out.extend((kind, m) for m in re.findall(p, text, re.I))
    return out


def amps(watts, volts=12.0):
    return watts / volts


def efficacy(lumens, watts):
    return lumens / watts


def timestamp(seconds):
    s = int(seconds)
    return '%d:%02d' % (s // 60, s % 60)
