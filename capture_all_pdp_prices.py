"""Re-read every AmericanTrucks product page the guides quote, in one pass.

Eighty-three individual parts are quoted across 28 published guides, each with a
price, a rating and a review count that was read weeks ago. The intake guide had
already drifted by 5 and 3 reviews and an ended sale before this existed, so the
question is not whether the rest drifted but by how much.

Two things make a blind sweep dangerous, and both are handled here:

  * **The PDP price trap.** Every element whose class contains "price" below the
    fold belongs to a "Frequently Bought Together" carousel. A naive sweep
    reports the price of an accessory. This reads the schema.org Product
    JSON-LD, which is the part's own offer, and records the rendered "Our Price"
    label separately so a disagreement is visible rather than silently trusted.

  * **A page that has not finished loading.** readyState on these PDPs flips
    back to "loading" between polls even when the JSON-LD is already correct,
    and the raw price nodes are served before the product block is. The gate is
    therefore the JSON-LD carrying a price AND an h1 matching the URL's product,
    retried until both hold. A record that never passes is written with gate_ok
    false -- a failed capture, not a missing one.

Resumable: each product is written as soon as it is read, so an interrupted run
does not lose the work and a re-run picks up where it stopped.

Run: python3 capture_all_pdp_prices.py [--limit N] [--force]
"""
import json
import os
import re
import sys
import time

sys.path.insert(0, '/tmp')
import nrun
import lib

OUT = 'content/data/pdp-prices-2026-12-07.json'
READ_DATE = '2026-12-07'

JS = r"""function(){
  var b=(document.body?document.body.innerText:'').replace(/\s+/g,' ');
  var out={url:location.href, readyState:document.readyState, ld:null,
           h1:(document.querySelector('h1')||{}).textContent||''};

  document.querySelectorAll('script[type="application/ld+json"]').forEach(function(s){
    try{
      var j=JSON.parse(s.textContent||'');
      var arr=Array.isArray(j)?j:(j['@graph']||[j]);
      arr.forEach(function(o){
        if(o && /Product/i.test(String(o['@type']))){
          var off=Array.isArray(o.offers)?o.offers[0]:o.offers;
          out.ld={name:o.name||null,
                  price:off&&off.price!=null?String(off.price):null,
                  avail:off&&off.availability||null,
                  rat:o.aggregateRating&&o.aggregateRating.ratingValue||null,
                  rev:o.aggregateRating&&(o.aggregateRating.reviewCount||
                       o.aggregateRating.ratingCount)||null};
        }
      });
    }catch(e){}
  });

  var m=b.match(/Our Price:?\s*\$([0-9,]+\.[0-9]{2})/i);
  out.our_price=m?m[1]:null;
  // "List Price" is a second, distinct figure; keep it so a sale can be told
  // from a plain price without guessing.
  var l=b.match(/List Price:?\s*\$([0-9,]+\.[0-9]{2})/i);
  out.list_price=l?l[1]:null;
  var ob=b.match(/[Oo]pen [Bb]ox [Ff]rom \$([0-9,]+\.[0-9]{2})/);
  out.open_box=ob?ob[1]:null;
  return JSON.stringify(out);
}"""


def slug_words(url):
    """The product slug's own words, for checking the h1 is the right part."""
    tail = url.rstrip('/').split('/')[-1].replace('.html', '')
    return [w for w in re.split(r'[-_]', tail) if len(w) > 2]


def title_matches(url, h1):
    """Cheap guard against landing on the wrong PDP after a redirect.

    AT redirects discontinued parts to a category page or a successor, and a
    capture of the successor's price would be recorded against the old part
    without ever failing. Requiring most of the slug's words in the h1 catches
    that.
    """
    words = slug_words(url)
    if not words:
        return False
    h = (h1 or '').lower()
    hit = sum(1 for w in words if w.lower() in h)
    return hit >= max(2, len(words) // 3)


def read_one(url):
    sid = nrun.session_init()
    op = nrun.call('tabs', {'action': 'new'}, sid)
    m = re.search(r'page\s+(\d+)', op or '')
    if not m:
        return {'gate_ok': False, 'error': 'no tab'}
    page = int(m.group(1))
    rec = {}
    try:
        for attempt in (1, 2, 3):
            sid = nrun.session_init()
            nrun.call('navigate', {'page': page, 'action': 'url', 'url': url}, sid)
            sid = nrun.session_init()
            nrun.call('wait', {'page': page, 'for': 'time',
                               'ms': 5000 + attempt * 3000}, sid)
            sid = nrun.session_init()
            raw = lib.grab(page, JS, session=sid, timeout=120)
            try:
                rec = json.loads(raw)
            except Exception as e:
                rec = {'error': str(e), 'raw': raw[:300]}
            rec['attempt'] = attempt
            has_price = (rec.get('ld') or {}).get('price') is not None
            rec['title_match'] = title_matches(url, rec.get('h1'))
            if has_price and rec['title_match']:
                rec['gate_ok'] = True
                break
            rec['gate_ok'] = False
            time.sleep(1)
    finally:
        sid = nrun.session_init()
        nrun.call('tabs', {'action': 'close', 'page': page}, sid)
    return rec


def main():
    limit = None
    force = '--force' in sys.argv
    if '--limit' in sys.argv:
        limit = int(sys.argv[sys.argv.index('--limit') + 1])

    urls = json.load(open('/tmp/pdp_list.json', encoding='utf-8'))
    done = {}
    if os.path.exists(OUT) and not force:
        done = json.load(open(OUT, encoding='utf-8'))

    todo = [u for u in urls if u not in done or not done[u].get('gate_ok')]
    if limit:
        todo = todo[:limit]
    print(f'{len(urls)} PDPs total, {len(done)} already captured, '
          f'{len(todo)} to read this run')

    for i, url in enumerate(todo, 1):
        rec = read_one(url)
        rec['read'] = READ_DATE
        rec['guides'] = urls[url]
        done[url] = rec
        ld = rec.get('ld') or {}
        flag = 'ok ' if rec.get('gate_ok') else 'GATE'
        print(f'[{i:3d}/{len(todo)}] {flag} {url.split("/")[-1][:52]:54s} '
              f'${ld.get("price")} r={ld.get("rat")} n={ld.get("rev")}')
        # Written every product: an interrupted run keeps everything it read.
        json.dump(done, open(OUT, 'w'), indent=1)

    ok = sum(1 for r in done.values() if r.get('gate_ok'))
    print(f'\n{ok}/{len(done)} captured and gated -> {OUT}')


if __name__ == '__main__':
    main()
