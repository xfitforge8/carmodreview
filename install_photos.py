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

Prefer --spec <file.json> over --caption. A caption containing a dollar amount
was passed as 01:"...$599.95 to $2,375.95..." and the shell expanded $599 and
$2,375 to nothing, so the installed file read "span .95 to ,375.95". Nothing in
the pipeline objected: the caption was non-empty, it was the right length, and
it described the right photograph. It was just missing the numbers.

A caption is prose the article's own figures rest on, so it is data, not a
command-line argument. The spec file holds:
    {"frames": [["01", "833320"]], "captions": {"01": "..."}, "viewed": ["833320"]}
"""
import json
import os
import shutil
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
STAGE = os.path.join(ROOT, 'out', 'pexels')
PHOTOS = os.path.join(ROOT, 'content', 'photos')


def install(slug, items, viewed=None):
    """items: [(position, pexels_id, caption)]

    `viewed` is the set of ids that have actually been looked at. It exists
    because of a real failure: four photographs were installed for the Android
    EQ article with captions written from the Pexels description rather than
    from the frame, and two of them described something the picture does not
    contain -- a "stereo control panel" that is a climate panel, and a "knob and
    its surround" that is a bare knob on white. The Pexels description is the
    photographer's caption for a stock library, not a description of the crop
    the article gets, and it is written to be searchable rather than accurate.

    So an id must be declared viewed before its caption is accepted. This is not
    proof -- nothing here can check that a human looked -- but it makes the
    omission a thing you have to type rather than a thing you can forget.
    """
    d = os.path.join(PHOTOS, slug)
    os.makedirs(d, exist_ok=True)
    cand_path = os.path.join(STAGE, slug, 'candidates.json')
    cand = {}
    if os.path.exists(cand_path):
        cand = {c['id']: c for c in json.load(open(cand_path, encoding='utf-8'))}
    viewed = viewed or set()
    for pos, pid, caption in items:
        src = os.path.join(STAGE, slug, 'preview', f'{pid}.jpg')
        if not os.path.exists(src):
            raise SystemExit(f'missing preview for {pid}; fetch it first')
        if not caption.strip():
            raise SystemExit(f'{pid}: refusing to install with an empty caption')
        if pid not in viewed:
            raise SystemExit(
                f'{pid}: caption written but image not declared viewed.\n'
                f'  Open out/pexels/{slug}/preview/{pid}.jpg first, then pass\n'
                f'  --viewed {pid} to confirm the frame matches the caption.')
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
    viewed = set()
    if '--spec' in sys.argv:
        spec = json.load(open(sys.argv[sys.argv.index('--spec') + 1],
                              encoding='utf-8'))
        frames = [(p, pid) for p, pid in spec['frames']]
        caps = spec['captions']
        viewed = set(spec.get('viewed', []))
        missing = [p for p, _ in frames if p not in caps]
        if missing:
            raise SystemExit(f'no caption for position(s) {missing}')
        install(slug, [(p, pid, caps[p]) for p, pid in frames], viewed=viewed)
        return 0
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == '--frame':
            for spec in args[i + 1].split(','):
                pos, pid = spec.split(':')
                frames.append((pos, pid))
            i += 2
        elif args[i] == '--viewed':
            viewed |= set(args[i + 1].split())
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
    install(slug, [(p, pid, caps[p]) for p, pid in frames], viewed=viewed)
    return 0


if __name__ == '__main__':
    sys.exit(main())
