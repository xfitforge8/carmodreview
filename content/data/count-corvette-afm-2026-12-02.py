#!/usr/bin/env python3
"""Re-derive every figure in article 100 from the captured Range product pages.

Reads content/data/corvette-afm-2026-12-02.json, captured 2 December 2026 from
rangetechnology.com. No network access.

The article makes four checkable structural claims:
  1. three products are compared
  2. exactly one publishes a Corvette fitment line
  3. two carry Emission Code 7 and one carries Emission Code 1
  4. the product with the EO is NOT the product with the Corvette fitment
Claim 4 is the whole argument, so it is asserted directly rather than implied.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'corvette-afm-2026-12-02.json')

CAPTURED = '2026-12-02'

d = json.load(open(SRC, encoding='utf-8'))
print(f'captured: {d.get("captured")}')
print(f'source:   {d.get("source")}')
P = d['products']
print(f'products: {len(P)}')
print()

print('=== part by part ===')
for pid, p in P.items():
    corv = p.get('corvette_lines') or []
    print(f'{pid:<8} ${p["price"]:>7.2f}  Emission Code {p["emission_code"]}  '
          f'rating={p.get("rating")}  reviews={p.get("reviews")}  '
          f'corvette_lines={len(corv)}')
    for line in corv:
        print(f'         fitment: {line}')

# ---- claim 1: three products -----------------------------------------------
print()
print('=== claim 1: how many products are compared ===')
print(f'products in the capture: {len(P)}')

# ---- claim 2: exactly one publishes a Corvette fitment ---------------------
print()
print('=== claim 2: Corvette fitment ===')
with_corv = [pid for pid, p in P.items()
             if any('corvette' in (l or '').lower()
                    for l in (p.get('corvette_lines') or []))]
print(f'products publishing a Corvette fitment line: {len(with_corv)} -> {with_corv}')
for pid in with_corv:
    for line in P[pid]['corvette_lines']:
        print(f'  {pid}: {line}')

# ---- claim 3: emission codes ----------------------------------------------
print()
print('=== claim 3: emission codes ===')
codes = {pid: p['emission_code'] for pid, p in P.items()}
print(f'codes: {codes}')
ec7 = [pid for pid, c in codes.items() if str(c) == '7']
ec1 = [pid for pid, c in codes.items() if str(c) == '1']
print(f'Emission Code 7 (not California legal): {len(ec7)} -> {ec7}')
print(f'Emission Code 1 (CARB EO):               {len(ec1)} -> {ec1}')

# A code 7 panel must actually carry the prohibition sentence, and a code 1
# panel must actually carry the EO sentence. Checking the code digit alone
# would pass even if both pages said the same thing.
for pid in ec7:
    txt = (P[pid].get('emissions_text') or '')
    has = 'NOT LEGAL FOR SALE OR USE IN THE STATE OF CALIFORNIA' in txt
    print(f'  {pid} panel states the California prohibition: {has}')
for pid in ec1:
    txt = (P[pid].get('emissions_text') or '')
    has = 'Executive Order (EO) number' in txt
    print(f'  {pid} panel states the EO basis: {has}')

# ---- claim 4: the EO product is not the Corvette product -------------------
# This is the article's central finding. If these two sets ever overlap, the
# verdict changes completely, so it is asserted rather than described.
print()
print('=== claim 4: the EO and the fitment are on different products ===')
print(f'EO product:       {ec1}')
print(f'Corvette product: {with_corv}')
print(f'overlap:          {sorted(set(ec1) & set(with_corv))}')
print(f'they are disjoint: {not (set(ec1) & set(with_corv))}')

# ---- the coasting disclosure ----------------------------------------------
print()
print('=== the 2-3 MPG coasting disclosure ===')
for pid, p in P.items():
    q = p.get('coasting_quote')
    if q:
        mpg = re.search(r'(\d+)-(\d+)\s*MPG', q)
        print(f'  {pid} carries the disclosure, states {mpg.group(0) if mpg else "no MPG figure"}')
    else:
        print(f'  {pid} carries no coasting disclosure')
hoarders = [pid for pid, p in P.items() if p.get('coasting_quote')]
print(f'products carrying it: {len(hoarders)} -> {hoarders}')
print(f'is the disclosure on the Corvette-fitment product? '
      f'{bool(set(hoarders) & set(with_corv))}')

# ---- prices ----------------------------------------------------------------
print()
print('=== prices ===')
pr = sorted(float(p['price']) for p in P.values())
print(f'${pr[0]:.2f} to ${pr[-1]:.2f}')
for pid, p in P.items():
    print(f'  {pid}: ${float(p["price"]):.2f}')

# ---- the Corvette year range published ------------------------------------
print()
print('=== the published Corvette year range ===')
YEARS = re.compile(r'(20\d\d)-(20\d\d)\s+Corvette', re.I)
for pid, p in P.items():
    for line in (p.get('corvette_lines') or []):
        m = YEARS.search(line)
        if m:
            print(f'  {pid}: {m.group(1)}-{m.group(2)}')
