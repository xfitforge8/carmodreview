"""Walk AmericanTrucks category listings and record what each card publishes.

Every article this backs is the same kind of finding: a category's rail reports
one number, the cards underneath report something narrower, and the gap between
them is the story. Which spec fields a listing actually shows -- and which it
silently omits -- is a checkable claim about a live page, so it gets captured
with the conditions it was read under rather than read by eye.

Two things this is careful about, both learned the hard way on this site:

  * **A page captured mid-load serves a partial grid.** The card count is
    compared against the "Showing 1-N of M" counter before the page is stored,
    and any page where they disagree is recorded in `fails` rather than quietly
    kept. A short page that is stored anyway becomes a wrong total that nobody
    can trace.

  * **Cards are identity, not text.** Everything here is keyed on the product
    URL. Text is captured untruncated alongside so a spec field can be parsed
    later without another walk, but no figure is ever derived from a card whose
    URL resolved to a login page or a navigation link.

Resumable: each page is written to the output file as soon as it passes, so an
interrupted walk costs one page rather than the whole category.

Run: python3 capture_category_walk.py --key brake-pads
     python3 capture_category_walk.py --list
"""
import json
import os
import re
import sys
import time

sys.path.insert(0, '/tmp')
import nrun
import lib

OUT_DIR = 'content/data'
READ_DATE = '2026-12-07'

BASE = 'https://www.americantrucks.com/'

# key -> (category URL, what the walk is for)
CATEGORIES = {
    'brake-pads':        ('silverado-brake-pads-2007.html',
                          'which spec rows a brake pad listing publishes'),
    'brake-rotors':      ('silverado-brake-rotors-2007.html',
                          'drilled/slotted claims vs published rotor specs'),
    'diff-covers':       ('silverado-differential-covers-2007.html',
                          'cover capacity and drain/fill plug fields'),
    'led-light-bars':    ('silverado-led-light-bar-2007.html',
                          'lumens, beam pattern and IP rating claims'),
    'fog-lights':        ('silverado-fog-lights-2007.html',
                          'housing material, beam pattern and DOT/SEMA claims'),
}

JS = r"""function(){
  // The results counter is present in the document but not in body.innerText --
  // an overlay suppresses it from the rendered text while leaving the node
  // intact, so reading innerText reports "no counter" for a page that plainly
  // says "Showing 31-60 of 294". textContent ignores rendering entirely, which
  // is what is wanted for a number nobody is going to read off the screen.
  var t=document.documentElement.textContent||'';
  var m=t.match(/Showing\s+([0-9,]+)\s*-\s*([0-9,]+)\s+of\s+([0-9,]+)/i);
  var out={url:location.href, ready:document.readyState,
           h1:(document.querySelector('h1')||{}).textContent||'',
           showing:m?[m[1],m[2],m[3]]:null, cards:[], pending:0};

  // The cards are LI.product_container, not div -- selecting on div returns
  // zero while the page is fully rendered, which is exactly the false "rate
  // limited" the first version of this reported.
  //
  // The same class is also used by cross-sell rails ("additional_products",
  // "col_3" cards) that sit outside the results grid, so a bare class selector
  // reports 43 products for a page that shows 30. Everything is therefore read
  // from inside the results container, and the count is cross-checked against
  // the "Showing 1-N of M" counter before the page is accepted.
  var grid=document.querySelector('.image_grid.results .products_container')
        || document.querySelector('.image_grid.results');
  if(!grid) return JSON.stringify(out);
  out.grid_parent=(grid.className||'')+'|'+(grid.id||'');
  var boxes=grid.querySelectorAll('[class*="product_container"]');
  out.grid_size=boxes.length;
  for(var i=0;i<boxes.length;i++){
    var box=boxes[i];
    var a=box.querySelector('a[href$=".html"]');
    if(!a){out.pending++;continue;}
    // The card's own text, whitespace-collapsed but not truncated: the spec
    // fields are read out of this later, so a cut here is a lost field.
    out.cards.push({url:a.href,
                    txt:(box.innerText||'').replace(/\s+/g,' ').trim()});
  }
  return JSON.stringify(out);
}"""


