"""Assertions for the video embed system.

This is not a per-article verifier. It checks the two things that make the
embeds defensible -- nothing loads before a click, and every video is credited
to a named channel with a working source link -- plus the poster geometry that
keeps the box from collapsing. A regression here is a privacy regression, so it
fails the build rather than warning.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import videos

fails = []
n = [0]


def ck(cond, label):
    n[0] += 1
    if not cond:
        fails.append(label)


VROOT = os.path.join(ROOT, 'content', 'videos')
videos.configure(VROOT, '/tmp/vtest-out')

records = {}
for f in sorted(os.listdir(VROOT)):
    if not f.endswith('.json'):
        continue
    slug = f[:-5]
    records[slug] = videos.find_video(slug)   # raises on a malformed file

ck(len(records) >= 5, 'at least five videos configured, got %d' % len(records))

# --- the record itself --------------------------------------------------
VID_RE = re.compile(r'^[A-Za-z0-9_-]{11}$')
for slug, r in records.items():
    ck(VID_RE.match(r['id']) is not None, '%s: video id shape %r' % (slug, r['id']))
    # The credit is the licence to embed. A record without a resolvable source
    # is someone else's work with no attribution.
    ck(r['channel'] and r['channel'] != 'YouTube',
       '%s: channel must be the actual publisher' % slug)
    ck(re.match(r'^https://www\.youtube\.com/', r['url']) is not None,
       '%s: source url' % slug)
    ck(r['id'] in r['url'], '%s: url must contain its own id' % slug)
    ck(bool(r.get('channel_url')), '%s: channel_url' % slug)
    ck(re.match(r'^\d{4}-\d{2}-\d{2}$', r.get('published') or '') is not None,
       '%s: published date' % slug)
    ck(re.match(r'^\d{4}-\d{2}-\d{2}$', r.get('checked') or '') is not None,
       '%s: checked date' % slug)
    ck(len(r['caption'].split()) >= 25, '%s: caption too thin' % slug)
    # A caption must describe, not claim we tested it.
    low = r['caption'].lower()
    for bad in ('we tested', 'we measured', 'our test', 'we found'):
        ck(bad not in low, '%s: caption claims our own testing: %r' % (slug, bad))
    poster = os.path.join(VROOT, slug, r['poster'])
    ck(os.path.exists(poster), '%s: poster exists' % slug)

# --- the rendered markup ------------------------------------------------
for slug, r in records.items():
    h = videos.video_html(slug, r, '../')
    # The whole compliance argument: the served HTML contains no frame and no
    # embed URL. If an <iframe src=...youtube...> is ever in the source, the
    # reader's browser contacts YouTube before they asked it to.
    ck('<iframe' not in h.lower(), '%s: no iframe may be in the served HTML' % slug)
    ck('youtube.com/embed' not in h, '%s: no embed URL in the served HTML' % slug)
    ck('youtube-nocookie.com/embed' not in h,
       '%s: nocookie URL belongs in the loader, not the markup' % slug)
    # It must be a button, not a link: before the click there is nowhere to go.
    ck('<button' in h and 'class="video-load"' in h, '%s: facade is a button' % slug)
    ck('data-video="%s"' % r['id'] in h, '%s: id carried on the figure' % slug)
    # Credit, visible without JS.
    ck(r['channel'].replace('&', '&amp;') in h, '%s: channel named in markup' % slug)
    ck(r['channel_url'] in h, '%s: channel linked in markup' % slug)
    ck(r['checked'] in h, '%s: read date shown' % slug)
    # Poster is served from this site, never from i.ytimg.com.
    ck('i.ytimg.com' not in h, '%s: poster must be self-hosted' % slug)
    ck('src="../video/%s/%s"' % (slug, r['poster']) in h,
       '%s: poster path' % slug)
    # 16:9 reserve, so the box does not collapse or shift on load.
    ck('width="1280" height="720"' in h, '%s: poster dimensions declared' % slug)
    ck('loading="lazy"' in h, '%s: poster lazy' % slug)
    # A no-JS reader still gets a route to the video.
    ck('<noscript>' in h, '%s: noscript fallback' % slug)
    ck(r['url'] in h, '%s: plain link present for no-JS' % slug)
    # Accessible name on the control.
    ck('aria-label="Play video:' in h, '%s: aria-label' % slug)

# --- the loader ---------------------------------------------------------
L = videos.LOADER
ck('youtube-nocookie.com/embed/' in L, 'loader uses youtube-nocookie')
ck("'https://www.youtube.com/embed/' +" not in L,
   'loader must not use the cookie-setting host')
ck('autoplay=1' in L, 'autoplay is in response to the click')
ck('rel=0' in L, 'rel=0')
ck('modestbranding=1' in L, 'modestbranding')
ck('addEventListener' in L and "'click'" in L, 'loader is click-driven')
ck('encodeURIComponent(id)' in L, 'id is url-encoded')
ck(L.count('<script>') == 1, 'one script block')
# The loader must not fetch or preconnect anything on load.
for bad in ('fetch(', 'XMLHttpRequest', 'preconnect', 'new Image'):
    ck(bad not in L, 'loader must do nothing on load: %r' % bad)

# only pages with a video pay for the loader
ck(videos.loader_html(False) == '', 'no loader when no video')
ck(videos.loader_html(True) == videos.LOADER, 'loader when video')

# --- English only -------------------------------------------------------
class FakeBody(str):
    pass


# Shaped like a real article body: an opening lede with no heading, then the
# section headings. A leading <h2> would add a split point these pages do not
# have and the placement assertion would be testing a shape that never occurs.
body = 'lede<h3 a></h3>one<h3 b></h3>two<h3 c></h3>three'
rec = list(records.values())[0]
ck(videos.inject_video(body, 'x', 'kr', '', rec) == body, 'KR gets no video')
ck(videos.inject_video(body, 'x', 'es', '', rec) == body, 'ES gets no video')
ck(videos.inject_video(body, 'x', 'en', '', None) == body, 'no record, no video')
out = videos.inject_video(body, 'x', 'en', '', rec)
ck('fig--video' in out, 'EN gets the video')
# It must land after the first section, not above the lede. "one" is the body
# of the first section, "two" of the second -- the video belongs between them.
ck(out.index('fig--video') > out.index('one'), 'video sits after the first section')
ck(out.index('fig--video') < out.index('two'), 'video sits before the second')
ck(out.count('<h3') == 3, 'no heading lost')

# --- the privacy policy must describe what actually happens -------------
pp = open(os.path.join(ROOT, 'content/legal/privacy-policy.md'),
          encoding='utf-8').read()
flat = re.sub(r'\s+', ' ', pp)
ck('embedded-videos' in pp, 'privacy policy anchors the video section')
ck('No video loads until you click' in flat or
   'Ningún vídeo se carga hasta que usted hace clic' in flat,
   'policy states the click-to-load behaviour')
ck('youtube-nocookie.com' in pp, 'policy names the nocookie host')
ck('does not set advertising cookies' in flat or
   'no instala cookies publicitarias' in flat,
   'policy states no ad cookie on playback')
# The old absolute claim -- that AdSense is the only third party -- would now
# be false, since a click reaches YouTube.
ck('Third parties that may set cookies through this site are Google (AdSense) and the advertising partners Google works with' in flat,
   'the AdSense sentence is scoped to cookies on load')
ck('Embedded videos' in pp and 'Vídeos incrustados' in pp,
   'both languages carry the section')

print('assertions checked: %d' % n[0])
print('videos configured: %d (%s)' % (len(records), ', '.join(sorted(records))))
if fails:
    print('FAILURES: %d' % len(fails))
    for f in fails:
        print('  FAIL', f)
    raise SystemExit(1)
print('0 failures')
