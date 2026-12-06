"""Mutation-test verify99: each mutation must produce a nonzero exit."""
import subprocess, re, shutil, sys

ART = 'content/articles/99-towing-listings-two-spec-fields.md'
BAK = '/tmp/a99.bak'
shutil.copy(ART, BAK)
orig = open(ART, encoding='utf-8').read()

MUTS = [
    ('store-brand count 20 -> 19',
     '**Twenty of the thirty products name no manufacturer at all.**',
     '**Nineteen of the thirty products name no manufacturer at all.**'),
    ('fields claim: name a third field',
     'The two fields are `Brand` and `Towing Type`.',
     'The two fields are `Brand`, `Towing Type` and `Weight`.'),
    ('row-count claim drifted',
     '[2, 2, 2, 2, 2, 2, 2, 2, 2, 2]',
     '[2, 2, 3, 2, 2, 2, 2, 2, 2, 2]'),
    ('spec row total drifted',
     'twenty of them are a brand name',
     'twenty-one of them are a brand name'),
    ('capacity product count drifted',
     'Three products in the category put a capacity figure',
     'Four products in the category put a capacity figure'),
    ('price spread drifted',
     'a 22× spread', 'a 23× spread'),
    ('dearest price invented',
     '$29.99 to $659.99', '$29.99 to $699.99'),
    ('23 percent claim drifted',
     'Twenty-three percent apart',
     'Twenty-four percent apart'),
    ('harness gap drifted',
     'differ by $7', 'differ by $8'),
    ('hook gap drifted',
     '**$4.50**', '**$5.50**'),
    ('empty panels count drifted',
     'Twenty identical panels', 'Nineteen identical panels'),
    ('invented dollar figure',
     'The two front tow hooks are the cleanest small example:',
     'The two front tow hooks are the cleanest small example at $12,345.00:'),
    ('says we measured',
     'We did not weigh', 'We measured'),
    ('adds commission language',
     'No figure in this article was supplied',
     'We may earn a commission. No figure in this article was supplied'),
    ('claims single-review pooling it did not observe',
     'each carries exactly one review at **2.0**',
     'each carries exactly two reviews at **2.0**'),
    ('brand invisibility claim dropped',
     '**It is not.**', '**It is.**'),
    ('store-brand split table row altered',
     '| `Store Brand` | 20 | **0** | **0** |',
     '| `Store Brand` | 20 | 2 | **0** |'),
    ('named-brand split table row altered',
     '| Named brand | 10 | 10 | 10 |',
     '| Named brand | 10 | 9 | 10 |'),
    ('drops the single-day disclosure',
     'one category, on one retailer, on one day',
     'several categories, on one retailer, on one day'),
    ('drops the capacity-is-a-claim disclosure',
     'We did not weigh', 'We weighed'),
    ('status reverted to draft',
     'status: published', 'status: draft'),
    ('slug drifted',
     'slug: towing-listings-two-spec-fields',
     'slug: towing-listings-spec-fields'),
    ('capture date drifted in the lede',
     'on **1 December 2026**', 'on **2 December 2026**'),
    ('last_updated drifted',
     'last_updated: 2026-12-01', 'last_updated: 2026-12-05'),
    ('data filename drifted',
     'silverado-towing-2026-12-01.json', 'silverado-towing-2026-12-02.json'),
    ('key_fact and fun_fact welded',
     'filter on."\nfun_fact:', 'filter on."fun_fact:'),
    ('unclosed quote in frontmatter',
     'slug: towing-listings-two-spec-fields',
     'slug: "towing-listings-two-spec-fields'),
    ('key_fact emptied',
     '  en: "**The entire 2019', '  en: ""**The entire 2019'),
    ('drops the tech-guide URL',
     'https://www.americantrucks.com/readytotow-at-tech-guides.html',
     'https://www.americantrucks.com/'),
    ('brand-listing claim: Hellwig count drifted',
     'Hellwig four times', 'Hellwig five times'),
    ('drops the Store Brand JSON-LD quote',
     '`"brand": {"@type": "Brand", "name": "Store Brand"}`',
     'a house label'),
    ('adds a we-installed claim',
     'We opened both.', 'We installed both.'),
    ('vehicle_also removed',
     'vehicle_also: [suv]', 'vehicle_also: []'),
]

bad = 0
for label, old, new in MUTS:
    if old not in orig:
        print(f'SKIP (pattern absent, NOT a pass): {label}')
        bad += 1
        continue
    open(ART, 'w', encoding='utf-8').write(orig.replace(old, new, 1))
    r = subprocess.run([sys.executable, 'verify99.py'], capture_output=True, text=True)
    fails_out = re.findall(r'FAIL: (.*)', r.stdout)
    caught = r.returncode != 0
    print(f'{"CAUGHT " if caught else "MISSED "} {label}')
    if caught and fails_out:
        print(f'           {fails_out[0][:100]}')
    if not caught:
        bad += 1

shutil.copy(BAK, ART)
print()
print('restored; re-running clean')
r = subprocess.run([sys.executable, 'verify99.py'], capture_output=True, text=True)
print(r.stdout.strip().splitlines()[-1])
print('problems:', bad)
