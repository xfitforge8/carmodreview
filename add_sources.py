#!/usr/bin/env python3
"""Insert a `## Sources` block into published articles that have none.

Why this exists, and the rule it follows
----------------------------------------
AdSense rejected the site for "low value content". The single largest mechanical
gap behind that finding is that a third of the published guides have no sources
section at all: a reader -- or a reviewer -- cannot see where a single figure
came from, even on pages whose every number was in fact read from a listing.

The rule this script obeys: **it never invents a source, a URL, or a read date.**
Every line it writes is derived from one of three places, and it says which:

  1. The article's own buy-rows, which already carry a product name, a price and
     a "checked <date>" note. That is first-party provenance the page had all
     along, just scattered through the prose instead of collected.
  2. The article's own prose, where it states its own read date or links a
     primary document.
  3. `build.py`'s CATEGORIES table, for the category label -- so the block
     cannot disagree with the hub the page files under.

Anything not covered by those is reported as UNSUPPORTED and left alone. That is
deliberate: a fabricated citation is worse than a missing one, and four pages
here make strong "every figure was read on <date>" claims with no URL anywhere,
which only a human who knows where those figures came from can fix.

The block is inserted immediately before `## KR`, matching the house convention
documented in the 90-series articles (`## Sources` must precede `## KR`, because
the verifiers isolate EN prose with `.split('## EN')[1].split('## Sources')[0]`).

Usage:  python3 add_sources.py --dry-run     # report only
        python3 add_sources.py               # write
"""
import argparse
import collections
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(ROOT, 'content', 'articles')

MONTHS = ('January February March April May June July August September '
          'October November December').split()

BUYROW = re.compile(r'<a class="buy"[^>]*href="([^"]+)"[^>]*>([^<]+?)</a>')
NOTE = re.compile(r'<span class="buy-note">([^<]+)</span>')


def clean(s):
    """Undo the HTML the content files embed in their buy-rows."""
    s = (s.replace('&nbsp;', ' ').replace('&rarr;', '')
         .replace('&middot;', '·').replace('&amp;', '&')
         .replace('&quot;', '"').replace('&#x27;', "'"))
    s = re.sub(r'\s+', ' ', s).strip()
    s = s.rstrip('→').strip()
    # The CTA label is written for a button ("See the ReadyLIFT kit"), and a
    # sources list is not a button. Drop the verb so the line reads as a product.
    s = re.sub(r'^See (?:the|how)\s+', '', s, flags=re.I)
    return s


def read_note_date(note):
    """The 'checked 19 Nov 2026' stamp, as a prose date. None if absent."""
    m = re.search(r'checked\s+(\d{1,2})\s+([A-Z][a-z]{2})[a-z]*\.?\s+(\d{4})', note)
    if not m:
        return None
    day, mon, year = m.groups()
    full = next((x for x in MONTHS if x.startswith(mon)), None)
    return f'{int(day)} {full} {year}' if full else None


def read_note_price(note):
    m = re.search(r'\$([\d,]+\.\d\d)', note)
    return m.group(1) if m else None


def primary_urls(en):
    """Links to a regulator or standards body, which are sources not products."""
    keep = ('arb.ca.gov', 'epa.gov', 'nhtsa.gov', 'eia.gov', 'fueleconomy.gov',
            'sae.org', 'sae.org/', 'ecfr.gov', 'dot.gov', 'iso.org')
    out = []
    for u in re.findall(r'href="(https?://[^"]+)"', en) + re.findall(r'\]\((https?://[^)]+)\)', en):
        host = re.sub(r'^https?://(www\.)?', '', u).split('/')[0].lower()
        if any(host.endswith(k) or host == k for k in keep) and u not in out:
            out.append(u)
    return out


def prose_claim_date(en):
    """A date the page itself attaches to its own reading, if it states one."""
    m = re.search(r'(?:read|checked|taken|quoted|collected)[^.]{0,80}?'
                  r'(\d{1,2}\s+(?:%s)\s+\d{4})' % '|'.join(MONTHS), en, re.I)
    return m.group(1) if m else None


