"""Source Pexels photographs for articles that have none.

Why a browser and then curl, rather than one or the other:

  * The search page has to be *rendered*. Pexels' grid is client-side, so the
    photo ids and their descriptions exist only after the page runs; an HTTP
    fetch of the same URL returns a shell with no candidates in it. So the
    search is read out of a live page over the CDP bridge.
  * The bytes are better curled. A megabyte of base64 per image through a
    bridge that caps a call at 30 seconds is what makes a 40-image batch fail
    halfway -- the same reason fetch_products.py splits the two.

Two rules from content/photos/README.md are enforced here rather than left to
whoever is writing captions:

  * **The source id goes in the filename** (NN-<id>.jpg) so the file stays
    traceable to the page it came from.
  * **A caption is never generated.** This module writes no .txt at all. The
    only thing that can write a caption is a person who has opened the image,
    and the whole reason this file exists is that three captions on this site
    once described photographs nobody had looked at.

Every candidate is recorded with its Pexels description and dimensions, so the
text in `out/candidates.json` is the photographer's own description rather than
ours. That description is a claim about the frame from the source, not from us.

Run: python3 fetch_pexels.py search --slug <slug> --q "brake caliper"
     python3 fetch_pexels.py fetch  --slug <slug> --id 6870299 4022543
     python3 fetch_pexels.py missing
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse

sys.path.insert(0, '/tmp')
import nrun
import lib

ROOT = os.path.dirname(os.path.abspath(__file__))
PHOTOS = os.path.join(ROOT, 'content', 'photos')
STAGE = os.path.join(ROOT, 'out', 'pexels')

# Pexels serves any width by rewriting this parameter; 1600 on the long edge is
# what the rest of this site's photos are, and photos.py downsizes to 1200.
SRC = 'https://images.pexels.com/photos/{id}/pexels-photo-{id}.jpeg?auto=compress&cs=tinysrgb&w=1600'

HARVEST = r"""function(){
  var out={url:location.href, title:document.title, imgs:[]};
  var im=document.querySelectorAll('img');
  for(var i=0;i<im.length;i++){
    var s=im[i].currentSrc||im[i].src||'';
    var m=s.match(/photos\/(\d+)\//);
    if(!m) continue;
    // Editorial search pages mix real results with a "related searches" strip
    // whose thumbnails are 40px icons. A thumbnail under 150px is a nav chip,
    // not a photograph, and counting one as a candidate puts a 40px square in
    // the batch.
    if(im[i].naturalWidth && im[i].naturalWidth < 150) continue;
    var a=im[i].closest('a');
    out.imgs.push({id:m[1], w:im[i].naturalWidth, h:im[i].naturalHeight,
                   alt:(im[i].alt||'').replace(/\s+/g,' ').trim(),
                   href:a?(a.getAttribute('href')||''):''});
  }
  return JSON.stringify(out);
}"""


def _page_open():
    sid = nrun.session_init()
    op = nrun.call('tabs', {'action': 'new'}, sid)
    m = re.search(r'page\s+(\d+)', op or '')
    return int(m.group(1)) if m else None


def _page_close(pid):
    sid = nrun.session_init()
    nrun.call('tabs', {'action': 'close', 'page': pid}, sid)


def search(query, orientation='landscape'):
    """Photographs matching a query, as the search page itself describes them.

    The orientation filter is passed because a 9:16 portrait shot of a brake
    caliper is unusable as a 3:2 hero and the build would have to crop most of
    it away. Requesting landscape gets the crop right at the source.
    """
    url = 'https://www.pexels.com/search/' + urllib.parse.quote(query) + '/'
    if orientation:
        url += f'?orientation={orientation}'
    pid = _page_open()
    if pid is None:
        return []
    try:
        sid = nrun.session_init()
        nrun.call('navigate', {'page': pid, 'action': 'url', 'url': url}, sid)
        time.sleep(5)
        sid = nrun.session_init()
        raw = lib.grab(pid, HARVEST, session=sid, timeout=120)
        try:
            d = json.loads(raw)
        except Exception:
            return []
        seen, out = set(), []
        for x in d.get('imgs') or []:
            if x['id'] in seen or not x.get('w'):
                continue
            seen.add(x['id'])
            x['query'] = query
            out.append(x)
        return out
    finally:
        _page_close(pid)


def download(photo_id, path):
    """curl the bytes. Reports the size so a truncated file cannot pass as one."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    r = subprocess.run(
        ['curl', '-sL', '-m', '90', '-o', path,
         '-A', 'CarModReview/1.0 (photo sourcing)', SRC.format(id=photo_id),
         '-w', '%{http_code} %{size_download}'],
        capture_output=True, text=True)
    code, size = (r.stdout.strip().split() + ['', ''])[:2]
    if code != '200' or not size.isdigit() or int(size) < 20000:
        if os.path.exists(path):
            os.remove(path)
        return None
    return int(size)


def cmd_search(slug, queries):
    hits = {}
    for q in queries:
        for x in search(q):
            hits.setdefault(x['id'], x)
        print(f'  {q}: {len(hits)} cumulative')
    dst = os.path.join(STAGE, slug, 'candidates.json')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    old = {}
    if os.path.exists(dst):
        old = {x['id']: x for x in json.load(open(dst, encoding='utf-8'))}
    old.update(hits)
    json.dump(list(old.values()), open(dst, 'w'), indent=1)
    print(f'{len(old)} candidates -> {dst}')


def cmd_fetch(slug, ids):
    dst = os.path.join(STAGE, slug, 'preview')
    for pid in ids:
        path = os.path.join(dst, f'{pid}.jpg')
        n = download(pid, path)
        print(f'  {pid}  {n or "FAILED"}')


def cmd_missing():
    import glob
    pub = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'content/articles/*.md'))):
        s = open(f, encoding='utf-8').read()
        m = re.search(r'^slug:\s*(.+?)\s*$', s, re.M)
        st = re.search(r'^status:\s*(.+?)\s*$', s, re.M)
        if m and st and st.group(1) == 'published':
            pub[m.group(1)] = f
    have = {d for d in os.listdir(PHOTOS)
            if os.path.isdir(os.path.join(PHOTOS, d))}
    miss = sorted(k for k in pub if k not in have)
    for k in miss:
        print(k)
    print(f'\n{len(pub)} published, {len(miss)} without a photo directory')


def main():
    if '--slug' not in sys.argv:
        return cmd_missing() if 'missing' in sys.argv else 1
    slug = sys.argv[sys.argv.index('--slug') + 1]
    if 'search' in sys.argv:
        q = sys.argv[sys.argv.index('--q') + 1]
        return cmd_search(slug, [x.strip() for x in q.split('|') if x.strip()])
    if 'fetch' in sys.argv:
        ids = sys.argv[sys.argv.index('--id') + 1].split()
        return cmd_fetch(slug, ids)
    return 1


if __name__ == '__main__':
    sys.exit(main() or 0)
