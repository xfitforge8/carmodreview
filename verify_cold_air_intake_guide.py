"""Verify the cold air intake guide's figures against the live capture.

This guide quotes a price and a review count for three specific parts. On
7 December 2026 two of the three review counts had silently drifted (451->456,
2,814->2,817) and one sale had ended (aFe was quoted "on sale at $391.50", the
listing now reads $435.00 flat). None of that was visible from the prose, and
two of the three prices were still correct, which is exactly how the F-150
guide's 476-review drift got through earlier.

So this asserts the guide against content/data/flagship-prices-2026-12-07.json
rather than against itself, and pins each figure to the sentence that gives it
meaning -- the "site memory" failure on this project is a detector that passes
a renamed or swapped figure because it only asked whether the string appeared.

Distinctions this has to respect or it will report false failures:

  * **List versus sale price.** The AIRAID listing carries a $368.00 list and a
    $318.00 sale, and JSON-LD reports the sale price. The guide says both, so
    the assertion accepts either but requires the other one to be present too.
  * **"500+" is a real label.** The S&B listing caps its visible count at
    "500+", so the exact figure only appears in JSON-LD. That is not a conflict.
  * **The star distribution is gone.** Neither listing exposes a histogram any
    more, so the 86% and 89% shares are no longer re-readable. The guide says so
    in the text; this asserts that it says so, rather than asserting the number.

Run: python3 verify_cold_air_intake_guide.py
"""
import json
import re
import sys

ART = 'content/articles/09-cold-air-intake-guide.md'
DATA = 'content/data/flagship-prices-2026-12-07.json'

PRODUCTS = {
    'airaid-205-394': 'AIRAID',
    'afe-50-70042d': 'aFe',
    'sb-75-5138d': 'S&B',
}

# The same capture covers the leveling kit guide's three picks, which were
# re-read on the same day. Asserted from here because one capture proves both
# pages, and two verifiers reading the same JSON would drift apart.
ART_LEV = 'content/articles/01-leveling-kit-guide.md'
LEVELING = {
    'supreme-chsl07fl1500': '$49.95',
    'readylift-150-66-39150': '$149.95',
    'readylift-175-66-3921': '$529.95',
}

FAIL = []


def ck(label, cond):
    if not cond:
        FAIL.append(label)
        print(f'  FAIL  {label}')


