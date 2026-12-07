"""Re-read the live price, rating and review count for the flagship guides' picks.

Three guides (leveling-kit-guide, cold-air-intake-guide, ecu-tuning-explained)
each recommend three specific parts with a price, a star rating and a review
count, all last read on 27 November 2026. A stale price is the defect that got
through on the F-150 intake guide -- three prices were current while the review
count beside them was 476 reviews out of date, and the price agreed so nothing
flagged it.

The AmericanTrucks PDP price trap is handled explicitly here. Every element
whose class contains "price" below the fold belongs to a "Frequently Bought
Together" carousel, so a naive selector reports the price of an accessory. This
reads the schema.org Product JSON-LD, which is the product's own offer, and
records the rendered "Our Price" label separately so the two can be compared.

Run: python3 capture_flagship_prices.py
"""
import json
import re
import sys
import time

sys.path.insert(0, '/tmp')
import nrun
import lib

OUT = 'content/data/flagship-prices-2026-12-07.json'

PRODUCTS = [
    ('leveling-kit-guide', 'readylift-175-66-3921',
     'https://www.americantrucks.com/readylift-silverado1500-175-inch-front-leveling-kit-tubular-control-arms-66-3921.html'),
    ('leveling-kit-guide', 'readylift-150-66-39150',
     'https://www.americantrucks.com/readylift-silverado1500-150-inch-front-leveling-kit-66-39150.html'),
    ('leveling-kit-guide', 'supreme-chsl07fl1500',
     'https://www.americantrucks.com/supreme-suspensions-silverado1500-150-inch-pro-billet-lower-strut-spacer-leveling-kit-chsl07fl1500.html'),
    ('cold-air-intake-guide', 'afe-50-70042d',
     'https://www.americantrucks.com/afe-silverado1500-momentum-gt-cold-air-intake-pro-dry-s-filter-black-50-70042d.html'),
    ('cold-air-intake-guide', 'airaid-205-394',
     'https://www.americantrucks.com/airaid-silverado1500-performance-cold-air-intake-yellow-synthamax-dry-filter-205-394.html'),
    ('cold-air-intake-guide', 'sb-75-5138d',
     'https://www.americantrucks.com/sb-silverado1500-cold-air-intake-dry-extendable-filter-75-5138d.html'),
]

JS = r"""function(){
  var b=(document.body?document.body.innerText:'').replace(/\s+/g,' ');
  var out={url:location.href, readyState:document.readyState, ld:null};

  // schema.org Product is the product's own offer. A [class*="price"] node
  // below the fold is a carousel of accessories, not this part.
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

  // The rendered label, read separately, so a JSON-LD that disagrees with the
  // visible page is visible in the capture rather than silently trusted.
  var m=b.match(/Our Price:?\s*\$([0-9,]+\.[0-9]{2})/i);
  out.our_price=m?m[1]:null;
  var r=b.match(/([0-9]\.[0-9])\s*(?:out of 5|stars?)/i);
  out.stars=r?r[1]:null;
  var n=b.match(/([0-9,]+)\s+reviews?/i);
  out.reviews=n?n[1].replace(/,/g,''):null;
  return JSON.stringify(out);
}"""


def read_one(key, url):
    sid = nrun.session_init()
    op = nrun.call('tabs', {'action': 'new'}, sid)
    m = re.search(r'page\s+(\d+)', op or '')
    if not m:
        return {'error': 'no tab', 'gate_ok': False}
    page = int(m.group(1))
    rec = None
    try:
        for attempt in (1, 2, 3):
            sid = nrun.session_init()
            nrun.call('navigate', {'page': page, 'action': 'url', 'url': url}, sid)
            sid = nrun.session_init()
            nrun.call('wait', {'page': page, 'for': 'time',
                               'ms': 5000 + attempt * 2500}, sid)
            sid = nrun.session_init()
            raw = lib.grab(page, JS, session=sid, timeout=120)
            try:
                rec = json.loads(raw)
            except Exception as e:
                rec = {'error': str(e), 'raw': raw[:400]}
            rec['attempt'] = attempt
            # readyState flip-flops on these PDPs, so the gate is the JSON-LD
            # carrying a price -- that is the field being captured.
            rec['gate_ok'] = (rec.get('readyState') == 'complete'
                              and (rec.get('ld') or {}).get('price') is not None)
            if rec['gate_ok']:
                break
            time.sleep(1)
    finally:
        sid = nrun.session_init()
        nrun.call('tabs', {'action': 'close', 'page': page}, sid)
    return rec


def main():
    out = {}
    for guide, key, url in PRODUCTS:
        rec = read_one(key, url)
        rec['guide'] = guide
        rec['read'] = '2026-12-07'
        out[key] = rec
        ld = rec.get('ld') or {}
        print(f'{key:26s} gate={rec.get("gate_ok")}  '
              f'ld_price={ld.get("price")}  our_price={rec.get("our_price")}  '
              f'rat={ld.get("rat") or rec.get("stars")}  rev={ld.get("rev") or rec.get("reviews")}')
    json.dump(out, open(OUT, 'w'), indent=1)
    print(f'\nwrote {OUT}')


if __name__ == '__main__':
    main()
