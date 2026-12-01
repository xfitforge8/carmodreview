#!/usr/bin/env python3
"""Definitive, re-derivable count set for article 98.

Scope: 12 channels, the 30 most recent uploads of each (360 titles), plus the
description of 46 videos. Nothing about a video's spoken contents is claimed --
the transcript endpoint returned HTTP 200 with 0 bytes on every format and the
transcript panel would not open, so the article states that as a limitation
rather than working around it.
"""
import csv, json, re
chan = json.load(open('/tmp/yt_chan3.json'))
vid3 = json.load(open('/tmp/yt_vid3.json'))
banks = json.load(open('/tmp/yt_banks_desc.json'))

GM_CH = ['LonestarHawaiian','ag_trucks','hblakefitz','BuiltbyStatikworkz',
         'ErikRose_','C10TruckNerd','BADZ71','AmericanTrucksChevyGMC']
OTHER = ['bankspower','dirtking','fiftynation','BuildSeason']
ALL = GM_CH + OTHER
N = 30

POWER = re.compile(r'(\d[\d.,]*)\s*(?:hp|whp|bhp)\b', re.I)
MODEL = re.compile(r'\b[68]HP\d*\b')           # ZF 8HP/6HP -- transmission model
UNIT  = re.compile(r'(\d[\d.,]*)\s*(hp|whp|bhp|lb-ft|ft-lbs|psi|mpg|mph|mm|cfm|'
                   r'inch(?:es)?|watts?|seconds?|secs?|litres?|liters?|ci)\b', re.I)
GMRE  = re.compile(r'silverado|sierra|chevrolet|\bgmc\b|denali|z71|zr2|duramax|'
                   r'5\.3|6\.2|6\.0|\bC10\b|cateye|gmt800', re.I)
FORD  = re.compile(r'f-?150|f-?250|f100|coyote|ecoboost|raptor|powerstroke', re.I)
SUPER = re.compile(r"\b(fastest|best|worst|craziest|ultimate|insane|world'?s|worlds|"
                   r"monster|beast|biggest|impossible|legendary|killer|sickest)\b", re.I)
INSTR = re.compile(r'\b(dyno|dynojet|chassis dyno|flow bench|flowbench|airflow bench|'
                   r'mass airflow bench|bench test|instrumented|data log|datalog|'
                   r'thermocouple|climate chamber|pressure drop|backpressure)\b', re.I)

def secs(a):
    m = re.match(r'(\d+)\s*(mo|y|w|d|h|m|s)\b', (a or '').strip(), re.I)
    return int(m.group(1)) * {'y':31536000,'mo':2592000,'w':604800,'d':86400,
                              'h':3600,'m':60,'s':1}[m.group(2).lower()] if m else None
def subs_n(s):
    m = re.match(r'([\d.,]+)\s*([KM]?)', s or '')
    return int(float(m.group(1).replace(',',''))*{'K':1000,'M':1e6,'':1}[m.group(2)]) if m else 0
def vids_n(s):
    m = re.match(r'([\d,.]+)', s or '')
    return int(m.group(1).replace(',','')) if m else 0

rows, titles = [], []
for h in ALL:
    c = chan[h]; L = c['links'][:N]
    ages = [a for a in (secs(l.get('ago')) for l in L) if a]
    pw = [l for l in L if POWER.search(l['title']) and not MODEL.search(l['title'])]
    r = dict(handle=h, subs=subs_n(c['subs']), videos=vids_n(c['vids']), n=len(L),
             gm=sum(1 for l in L if GMRE.search(l['title'])),
             ford=sum(1 for l in L if FORD.search(l['title'])),
             power=len(pw), unit=sum(1 for l in L if UNIT.search(l['title'])),
             q=sum(1 for l in L if '?' in l['title']),
             sup=sum(1 for l in L if SUPER.search(l['title'])),
             newest=(min(ages)/86400) if ages else 0,
             span=(max(ages)/86400) if ages else 0)
    rows.append(r); titles += [(h, l) for l in L]

T = len(titles)
owner = {}
for h, c in chan.items():
    for l in c['links']: owner.setdefault(l['id'], h)

# Description sample: 38 from the GM channels + 8 from Banks Power
oth = []
for x in vid3.values():
    if not x.get('desc'): continue
    x = dict(x); x['chan'] = owner.get(x['id'], '?'); oth.append(x)
bk = []
for x in banks.values():
    y = dict(x); y['chan'] = 'bankspower'; bk.append(y)
descs = oth + bk

def dcount(group, rx):
    return sum(1 for x in group if rx.search(x['desc'] or ''))

S = dict(
    channels=len(rows), gm_channels=len(GM_CH), other_channels=len(OTHER),
    titles=T, per_channel=N,
    subs=sum(r['subs'] for r in rows),
    videos=sum(r['videos'] for r in rows),
    power=sum(r['power'] for r in rows),
    unit=sum(r['unit'] for r in rows),
    questions=sum(r['q'] for r in rows),
    superlatives=sum(r['sup'] for r in rows),
    power_channels=len({h for h, l in titles
                        if POWER.search(l['title']) and not MODEL.search(l['title'])}),
    desc=len(descs), desc_gm=len(oth), desc_banks=len(bk),
    desc_unit=dcount(descs, UNIT),
    desc_unit_gm=dcount(oth, UNIT),
    desc_unit_banks=dcount(bk, UNIT),
    desc_instr=dcount(descs, INSTR),
    desc_instr_gm=dcount(oth, INSTR),
    desc_instr_banks=dcount(bk, INSTR),
)
lens = sorted(len(x['desc'] or '') for x in descs)
S['desc_med'] = lens[len(lens)//2]
S['desc_min'], S['desc_max'] = lens[0], lens[-1]

print(json.dumps(S, indent=1))
print()
print(f"{'handle':<24}{'subs':>9}{'vids':>6}  {'GM':>3}{'Frd':>4}{'pow':>4}{'?':>3}{'sup':>4}  span")
for r in rows:
    print(f"@{r['handle']:<23}{r['subs']:>9,}{r['videos']:>6}  {r['gm']:>3}{r['ford']:>4}"
          f"{r['power']:>4}{r['q']:>3}{r['sup']:>4}  {r['span']:>4.0f}d")

print()
print('power figures stated, with channel:')
for h, l in titles:
    if POWER.search(l['title']) and not MODEL.search(l['title']):
        print(f"  @{h:<14} {POWER.search(l['title']).group(1):>6}  {l['title'][:64]}")

json.dump(S, open('/tmp/article98.json','w'), indent=1)
with open('/tmp/channel-claims-2026-12-02.tsv','w',newline='') as f:
    w = csv.writer(f, delimiter='\t')
    w.writerow(['channel','subscribers','videos','uploads_examined','gm_titles',
                'ford_titles','power_titles','question_titles','superlative_titles',
                'newest_upload_days','oldest_of_examined_days','checked'])
    for r in rows:
        w.writerow([r['handle'], r['subs'], r['videos'] or '', r['n'], r['gm'], r['ford'],
                    r['power'], r['q'], r['sup'], f"{r['newest']:.0f}",
                    f"{r['span']:.0f}", '2026-12-01'])
print('\nTSV rows:', len(rows))