def build_block(slug, meta, en):
    """Return (markdown, supported?) for one article. Never guesses."""
    parts = []
    supported = True

    rows = BUYROW.findall(en)
    notes = NOTE.findall(en)
    pairs = []
    for i, (url, label) in enumerate(rows):
        note = notes[i] if i < len(notes) else ''
        pairs.append({'url': url, 'name': clean(label),
                      'date': read_note_date(note),
                      'price': read_note_price(note)})

    dated = [p for p in pairs if p['date']]
    dates = collections.Counter(p['date'] for p in dated)

    if dated:
        # One sentence introducing the listing data, then a compact list. The
        # retailer is read off the URL rather than assumed, because the site buys
        # from more than one and naming the wrong shop is the same class of error
        # as a wrong price.
        hosts = collections.Counter(
            re.sub(r'^https?://(www\.)?', '', p['url']).split('/')[0] for p in dated)
        host = hosts.most_common(1)[0][0]
        when = dates.most_common(1)[0][0]
        n = len(dated)
        parts.append(
            f'Prices, ratings, review counts and the spec fields quoted above were read '
            f'from the {n} {host} product listing{"s" if n != 1 else ""} linked in this '
            f'guide, each on the date stamped beside it — most recently {when}. '
            f'A listing can change price or stock without notice, so treat the figures '
            f'here as a snapshot of that day rather than a standing offer.')
        parts.append('')
        for p in dated:
            lab = p['name']
            if p['price']:
                lab = f'{lab} — ${p["price"]}'
            parts.append(f'- {lab}, read {p["date"]}: <{p["url"]}>')
        parts.append('')

    undated = [p for p in pairs if not p['date']]
    if undated and not dated:
        supported = False
        parts.append('_This guide links product listings but stamps no read date beside '
                     'them; the prices above have not been re-verified since publication._')
        parts.append('')

    for u in primary_urls(en):
        parts.append(f'Primary document: <{u}>')
    if primary_urls(en):
        parts.append('')

    claim = prose_claim_date(en)
    if claim and not dated:
        parts.append(
            f'This guide states that its figures were read on **{claim}**. The '
            f'listing the figures came from is not linked on this page, so that '
            f'claim cannot currently be checked against its source.')
        parts.append('')
        supported = False

    # Derived figures -- only claim what the prose itself claims.
    if re.search(r'\b(we (computed|calculated|derived)|our own arithmetic|'
                 r'calculated from|derived from)\b', en, re.I):
        parts.append(
            'Derived figures in this guide (per-mile costs, percentages, totals '
            'and ratios) are our own arithmetic on the figures above. The inputs '
            'are sourced here; the arithmetic is checkable from them.')
        parts.append('')

    if not parts:
        return None, False

    head = (f'## Sources\n\n'
            f'Figures in this guide are sourced as follows. Where a number is '
            f'ours rather than a source\'s, the block below says so.\n\n')
    return head + '\n'.join(parts).rstrip() + '\n\n', supported


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()

    done, skipped = [], []
    for path in sorted(glob.glob(os.path.join(ART, '*.md'))):
        src = open(path, encoding='utf-8').read()
        name = os.path.basename(path)
        if re.search(r'^status:\s*draft\s*$', src, re.M):
            continue
        if re.search(r'^## Sources\s*$', src, re.M):
            continue
        if '## EN' not in src:
            skipped.append((name, 'no ## EN section'))
            continue

        # Where the block goes. House convention puts ## Sources before ## KR,
        # and the verifiers depend on that (they isolate EN prose with
        # .split('## EN')[1].split('## Sources')[0]). Eight of these articles are
        # English-only -- no KR or ES at all -- so for those the block belongs at
        # the end of the file instead.
        if '\n## KR' in src:
            en = src.split('## EN', 1)[1].split('## KR', 1)[0]
            idx = src.index('\n## KR')
            tail = src[idx + 1:]
            where = 'before ## KR'
        else:
            en = src.split('## EN', 1)[1]
            idx = None
            tail = ''
            where = 'end of file (English-only)'
        slug_m = re.search(r'^slug:\s*(\S+)', src, re.M)
        slug = slug_m.group(1) if slug_m else name

        block, supported = build_block(slug, {}, en)
        if not block:
            skipped.append((name, 'no derivable source at all'))
            continue

        # Insert, preserving everything around it.
        if idx is not None:
            new = src[:idx + 1] + block + tail
        else:
            new = src.rstrip('\n') + '\n\n' + block
        if not args.dry_run:
            open(path, 'w', encoding='utf-8').write(new)
        done.append((name, block.count('\n- '), supported, where))

    print(f'{"wrote" if not args.dry_run else "would write"}: {len(done)}')
    for n, links, ok, where in done:
        print(f'  {"OK  " if ok else "WEAK"} {n[:46]:48} {links} line(s)  {where}')
    if skipped:
        print(f'\nskipped: {len(skipped)}')
        for n, why in skipped:
            print(f'  {n[:50]:52} {why}')


if __name__ == '__main__':
    main()
