"""Install chosen photographs into an article's photo directory.

Separate from fetch_pexels.py's preview stage because the two are different
decisions. Previewing is "what could this be"; installing is "this is the
image, this is the section it belongs to, and this is what is in the frame".
Collapsing them would let a candidate land in content/photos/ without anyone
having committed to it.

Captions are passed in as arguments and written verbatim. This module will not
invent one, and it refuses to install an image with no caption at all -- an
uncaptioned figure on this site means the caption sidecar was forgotten, not
that the photograph is self-explanatory.

Files land as NN-<pexelsid>.jpg, which is the naming content/photos/README.md
specifies so the file stays traceable to its source page.

Run: python3 install_photos.py --slug brake-pad-shelf-scope-guide --frame 01:833320 --caption 01:"text"
"""
import json
import os
import shutil
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
STAGE = os.path.join(ROOT, 'out', 'pexels')
PHOTOS = os.path.join(ROOT, 'content', 'photos')


def install(slug, items):
    """items: [(position, pexels_id, caption)]"""
    d = os.path.join(PHOTOS, slug)
    os.makedirs(d, exist_ok=True)
    cand_path = os.path.join(STAGE, slug, 'candidates.json')
    cand = {}
    if os.path.exists(cand_path):
        cand = {c['id']: c for c in json.load(open(cand_path, encoding='utf-8'))}
    for pos, pid, caption in items:
        src = os.path.join(STAGE, slug, 'preview', f'{pid}.jpg')
        if not os.path.exists(src):
            raise SystemExit(f'missing preview for {pid}; fetch it first')
        if not caption.strip():
            raise SystemExit(f'{pid}: refusing to install with an empty caption')
        name = f'{int(pos):02d}-{pid}'
        dst = os.path.join(d, name + '.jpg')
        shutil.copy(src, dst)
        # The caption is the file the build reads; nothing here composes one.
        open(os.path.join(d, name + '.txt'), 'w',
             encoding='utf-8').write(caption.strip() + '\n')
        im = Image.open(dst)
        print(f'  {name}.jpg  {im.size[0]}x{im.size[1]}')
        if pid in cand:
            print(f'      source: {cand[pid]["alt"][:70]}')


def main():
    slug = sys.argv[sys.argv.index('--slug') + 1]
    frames = []
    caps = {}
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == '--frame':
            for spec in args[i + 1].split(','):
                pos, pid = spec.split(':')
                frames.append((pos, pid))
            i += 2
        elif args[i] == '--caption':
            j = i + 1
            while j < len(args) and not args[j].startswith('--'):
                pos, text = args[j].split(':', 1)
                caps[pos] = text
                j += 1
            i = j
        else:
            i += 1
    missing = [p for p, _ in frames if p not in caps]
    if missing:
        raise SystemExit(f'no caption for position(s) {missing}')
    install(slug, [(p, pid, caps[p]) for p, pid in frames])
    return 0


if __name__ == '__main__':
    sys.exit(main())
