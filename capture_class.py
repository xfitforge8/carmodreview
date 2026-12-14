#!/usr/bin/env python3
"""Capture Summit Racing result grids for a set of vehicle-class queries.

One script for the five class articles rather than five ad-hoc scrapers, because
the thing that differs between them is a query list and the thing that has to be
identical is the extraction. A card parsed one way in one class and another way
in the next is how a cross-class comparison quietly stops comparing anything.

The grid DOM is the same one the minivan and torque-converter captures used:
  cards      .search-results-single-part .item.row
  name       a.keyword-highlight-lookup[href*="/part/"]
  desc       .item-description
  sku        span.keyword-highlight-lookup.nowrap
  price      span[class=""] matching /^\\$[\\d,]+\\.\\d{2}$/
  list       .original-price
  stars      .hide-alt
  reviews    a[href$="/reviews"]
  stock      .quantity-more-than

Output is two files per class under content/data/:
  <class>-<date>.tsv          one row per unique SKU
  <class>-queries-<date>.json raw per-query rows, query at index 9

The raw per-query file is kept because a de-duplicated TSV cannot answer "what
did THIS query return", and every hit-rate claim in these articles is about a
query, not about the union.

Run: python3 capture_class.py --class family-sedan --queries queries.json
     python3 capture_class.py --class family-sedan --queries queries.json --page 900
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.parse

sys.path.insert(0, '/tmp')
import lib
import nrun

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, 'content', 'data')

# Returns a compact array per card -- the MCP transport truncates around 15k
# chars, so a set of 7 cards at a time is what reliably survives the wire.
TPL = """
() => {
  const out = [];
  const cards = document.querySelectorAll('.search-results-single-part .item.row');
  const cs = Array.from(cards).slice(%d, %d);
  for (const c of cs) {
    const a = c.querySelector('a.keyword-highlight-lookup[href*="/part/"]');
    const d = c.querySelector('.item-description');
    const sku = c.querySelector('span.keyword-highlight-lookup.nowrap');
    // The price span has NO class attribute, so `span[class=""]` matches
    // nothing -- that selector only hits an explicitly empty class, and this
    // grid omits the attribute entirely. Use the wrapper the site provides;
    // fall back to the bare span if it is ever missing.
    let price = '';
    const pw = c.querySelector('.price-wrapper');
    if (pw) price = (pw.textContent || '').trim();
    if (!price) {
      for (const sp of c.querySelectorAll('span')) {
        const t = (sp.textContent || '').trim();
        if (/^\\$[\\d,]+\\.\\d{2}$/.test(t)) { price = t; break; }
      }
    }
    const lp = c.querySelector('.original-price');
    const st = c.querySelector('.hide-alt');
    const rv = c.querySelector('a[href$="/reviews"]');
    const so = c.querySelector('.quantity-more-than');
    out.push([
      a ? a.getAttribute('href') : '',
      a ? (a.textContent || '').trim() : '',
      d ? (d.textContent || '').trim() : '',
      sku ? (sku.textContent || '').trim() : '',
      price,
      lp ? (lp.textContent || '').trim() : '',
      st ? (st.textContent || '').trim() : '',
      rv ? (rv.textContent || '').trim() : '',
      so ? (so.textContent || '').trim() : '',
      ''
    ]);
  }
  return JSON.stringify(out);
}
"""


def grab_page(page, session, chunk=7):
    """Every card on the current grid, in chunks small enough not to truncate."""
    total = lib.grabj(page, '() => document.querySelectorAll('
                            "'.search-results-single-part .item.row').length",
                      session=session)
    rows = []
    for lo in range(0, total, chunk):
        part = lib.grabj(page, TPL % (lo, lo + chunk), session=session)
        rows.extend(part)
    return rows


def search_url(q, page_no=1):
    base = 'https://www.summitracing.com/search?keyword=' + urllib.parse.quote(q)
    # Summit pages with `page=`; page 1 has no parameter.
    return base + ('' if page_no == 1 else '&page=%d' % page_no)


def run(klass, queries, page, date, max_pages=1):
    session = nrun.session_init()
    raw = []
    for i, q in enumerate(queries, 1):
        for pno in range(1, max_pages + 1):
            url = search_url(q, pno)
            nrun.call('navigate', {'page': page, 'url': url}, session)
            time.sleep(3.5)
            try:
                rows = grab_page(page, session)
            except Exception as e:
                print('  ! %-34s p%d  %s' % (q, pno, e))
                continue
            for r in rows:
                r[9] = q.lower()
                raw.append(r)
            print('  %-34s p%d  %d cards' % (q[:34], pno, len(rows)))
    return raw


def to_tsv(raw, path):
    """One row per unique SKU, first sighting wins, with the van/class tag kept."""
    seen = {}
    for r in raw:
        sku = r[3]
        if not sku or sku in seen:
            continue
        seen[sku] = r
    cols = ['url', 'line', 'desc', 'sku', 'price', 'list', 'stars',
            'reviews', 'stock', 'query']
    with open(path, 'w', encoding='utf-8') as f:
        f.write('|'.join(cols) + '\n')
        for r in seen.values():
            f.write('|'.join(x.replace('|', '/') for x in r) + '\n')
    return len(seen)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--class', dest='klass', required=True)
    ap.add_argument('--queries', required=True, help='JSON list of query strings')
    ap.add_argument('--page', type=int, default=0)
    ap.add_argument('--date', default='2026-12-14')
    ap.add_argument('--max-pages', type=int, default=1)
    a = ap.parse_args()

    queries = json.load(open(a.queries, encoding='utf-8'))
    page = a.page
    if not page:
        s = nrun.session_init()
        out = nrun.call('tabs', {'action': 'new'}, s)
        page = int(re.search(r'page\s+(\d+)', out).group(1))
        print('opened page', page)

    raw = run(a.klass, queries, page, a.date, a.max_pages)

    os.makedirs(DATA, exist_ok=True)
    qpath = os.path.join(DATA, '%s-queries-%s.json' % (a.klass, a.date))
    json.dump(raw, open(qpath, 'w', encoding='utf-8'))
    tpath = os.path.join(DATA, '%s-%s.tsv' % (a.klass, a.date))
    n = to_tsv(raw, tpath)
    print('\n%d raw rows, %d unique SKUs -> %s' % (len(raw), n, tpath))


if __name__ == '__main__':
    main()