def walk_page(page, url):
    """Read one page of the grid, polling until the grid and counter agree.

    The counter and the product cards resolve at different moments, so a single
    read after a fixed wait catches the page in one of two broken states: a
    counter with no grid, or a grid with the counter not yet written. Both are
    indistinguishable from a rate-limited page if you only look once, which is
    how the first version of this reported 0 cards for a page that had 30.
    So: navigate once, then poll, and only accept a read where card count and
    counter agree.
    """
    sid = nrun.session_init()
    nrun.call('navigate', {'page': page, 'action': 'url', 'url': url}, sid)
    time.sleep(4)

    rec = {}
    for attempt in range(1, 9):
        time.sleep(2 + attempt)
        sid = nrun.session_init()
        raw = lib.grab(page, JS, session=sid, timeout=120)
        try:
            rec = json.loads(raw)
        except Exception as e:
            rec = {'error': str(e), 'raw': raw[:300]}
        rec['attempt'] = attempt
        n = len(rec.get('cards') or [])
        sh = rec.get('showing')
        if n and sh:
            # showing = [first, last, total]
            want = int(sh[1].replace(',', '')) - int(sh[0].replace(',', '')) + 1
            rec['expected'] = want
            if n == want:
                rec['ok'] = True
                return rec
            rec['ok'] = False
            rec['why'] = f'{n} cards, counter implies {want}'
        else:
            rec['ok'] = False
            rec['why'] = ('no cards' if not n
                          else 'no counter (page served without a results header)')
    return rec


def main():
    if '--list' in sys.argv:
        for k, (u, _why) in CATEGORIES.items():
            print(f'  {k:16s} {u}')
        return 0

    key = CATEGORIES[sys.argv[sys.argv.index('--key') + 1]][0] \
        if '--key' in sys.argv else None
    keys = [sys.argv[sys.argv.index('--key') + 1]] if key else list(CATEGORIES)
    out_path = os.path.join(OUT_DIR, f'cat-walk-{keys[0]}-{READ_DATE}.json')

    D = {'captured': READ_DATE, 'source': 'americantrucks.com',
         'base': BASE, 'walks': {}, 'fails': []}
    if os.path.exists(out_path):
        D = json.load(open(out_path, encoding='utf-8'))

    for k in keys:
        path, why = CATEGORIES[k]
        base_url = BASE + path
        print(f'\n{k}: {base_url}')

        sid = nrun.session_init()
        op = nrun.call('tabs', {'action': 'new'}, sid)
        m = re.search(r'page\s+(\d+)', op or '')
        if not m:
            print('  no tab')
            continue
        page = int(m.group(1))
        walk = D['walks'].get(k) or {'target': base_url, 'why': why, 'pages': []}
        done_pages = {p['url'] for p in walk['pages']}
        try:
            first = None
            n = 1
            while True:
                url = base_url if n == 1 else f'{base_url}?page={n}'
                if url in done_pages:
                    got = next(p for p in walk['pages'] if p['url'] == url)
                    total = int((got.get('showing') or ['0', '0', '0'])[2].replace(',', ''))
                else:
                    got = walk_page(page, url)
                    got['n'] = n
                    if got.get('ok'):
                        walk['pages'].append(got)
                        done_pages.add(url)
                        json.dump(D, open(out_path, 'w'), indent=1)
                    else:
                        D['fails'].append({'walk': k, 'url': url,
                                           'why': got.get('why')})
                        json.dump(D, open(out_path, 'w'), indent=1)
                        print(f'  FAIL p{n}: {got.get("why")}')
                    total = int((got.get('showing') or ['0', '0', '0'])[2].replace(',', ''))
                if first is None:
                    first = total
                    D['walks'][k] = walk
                    D['walks'][k]['listing_total'] = total
                print(f'  p{n:<3} {len(got.get("cards") or []):>3} cards  '
                      f'of {total} total')
                if len(walk['pages']) * 30 >= total or n > 60:
                    break
                n += 1
        finally:
            sid = nrun.session_init()
            nrun.call('tabs', {'action': 'close', 'page': page}, sid)

    json.dump(D, open(out_path, 'w'), indent=1)
    print(f'\n-> {out_path}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
