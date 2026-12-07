"""Capture every source article 113 cites, in one reproducible pass.

Article 113 claims two Range modules both fit a 2023-2026 5.3L truck, that only
one carries a CARB EO, and that a 2026 Silverado's 5.3 is the L84 with DFM. Each
of those is a checkable statement about a live page, so each gets captured here
with the conditions it was read under, and written to content/data/ where the
verifier can re-read it.

The gate that matters: a page captured mid-load can serve placeholder values.
Every record here carries readyState and whether its expected field was actually
found, and a record that failed its gate is written with gate_ok false rather
than dropped -- so the verifier sees the failure instead of a missing file.

Run: python3 capture_afm_dfm_2026.py
"""
import json
import re
import sys
import time

sys.path.insert(0, '/tmp')
import nrun
import lib

OUT = 'content/data/afm-dfm-2026.json'

PAGES = [
    # (key, url, what the article needs from it)
    ('gma_2026_silverado',
     'https://gmauthority.com/blog/gm/chevrolet/silverado/2026-chevrolet-silverado/2026-chevrolet-silverado-1500/',
     'L84 / 5.3L / 355 hp / 383 lb-ft / 10-speed MHS'),
    ('gma_dfm_unchanged',
     'https://gmauthority.com/blog/2026/03/no-gm-hasnt-removed-dfm-in-2026-chevy-silverado-gmc-sierra-ai-slop-report/',
     'DFM still on 2026; no change made for the model year'),
    ('range_ra007',
     'https://www.rangetechnology.com/products/ra007',
     'EO D-115-35 / Emission Code 1 / 2-3 MPG coasting / 2023-2026 fitment'),
    ('range_ra010',
     'https://www.rangetechnology.com/products/dfm_module/parts/RA010',
     'Emission Code 7 / NOT LEGAL in CA / $399.95 / 0-cylinder caveat'),
    ('at_ra007',
     'https://www.americantrucks.com/range-silverado1500-dfm-module-ra007.html',
     '$264.95 / 4.7 / 142 reviews'),
]

JS = r"""function(){
  var b=(document.body?document.body.innerText:'').replace(/\s+/g,' ');
  var out={url:location.href, readyState:document.readyState};

  // schema.org Product, when present: the authoritative price/rating.
  var ld=null;
  document.querySelectorAll('script[type="application/ld+json"]').forEach(function(s){
    try{
      var j=JSON.parse(s.textContent||'');
      var arr=Array.isArray(j)?j:(j['@graph']||[j]);
      arr.forEach(function(o){
        if(o && /Product/i.test(String(o['@type']))){
          var off=Array.isArray(o.offers)?o.offers[0]:o.offers;
          ld={name:o.name||null, price:off&&off.price!=null?String(off.price):null,
              avail:off&&off.availability||null,
              rat:o.aggregateRating&&o.aggregateRating.ratingValue||null,
              rev:o.aggregateRating&&(o.aggregateRating.reviewCount||
                   o.aggregateRating.ratingCount)||null};
        }
      });
    }catch(e){}
  });
  out.ld=ld;

  // Every claim the article makes is a literal string on one of these pages.
  // Record presence of each so the verifier tests the page, not my summary.
  out.emit = {
    emission_code_1: /Emission Code 1\b/i.test(b),
    emission_code_7: /Emission Code 7\b/i.test(b),
    eo_d115_35: /D-115-35/.test(b),
    not_legal_ca: /NOT LEGAL FOR SALE OR USE IN THE STATE OF CALIFORNIA/i.test(b),
    mpg_2_to_3: /2-3 MPG|2 to 3 MPG/i.test(b),
    zero_cyl_caveat: /0-Cylinder Mode.{0,120}coasting|coasting.{0,120}0-Cylinder/i.test(b),
    fit_2023_2026: /2023-2026|2023–2026/.test(b),
    fit_53_and_62: /5\.3L and 6\.2L/i.test(b),
    l84: /\bL84\b/.test(b),
    hp_355: /355/.test(b),
    tq_383: /383/.test(b),
    ten_speed_mhs: /10-Speed Automatic \(MHS\)/i.test(b),
    dfm_unchanged: /no changes have been made for the 2026 model year/i.test(b),
    emission_code_1_label: /"Emission Code"\s*:\s*"1"/.test(
        Array.prototype.map.call(
          document.querySelectorAll('script[type="application/ld+json"]'),
          function(s){return s.textContent||'';}).join(' '))
  };

  // Context snippets, so a wrong read is visible when the JSON is inspected.
  function ctx(re){ var m=b.match(re); return m?m[0].slice(0,260):null; }
  out.ctx = {
    emission: ctx(/.{0,80}Emission Code \d.{0,120}/),
    eo: ctx(/.{0,60}D-115-\d+.{0,80}/),
    mpg: ctx(/.{0,120}(2-3 MPG|2 to 3 MPG).{0,180}/),
    not_legal: ctx(/.{0,80}NOT LEGAL FOR SALE.{0,160}/i),
    engine: ctx(/.{0,60}5\.3L L84.{0,160}/),
    dfm: ctx(/.{0,80}no changes have been made.{0,200}/i)
  };

  return JSON.stringify(out);
}"""


def read_one(key, url):
    sid = nrun.session_init()
    op = nrun.call('tabs', {'action': 'new'}, sid)
    m = re.search(r'page\s+(\d+)', op or '')
    if not m:
        return {'error': 'no tab', 'raw': (op or '')[:200], 'gate_ok': False}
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
                rec = {'error': str(e), 'raw': raw[:500]}
            rec['attempt'] = attempt
            rec['gate_ok'] = rec.get('readyState') == 'complete'
            if rec['gate_ok']:
                break
            time.sleep(1)
    finally:
        sid = nrun.session_init()
        nrun.call('tabs', {'action': 'close', 'page': page}, sid)
    return rec


def main():
    out = {}
    for key, url, need in PAGES:
        rec = read_one(key, url)
        rec['needs'] = need
        out[key] = rec
        ok = rec.get('gate_ok')
        print(f'{key:22s} gate={ok}  ready={rec.get("readyState")}  need: {need}')
        if rec.get('ld'):
            print(f'   ld: {json.dumps(rec["ld"])}')
        e = rec.get('emit') or {}
        found = [k for k, v in e.items() if v]
        print(f'   emit true: {", ".join(found) if found else "(none)"}')
    json.dump(out, open(OUT, 'w'), indent=1)
    print(f'\nwrote {OUT}')


if __name__ == '__main__':
    main()
