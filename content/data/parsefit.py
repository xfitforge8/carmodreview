"""Parse a product's fitment parenthetical into years, engines and variants.

The parenthetical is the last (...) group at the end of the product name, e.g.
  Corsa ... Dry Filter (19-26 5.3L Silverado 1500)
  RedRock ... Black (19-26 5.3L, 6.2L Silverado 1500)
  Holley ... Package (14-18 4.3L, 5.3L Silverado 1500 Double Cab, Crew Cab)
  AEM ... Intake; 4-Inch Diameter (Universal; Some Adaptation May Be Required)

Grammar observed across all 516 products:
  ( <year-spec> <engine-token>[, <engine-token>]* <vehicle> [<rest>] )
  ( Universal ... )
where <year-spec> is '19-26' or '2014' or '99-06' and <vehicle> is
'Silverado 1500' possibly prefixed 'Chevrolet' / 'Chevy'.

Everything after <vehicle> is trim or condition, never an engine.
"""
import re

VEHICLE = re.compile(r'\s*(?:Chevrolet|Chevy)?\s*Silverado\s*1500\b', re.I)
YEARSPEC = re.compile(r'^\s*((?:19|20)?\d{2})\s*(?:-\s*((?:19|20)?\d{2}))?\s*')
CORE = re.compile(r'\b([2-8]\.\d)\s*L\b')
GENERIC_V8 = re.compile(r'\bV8\b')


def parenthetical(name):
    """The trailing (...) of a product name, or '' if there is none."""
    if not name or not name.rstrip().endswith(')'):
        return ''
    depth, end = 0, len(name.rstrip()) - 1
    for i in range(end, -1, -1):
        if name[i] == ')':
            depth += 1
        elif name[i] == '(':
            depth -= 1
            if depth == 0:
                return name[i + 1:end]
    return ''


def full_year(tok, floor=1999):
    n = int(tok)
    if n < 100:
        n += 2000 if n <= 26 else 1900
    return n


def parse(name):
    """-> dict(parenthetical, universal, year_start, year_end, engines, variants, rest)."""
    p = parenthetical(name)
    out = {'parenthetical': p, 'universal': False, 'year_start': None, 'year_end': None,
           'engines': [], 'variants': [], 'rest': '', 'year_ok': False}
    if not p:
        return out
    if p.strip().lower().startswith('universal'):
        out['universal'] = True
        return out

    m = VEHICLE.search(p)
    head = p[:m.start()] if m else p
    out['rest'] = p[m.end():].strip() if m else ''

    ys = YEARSPEC.match(head)
    if not ys:
        return out
    lo = full_year(ys.group(1))
    hi = full_year(ys.group(2)) if ys.group(2) else lo
    out['year_start'], out['year_end'] = lo, hi
    out['year_ok'] = lo <= hi

    for tok in head[ys.end():].split(','):
        tok = tok.strip()
        if not tok:
            continue
        out['variants'].append(tok)
        c = CORE.search(tok)
        if c:
            out['engines'].append(c.group(1) + 'L')
        elif GENERIC_V8.search(tok):
            out['engines'].append('V8')
    out['engines'] = sorted(set(out['engines']))
    return out
