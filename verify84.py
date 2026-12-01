import json, re, csv, sys

ROWS = list(csv.DictReader(open('content/data/coilovers-silverado-2026-11-27.tsv'), delimiter='\t'))
ART  = open('content/articles/84-coilovers-vs-leveling-kit-silverado.md', encoding='utf-8').read()
ok = fail = 0
def chk(label, cond, extra=''):
    global ok, fail
    if cond: ok += 1
    else:
        fail += 1
        print('  FAIL:', label, extra)

def num(x):
    try: return round(float(x), 2)
    except: return None

# 1. count
chk('16 kits in dataset', len(ROWS) == 16, len(ROWS))
chk('article says Sixteen', '**Sixteen coilover kits' in ART)
chk('no retired-language sections', '## KR' not in ART and '## ES' not in ART)
chk('no Hangul in the article', not re.search('[\uac00-\ud7af]', ART))

# 2. price range
ps = [num(r['price']) for r in ROWS if r['price']]
chk('min price 449.95', min(ps) == 449.95, min(ps))
chk('max price 2240.95', max(ps) == 2240.95, max(ps))
chk('article states min', '$449.95' in ART)
chk('article states max', '$2,240.95' in ART)

# 3. Aldan Road Comp pair: same price, different spring
road = [r for r in ROWS if r['series'] == 'Road Comp']
chk('two Road Comp kits', len(road) == 2, len(road))
chk('Road Comp both 807.26', all(num(r['price']) == 807.26 for r in road), [r['price'] for r in road])
chk('Road Comp springs differ', {r['spring_lb'] for r in road} == {'700', '800'}, [r['spring_lb'] for r in road])
chk('article states 807.26 twice', ART.count('$807.26') >= 3)

# 4. RCX delta exactly 9.00
rcx = [r for r in ROWS if r['series'] == 'RCX']
chk('two RCX kits', len(rcx) == 2, len(rcx))
rp = sorted(num(r['price']) for r in rcx)
chk('RCX delta 9.00', round(rp[1] - rp[0], 2) == 9.00, rp)
chk('RCX prices 1042.15 / 1051.15', rp == [1042.15, 1051.15], rp)
chk('RCX springs 700/800', {r['spring_lb'] for r in rcx} == {'700', '800'}, [r['spring_lb'] for r in rcx])
chk('article states 1042.15', '$1,042.15' in ART)
chk('article states 1051.15', '$1,051.15' in ART)
chk('article states $9.00', '$9.00' in ART)

# 5. review claims
withrev = [r for r in ROWS if r['reviews'].strip()]
chk('only one kit has reviews', len(withrev) == 1, [(r['name'][:30], r['reviews']) for r in withrev])
chk('that kit is Mammoth at 639.99', withrev and withrev[0]['brand'] == 'Mammoth' and num(withrev[0]['price']) == 639.99)
chk('that kit has 7 reviews', withrev and withrev[0]['reviews'] == '7', withrev[0]['reviews'] if withrev else None)
chk('article states 7 reviews', 'with 7 reviews' in ART or '리뷰 7개' in ART)

# 6. travel claims
icon_450 = [r for r in ROWS if num(r['price']) == 449.95]
chk('449.95 kit is ICON EXP', icon_450 and 'EXP' in icon_450[0]['name'], icon_450[0]['name'][:40] if icon_450 else None)
chk('449.95 travel 2.375-3.75', icon_450 and icon_450[0]['travel_in'] == '2.375-3.75', icon_450[0]['travel_in'] if icon_450 else None)
chk('article states 2.375 to 3.75', '2.375 to 3.75' in ART)

top = [r for r in ROWS if num(r['price']) == 2240.95]
chk('two kits at 2240.95', len(top) == 2, len(top))
chk('those travels are 0-1.5 and 1.5-3.5', {r['travel_in'] for r in top} == {'0-1.50', '1.50-3.50'}, [r['travel_in'] for r in top])
chk('article states both ranges', '0 to 1.50 in' in ART and '1.50 to 3.50 in' in ART)

travelled = [r for r in ROWS if r['travel_in'].strip()]
chk("thirteen kits state travel", len(travelled) == 13, len(travelled))
chk('article says Thirteen of these sixteen', 'Thirteen of these sixteen' in ART)

# 7. four ICON at 1664.96-2240.95
big = [r for r in ROWS if num(r['price']) >= 1664.96]
chk('six kits >= 1664.96', len(big) == 6, len(big))
chk('all six are ICON', all('ICON' in r['name'] for r in big))
chk('all six zero reviews', all(not r['reviews'].strip() for r in big))
chk('article says six most expensive', 'The six most expensive kits' in ART)
top3 = [r for r in ROWS if num(r['price']) == 1970.95]
chk('1970.95 kit exists', len(top3) == 1, len(top3))
chk('1970.95 travel 1.50-3.50', top3 and top3[0]['travel_in'] == '1.50-3.50', top3[0]['travel_in'] if top3 else None)
chk('article states 1,970.95', '$1,970.95' in ART)
chk('270 less than 2240.95', round(2240.95-1970.95,2) == 270.00)
chk('article states 270 less', '$270 less' in ART)

# 8. the 449.95 floor claim
chk('floor is 449.95', min(ps) == 449.95)
chk('article calls it the floor', 'at the floor' in ART)

# 9. no fabricated CARB/commission/promo violations
chk('no commission line', 'commission' not in ART.lower() and 'affiliate' not in ART.lower())
chk('no invented 0-60', '0-60' not in ART and '0 to 60' not in ART)

# 10. source date present
chk('date stated', '27 November 2026' in ART)
chk('catalog total 146', '146 coilovers' in ART)

print('\n%d assertions, %d failures' % (ok + fail, fail))
sys.exit(1 if fail else 0)