def main():
    src = open(ART, encoding='utf-8').read()
    D = json.load(open(DATA, encoding='utf-8'))

    print(f'assertions against {ART}')
    print()

    # ---- the captures were read under conditions that make them usable ----
    # A record with gate_ok false is a failure, not a soft skip: "the source
    # did not load" is not evidence for a number. The check reads the value as
    # well as its presence, so flipping it to false cannot pass on the word.
    for k in PRODUCTS:
        ck(f'capture {k} exists', k in D)
        ck(f'capture {k} passed its gate',
           (D.get(k) or {}).get('gate_ok') is True
           and (D.get(k) or {}).get('gate_ok') is not False)
        ck(f'capture {k} carries a price',
           ((D.get(k) or {}).get('ld') or {}).get('price') is not None)

    # ---- every price in the guide matches its capture ---------------------
    # AIRAID is the list/sale case: JSON-LD holds 318.00, the guide quotes both.
    a = (D['airaid-205-394'].get('ld') or {})
    ck('AIRAID sale price is the captured price',
       f"${float(a['price']):,.2f}" in src)
    ck('AIRAID keeps the list price alongside the sale price',
       'list $368.00, on sale at $318.00' in src)

    f_ = (D['afe-50-70042d'].get('ld') or {})
    ck('aFe price is the captured price',
       f"${float(f_['price']):,.2f} &middot;" in src)
    ck('aFe no longer claims an ended sale',
       'on sale at $391.50' not in src and 'on sale at $' not in
       _afe_block(src))

    s_ = (D['sb-75-5138d'].get('ld') or {})
    ck('S&B price is the captured price',
       f"${float(s_['price']):,.2f} &middot;" in src)
    # Every pick has a price spec row; a count alone let the S&B row drift
    # while the AIRAID and aFe rows kept the string present.
    ck('the S&B spec row pins the captured price',
       f"<dt>Price</dt><dd>${float(s_['price']):,.2f}</dd>" in src)
    ck('there are exactly three price spec rows',
       src.count('<dt>Price</dt><dd>$') == 3)

    # ---- every review count in the guide matches its capture -------------
    for k, label in PRODUCTS.items():
        rec = D[k].get('ld') or {}
        n = rec.get('rev')
        ck(f'{label} review count is captured ({n})', n is not None)
        if n is None:
            continue
        ck(f'{label} quotes the captured review count {n}',
           f'{int(n):,}' in src or str(n) in src)
        ck(f'{label} spec row quotes the captured count {n}',
           f'<dt>Owner reviews</dt><dd>{int(n):,}</dd>' in src)

    # ---- the counts that drifted must not survive anywhere ---------------
    for stale, label in [('451', 'aFe'), ('2,814', 'S&B')]:
        ck(f'no stale {label} count ({stale}) remains', stale not in src)

    # ---- availability is stated, and it is the captured availability -----
    ck('S&B out-of-stock claim matches the capture',
       'OutOfStock' in (s_.get('avail') or '')
       and 'Out of stock at AmericanTrucks' in src)
    ck('aFe is stated as in stock, matching the capture',
       'InStock' in (f_.get('avail') or '') and 'is in stock' in src)

    # ---- distributions that can no longer be read are labelled as such ---
    # Both shares are stated in the past tense with their provenance, because
    # neither listing exposes a histogram now. An assertion on the number alone
    # would happily pass a figure nobody can check.
    ck('the 86% share is marked as an earlier reading',
       re.search(r'86%[^.]{0,80}(when we last|earlier reading)', src) is not None)
    ck('the 89% share is marked as an earlier reading',
       re.search(r'89%[^.]{0,80}(when we last|were four or five)', src,
                 re.S) is not None)

    # ---- provenance and freshness ----------------------------------------
    ck('the read date is today', '7 December 2026' in src)
    ck('no 27 November read date survives',
       '27 November 2026' not in src and '27 Nov 2026' not in src)
    ck('frontmatter is updated to the read date',
       'last_updated: 2026-12-07' in src)
    # Each product slug should appear twice: once in the buy row, once in the
    # Sources list. Presence alone passes when one of the two is deleted, which
    # leaves a pick with a broken or missing link and no other symptom.
    for u in ['airaid-silverado1500-performance-cold-air-intake-yellow-synthamax-dry-filter-205-394.html',
              'afe-silverado1500-momentum-gt-cold-air-intake-pro-dry-s-filter-black-50-70042d.html',
              'sb-silverado1500-cold-air-intake-dry-extendable-filter-75-5138d.html']:
        ck(f'product URL appears in both the buy row and Sources: {u[:28]}',
           src.count(u) >= 2)

    # ---- the guide's hard claims about legality are unchanged ------------
    # Only two of the three listings state a CARB status; S&B states nothing,
    # and the guide says exactly that rather than implying all three are banned.
    ck('the two stated CARB bans are both present',
       src.count('Not CARB legal in California.') == 2)
    ck('S&B is described as silent on CARB, not as banned',
       'listing says nothing about CARB at all' in src)
    ck('the absence-is-not-clearance caveat survives',
       'Absence\n  of an EO number is not proof of illegality' in src)
    ck('no commission language', not re.search(r'commission|affiliate', src, re.I))
    ck('no /posts/ URL', '/posts/' not in src)

    # ---- the leveling kit guide, re-read on the same day ------------------
    lev = open(ART_LEV, encoding='utf-8').read()
    for k, price in LEVELING.items():
        rec = (D.get(k) or {}).get('ld') or {}
        ck(f'leveling capture {k} passed its gate',
           (D.get(k) or {}).get('gate_ok') is True)
        ck(f'{k} price still matches the capture', rec.get('price') is not None
           and f"${float(rec['price']):,.2f}" in lev)
        ck(f'{k} price spec row matches', rec.get('price') is not None
           and f"<dt>Price</dt><dd>${float(rec['price']):,.2f}</dd>" in lev)
        # Two picks carry an "Owner reviews" spec row and the 1.75-inch kit
        # does not, so the count is asserted wherever it actually appears
        # rather than against a row that only two of the three have.
        n = rec.get('rev')
        if n is None:
            ck(f'{k} review count matches', False)
        else:
            # How often a count is stated differs by pick: the two cheaper
            # kits state it in the pick-price line and again in the spec row,
            # the 1.75-inch kit states it once in prose. The requirement is
            # therefore "as many times as this pick actually states it", which
            # is what makes a single drifted occurrence fail rather than hide
            # behind a second copy of the old value.
            want = {'readylift-175-66-3921': 1,
                    'readylift-150-66-39150': 3,
                    'supreme-chsl07fl1500': 2}[k]
            occ = (lev.count(f'{n} reviews')
                   + lev.count(f'{int(n):,} ratings')
                   + lev.count(f'<dd>{n}</dd>'))
            ck(f'{k} review count appears {want}x ({n})', occ == want)
    ck('the leveling guide quotes no more precision than the listing shows',
       '4.94' not in lev and '4.88' not in lev)
    ck('the leveling guide labels the 88% share as an earlier reading',
       'When we last read the distribution, 88%' in lev
       and 'now reports only the average' in lev)
    ck('the leveling guide carries the same read date',
       '7 December 2026' in lev and '27 November 2026' not in lev
       and '27 Nov 2026' not in lev)
    ck('the open-box figure is still stated', 'open box from $317.97' in lev)

    print()
    if FAIL:
        print(f'FAILURES: {len(FAIL)}')
        for f in FAIL:
            print('  -', f)
        return 1
    print('all assertions checked: pass')
    return 0


def _afe_block(src):
    """The aFe pick block, so a sale claim in another block cannot satisfy it."""
    i = src.find('aFe Momentum GT, Pro DRY S, sealed box')
    if i < 0:
        return ''
    return src[i:i + 2600]


if __name__ == '__main__':
    sys.exit(main())
