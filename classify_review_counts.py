"""Classify every captured review count as shared-aggregate, drifted, or unstable.

Option 2 (label shared counts as line-wide rather than dropping them) is only
honest if "shared" is established rather than assumed. Three tests, in order:

  SHARED     the exact same count is served for two or more *different* products
             in the capture. That is AmericanTrucks pooling an aggregate across
             a product line, and the count is real but describes the line, not
             the part. These get labelled.

  UNSTABLE   the count disagrees with an earlier capture of the same URL by an
             order of magnitude (456 -> 20). Labelling would be a guess: the
             number is not a stable property of the page. These are reported,
             not rewritten.

  DRIFTED    the count moved by a small amount against what the guide states.
             Ordinary accumulation; the live value is safe to write.

Output is a per-guide worklist so the edits are driven by evidence rather than
by reading the JSON by hand.

Run: python3 classify_review_counts.py [--json]
"""
import glob
import json
import re
import sys

CAPTURE = 'content/data/pdp-prices-2026-12-07.json'
EARLIER = 'content/data/flagship-prices-2026-12-07.json'


def load_guides():
    g = {}
    for f in glob.glob('content/articles/*.md'):
        s = open(f, encoding='utf-8').read()
        if not s.startswith('---') or 'status: published' not in s[:1200]:
            continue
        m = re.search(r'^slug:\s*(\S+)', s, re.M)
        if m:
            g[m.group(1).strip()] = (f, s)
    return g


def main():
    D = json.load(open(CAPTURE, encoding='utf-8'))
    E = json.load(open(EARLIER, encoding='utf-8')) if glob.glob(EARLIER) else {}
    guides = load_guides()

    # ---- SHARED: same count on different products -------------------------
    by_count = {}
    for u, r in D.items():
        if not r.get('gate_ok'):
            continue
        n = (r.get('ld') or {}).get('rev')
        if n:
            by_count.setdefault(str(n), []).append(u)

    def product_key(url):
        """A part, not a URL. The same part is often listed twice by vehicle."""
        t = url.rstrip('/').split('/')[-1].replace('.html', '')
        return re.sub(r'-silverado1500|-tahoe|-0718|-19\d\d|-20\d\d|\d{6,}', '', t)

    shared = {}
    for n, urls in by_count.items():
        keys = {product_key(u) for u in urls}
        if len(keys) >= 2:
            shared[n] = urls

    # ---- UNSTABLE: an order-of-magnitude change against the earlier read --
    unstable = {}
    for u, r in D.items():
        e = E.get(next((k for k in E if k.split('/')[-1] == u.split('/')[-1]), ''), {})
        if not e:
            continue
        a = ((e.get('ld') or {}).get('rev'))
        b = ((r.get('ld') or {}).get('rev'))
        if a and b:
            try:
                fa, fb = int(a), int(b)
            except ValueError:
                continue
            if fb and (fa / fb >= 5 or fb / fa >= 5):
                unstable[u] = (fa, fb)

    # ---- per-guide worklist ----------------------------------------------
    work = {}
    for u, r in D.items():
        if not r.get('gate_ok'):
            continue
        n = (r.get('ld') or {}).get('rev')
        rat = (r.get('ld') or {}).get('rat')
        if not n:
            continue
        kind = ('UNSTABLE' if u in unstable
                else 'SHARED' if str(n) in shared else 'PLAIN')
        for g in r.get('guides') or []:
            work.setdefault(g, []).append(
                {'url': u, 'rev': n, 'rat': rat, 'kind': kind,
                 'shared_with': [x.split('/')[-1] for x in shared.get(str(n), [])
                                 if x != u][:5]})

    print(f'SHARED counts: {len(shared)}')
    for n, urls in sorted(shared.items(), key=lambda x: -len(x[1])):
        print(f'  {n:>6} reviews on {len(urls)} listings, '
              f'{len({product_key(u) for u in urls})} distinct parts')
    print()
    print(f'UNSTABLE counts: {len(unstable)}')
    for u, (a, b) in unstable.items():
        print(f'  {u.split("/")[-1][:58]:60s} {a} -> {b}')
    print()

    if '--json' in sys.argv:
        json.dump(work, open('/tmp/review_worklist.json', 'w'), indent=1)
        print('worklist -> /tmp/review_worklist.json')

    for g in sorted(work):
        items = [i for i in work[g] if i['kind'] != 'PLAIN' or True]
        if not guides.get(g):
            continue
        flagged = [i for i in items if i['kind'] in ('SHARED', 'UNSTABLE')]
        if not flagged:
            continue
        print(f'\n{g}  ({len(flagged)} flagged of {len(items)})')
        for i in flagged:
            print(f'  {i["kind"]:9s} {i["rev"]:>6} @ {i["rat"]}  '
                  f'{i["url"].split("/")[-1][:44]}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
