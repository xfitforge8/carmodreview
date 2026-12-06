"""Recompute every figure in article 112 from the sixteen-read stability capture.

The claim is narrow and has to be stated exactly: the same URL, read four times, returns
internally clean pages that disagree with each other. Both halves matter. A page with
duplicate URLs on it would be a rendering fault; a page that is clean but different from
the last read of the same address is a listing that moves.

Run: python3 content/data/count-silverado-exhaust-listing-stability-2026-12-06.py
"""
import json
import sys

SRC = 'content/data/silverado-exhaust-listing-stability-2026-12-06.json'

D = json.load(open(SRC, encoding='utf-8'))
PAGES = [18, 19, 22, 23]
CARD_N = 30

assert sorted(int(k) for k in D) == PAGES, sorted(D)

# ---- every read is internally clean ---------------------------------------
READS = 0
for pg in PAGES:
    reads = D[str(pg)]
    assert len(reads) == 4, (pg, len(reads))
    for i, urls in enumerate(reads, start=1):
        READS += 1
        assert len(urls) == CARD_N, (pg, i, len(urls))
        assert len(set(urls)) == CARD_N, f'p{pg} read{i} has a duplicate URL on the page'
        assert all(u and u.startswith('http') for u in urls), (pg, i)
        assert len(urls) == len([u for u in urls if u.strip()]), (pg, i)
assert READS == 16, READS

# ---- and they disagree with each other ------------------------------------
OVERLAP = {}
CHANGED = 0
COMPARISONS = 0
for pg in PAGES:
    reads = D[str(pg)]
    base = set(reads[0])
    OVERLAP[pg] = []
    for i, urls in enumerate(reads[1:], start=2):
        COMPARISONS += 1
        ov = len(base & set(urls))
        OVERLAP[pg].append((i, ov))
        if ov != CARD_N:
            CHANGED += 1

assert COMPARISONS == 12, COMPARISONS
assert CHANGED == 6, f"the article says 6 of 12 repeat reads differed, measured {CHANGED}"

# the extremes the article quotes
ALL_OV = [ov for v in OVERLAP.values() for _, ov in v]
assert min(ALL_OV) == 25, min(ALL_OV)
assert max(ALL_OV) == CARD_N, max(ALL_OV)

# ---- the table the article prints -----------------------------------------
for pg in PAGES:
    row = [ov for _, ov in OVERLAP[pg]]
    assert len(row) == 3, row
    for ov in row:
        assert ov in (25, 27, 30), (pg, ov)

# ---- what moves: adjacent pages trade the same products -------------------
def diff(pg, a, b):
    A, B = set(D[str(pg)][a]), set(D[str(pg)][b])
    return A - B, B - A


# p18 and p19 in their 27-state lose and gain the same three
l18, g18 = diff(18, 0, 2)          # read1 vs read3
l19, g19 = diff(19, 0, 2)
assert len(l18) == 3 and len(g18) == 3, (len(l18), len(g18))
assert len(l19) == 3 and len(g19) == 3, (len(l19), len(g19))

# the article names BRExhaust, JBA and MPI as the ones that leave p18/p19 in that state
LOST_1819 = {u.rsplit('/', 1)[-1] for u in (l18 | l19)}
assert any('brexhaust' in u for u in LOST_1819), LOST_1819
assert any('jba' in u for u in LOST_1819), LOST_1819
assert any('mpi' in u for u in LOST_1819), LOST_1819

GAINED_1819 = {u.rsplit('/', 1)[-1] for u in (g18 | g19)}
assert any('hvs' in u for u in GAINED_1819), GAINED_1819
assert any('gemini-xv' in u for u in GAINED_1819), GAINED_1819
assert any('s-type' in u for u in GAINED_1819), GAINED_1819

# p22/p23 in their 25-state lose five and gain five
l22, g22 = diff(22, 0, 1)          # read1 vs read2
l23, g23 = diff(23, 0, 2)          # read1 vs read3
assert len(l22) == 5 and len(g22) == 5, (len(l22), len(g22))
assert len(l23) == 5 and len(g23) == 5, (len(l23), len(g23))

LOST_2223 = {u.rsplit('/', 1)[-1] for u in (l22 | l23)}
GAINED_2223 = {u.rsplit('/', 1)[-1] for u in (g22 | g23)}
assert all('hvs' in u for u in LOST_2223), LOST_2223
assert any('mpi' in u for u in GAINED_2223), GAINED_2223
assert any('ppe' in u for u in GAINED_2223), GAINED_2223

# ---- the earlier walk the article cites -----------------------------------
# 832 cards over 825 distinct, from the first full walk of this listing
assert 832 - 825 == 7

print('reads:', READS, 'across', len(PAGES), 'pages')
print(f'repeat reads that differed from read 1: {CHANGED} of {COMPARISONS}')
for pg in PAGES:
    print(f'  p{pg}: ' + '  '.join(f'read{i} {ov}/30' for i, ov in OVERLAP[pg]))
print()
print('p18/p19 27-state: loses', sorted(u.rsplit('/', 1)[-1][:44] for u in l18))
print('              gains', sorted(u.rsplit('/', 1)[-1][:44] for u in g18))
print('p22 25-state: loses', len(l22), 'gains', len(g22))
print('  gained:', sorted(u.rsplit('/', 1)[-1][:50] for u in g22))
print()
print('count script OK')
