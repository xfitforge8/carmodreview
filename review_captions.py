"""Print every installed caption beside what the photograph actually contains.

The failure this is for has now happened three times on this site: a caption
written from a stock library's description instead of from the frame, installed,
and only caught later on a contact sheet. A contact sheet is the wrong tool for
the final check -- a 340px thumbnail cannot tell a tenth-generation Civic from an
eighth, and it cannot see whether a "bench" is really a lift.

So the check is per image at full size, and the caption is printed beside it in
the same turn so the comparison is unavoidable. `--slug` with no `--only` walks
every photo for that article in order.

Run: python3 review_captions.py --slug civic-si-zero60-every-generation
"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PHOTOS = os.path.join(ROOT, 'content', 'photos')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--slug', required=True)
    ap.add_argument('--only', nargs='*')
    a = ap.parse_args()
    d = os.path.join(PHOTOS, a.slug)
    if not os.path.isdir(d):
        raise SystemExit(f'no photo directory for {a.slug}')
    files = sorted(f for f in os.listdir(d) if f.lower().endswith('.jpg'))
    if a.only:
        files = [f for f in files if any(f.startswith(o) for o in a.only)]
    if not files:
        raise SystemExit('nothing to review')
    print(f'=== {a.slug}: {len(files)} image(s) ===')
    for f in files:
        p = os.path.join(d, f)
        cap_p = os.path.splitext(p)[0] + '.txt'
        cap = (open(cap_p, encoding='utf-8').read().strip()
               if os.path.exists(cap_p) else '(NO CAPTION)')
        print(f'\n--- {f}')
        print(f'PATH {p}')
        print(f'CAPTION {cap}')
    print('\nOpen each PATH above and confirm the frame matches its CAPTION.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
