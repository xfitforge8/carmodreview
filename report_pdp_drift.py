"""Compare every captured product page against what the guides actually claim.

The capture is raw evidence; this turns it into a list of places where a guide
quotes a figure the live page no longer shows.

Scope matters more than cleverness here. A guide can be 3,000 words with twenty
product links in it, and a "look near this URL" window will pick up the
neighbouring product's price and report it as drift. The first version of this
did exactly that and produced 44 false positives. So the span is read from the
document structure instead of a character radius:

  * **Inside a `<div class="pick">`** the claim is the whole block -- price,
    rating and count all sit in it with the URL.
  * **In a `Sources` list** the claim follows the URL on the same or next line,
    up to the next list item.
  * **A markdown table row** is one claim.
  * Anything else is not a claim and is skipped rather than guessed at.

Three outcomes, which need different handling and must never be merged:

  * DRIFT      the guide states a figure and the live page states a different
               one. This is a correction to make.
  * GONE       the page no longer renders a product at all (withdrawn, or a
               redirect to a category). The claim cannot be re-verified.
  * UNREACHED  the capture never got a product block -- rate limited, or a page
               that served only navigation. Not evidence either way, and never
               reported as drift.

Run: python3 report_pdp_drift.py [--verbose]
"""
import glob
import json
import re
import sys

CAPTURE = 'content/data/pdp-prices-2026-12-07.json'

PRICE_RE = re.compile(r'\$([0-9][0-9,]*\.[0-9]{2})')
RATING_RE = re.compile(r'\b([0-9]\.[0-9])\s*(?:from|stars?|/ ?5|&middot;)')
COUNT_RE = re.compile(r'(?:from\s+)?([0-9][0-9,]{0,6})\s*(?:reviews|ratings?)',
                      re.I)


def money(s):
    return round(float(s.replace(',', '')), 2)


def claim_span(text, url):
    """The guide's own statement about one product, or '' if it makes none."""
    i = text.find(url)
    if i < 0:
        return ''

    # 1. A pick box: the claim is the whole block, URL and figures together.
    start = text.rfind('<div class="pick">', 0, i)
    if start >= 0:
        end = text.find('</div>', i)
        if end > i:
            return text[start:end]

    # 2. A sources list item: from the bullet to the next bullet.
    line_start = text.rfind('\n', 0, i) + 1
    if text[line_start:line_start + 2].strip().startswith('-'):
        nxt = text.find('\n- ', i)
        return text[line_start: nxt if nxt > 0 else i + 600]

    # 3. A table row.
    row_start = text.rfind('\n|', 0, i)
    if row_start >= 0:
        row_end = text.find('\n', i)
        if row_end > i:
            return text[row_start:row_end]

    return ''


def main():
    verbose = '--verbose' in sys.argv
    D = json.load(open(CAPTURE, encoding='utf-8'))

    guides = {}
    for f in glob.glob('content/articles/*.md'):
        s = open(f, encoding='utf-8').read()
        if not s.startswith('---') or 'status: published' not in s[:1200]:
            continue
        m = re.search(r'^slug:\s*(\S+)', s, re.M)
        if m:
            guides[m.group(1).strip()] = s

    drift, gone, unreached, clean, noclaim = [], [], [], 0, 0

    for url, rec in sorted(D.items()):
        ld = rec.get('ld') or {}
        if not rec.get('gate_ok') or ld.get('price') is None:
            unreached.append((url, rec))
            continue

        live_p = money(ld['price'])
        live_r = ld.get('rat')
        live_n = ld.get('rev')

        claimed_somewhere = False
        for g in rec.get('guides') or []:
            span = claim_span(guides.get(g, ''), url)
            if not span:
                continue
            claimed_somewhere = True

            prices = {money(p) for p in PRICE_RE.findall(span)}
            if not prices:
                continue
            # A pick box may quote the list price and the sale price; either is
            # a correct reading of the page, so requiring the live price to be
            # among them is the right test, not equality with one of them.
            if live_p not in prices:
                drift.append((g, url, 'price', f'${live_p:,.2f}',
                              ', '.join(f'${p:,.2f}' for p in sorted(prices))))
                break

            m = COUNT_RE.search(span)
            if m and live_n:
                stated = int(m.group(1).replace(',', ''))
                if stated != int(live_n):
                    drift.append((g, url, 'reviews', f'{int(live_n):,}',
                                  f'{stated:,}'))
                    break

            if live_r:
                rs = set(RATING_RE.findall(span))
                if rs and live_r not in rs and not any(
                        abs(float(x) - float(live_r)) < 0.06 for x in rs):
                    drift.append((g, url, 'rating', live_r,
                                  ', '.join(sorted(rs))))
                    break
        else:
            if claimed_somewhere:
                clean += 1
            else:
                noclaim += 1

    print(f'captured {len(D)}   clean {clean}   drift {len(drift)}   '
          f'unreached {len(unreached)}   no measurable claim {noclaim}')
    print()
    if drift:
        print('=== DRIFT: the guide quotes a figure the page does not show ===')
        by_guide = {}
        for g, url, kind, live, stated in drift:
            by_guide.setdefault(g, []).append((url, kind, live, stated))
        for g in sorted(by_guide):
            print(f'\n  {g}   ({len(by_guide[g])})')
            for url, kind, live, stated in by_guide[g]:
                print(f'    {url.split("/")[-1][:60]}')
                print(f'      {kind:8s} live={live:>12s}   guide says {stated}')
    if unreached:
        print()
        print('=== UNREACHED: no product block captured, not drift ===')
        for url, rec in unreached:
            kind = ((rec.get('ld') or {}).get('name')
                    or rec.get('title') or 'no product block')
            print(f'  {url.split("/")[-1][:62]}')
            print(f'    {str(kind)[:68]}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
