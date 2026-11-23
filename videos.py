#!/usr/bin/env python3
"""Video embeds for CarModReview.

A third-party video embed is the one element on this site that would let another
company set a cookie on a reader without the reader asking for it. YouTube's
standard iframe does exactly that: the moment the page loads, YouTube receives
the visitor's IP, the page URL and a request to set identifiers, before anyone
has clicked anything. On a site that also runs AdSense -- whose cookies already
require consent for EU/UK readers under the policy this site publishes -- that
is a second undeclared cookie source, and the privacy policy names only Google
AdSense as the third party that may set one.

So nothing here embeds on load. Every video is a "facade": a poster image served
from this site, a play button, and the title. The YouTube iframe is created by
JavaScript only after the reader clicks, and it is requested from
youtube-nocookie.com, which does not set advertising cookies on playback. Until
that click the page makes no request to YouTube at all, so there is no cookie to
disclose and nothing to consent to.

That is the compliant shape as well as the private one, but it is not a licence
to embed anything. Two rules hold:

  * The credit is not optional. A facade without a named channel and a link to
    the original is someone else's work presented as ours. video_html() refuses
    to render without one.
  * The caption says what the video shows and who made it. We do not claim to
    have tested, measured or verified what the video shows -- the article's own
    numbers come from the article's own sources.

Videos live in content/videos/<slug>.json, one file per article:

    {
      "id": "ji4OD31rBaI",              # YouTube video id, exact
      "title": "...",                   # as the channel publishes it
      "channel": "Ben Hardy",
      "channel_url": "https://www.youtube.com/@BenHardyCars",
      "url": "https://www.youtube.com/watch?v=ji4OD31rBaI",
      "published": "2023-03-02",
      "views": "556,504",              # as read, optional
      "checked": "2026-11-22",         # the date every field was read
      "poster": "01-ji4OD31rBaI.jpg",  # file in content/videos/<slug>/
      "caption": "..."                 # what it shows, in our words
    }

A malformed file is a build error, not a skipped video: a video that silently
disappears between drafts is worse than one that fails loudly.
"""
import html
import json
import os
import re

VIDEO_EXT = ('.jpg', '.jpeg', '.png', '.webp')
SOURCE_ROOT = None   # content/videos
OUT_ROOT = None      # docs/video


def configure(source_root, out_root):
    global SOURCE_ROOT, OUT_ROOT
    SOURCE_ROOT, OUT_ROOT = source_root, out_root


def _meta_path(slug):
    return os.path.join(SOURCE_ROOT, slug + '.json')


def find_video(slug):
    """The video record for this slug, or None. Raises on a malformed file."""
    if not SOURCE_ROOT:
        return None
    p = _meta_path(slug)
    if not os.path.exists(p):
        return None
    with open(p, encoding='utf-8') as f:
        rec = json.load(f)
    missing = [k for k in ('id', 'title', 'channel', 'url', 'poster', 'caption')
               if not rec.get(k)]
    if missing:
        raise ValueError('%s: missing %s' % (p, ', '.join(missing)))
    # A credit we cannot click is not a credit, and we will not name a channel
    # we cannot point at.
    if not (rec.get('channel_url') or rec.get('url')):
        raise ValueError('%s: video needs a channel_url or url to credit' % p)
    poster = os.path.join(SOURCE_ROOT, slug, rec['poster'])
    if not os.path.exists(poster):
        raise ValueError('%s: poster file is absent: %s' % (p, poster))
    return rec


def publish_poster(slug, rec):
    """Copy the poster into the built site at its full size.

    Deliberately not re-encoded through photos.py: that path caps height at
    620px and crops for portrait, which is right for a photograph in the body
    and wrong for a 16:9 video still that fills a box of its own.
    """
    if not (SOURCE_ROOT and OUT_ROOT):
        return None
    src = os.path.join(SOURCE_ROOT, slug, rec['poster'])
    dst_dir = os.path.join(OUT_ROOT, slug)
    os.makedirs(dst_dir, exist_ok=True)
    dst = os.path.join(dst_dir, rec['poster'])
    with open(src, 'rb') as fi, open(dst, 'wb') as fo:
        fo.write(fi.read())
    return rec['poster']


def _credit(rec, esc=html.escape):
    """The credit line: who made it, and a link to the original."""
    ch = esc(rec['channel'])
    href = rec.get('channel_url') or rec['url']
    bits = ['Video by <a href="%s" rel="noopener" target="_blank">%s</a>'
            % (esc(href), ch)]
    if rec.get('published'):
        bits.append('published %s' % esc(rec['published']))
    if rec.get('views'):
        bits.append('%s views at time of reading' % esc(rec['views']))
    if rec.get('checked'):
        bits.append('fields read %s' % esc(rec['checked']))
    return ', '.join(bits) + '.'


def video_html(slug, rec, rel):
    """A click-to-load facade. No request to YouTube is made until click.

    The whole poster is a <button>, not a link: before the click there is no
    destination to navigate to, and a link that does nothing is a worse
    affordance than a button that does. The iframe replaces it on activation.
    """
    poster = '%svideo/%s/%s' % (rel, slug, rec['poster'])
    vid = html.escape(rec['id'], quote=True)
    title = html.escape(rec['title'])
    label = 'Play video: %s' % title
    return f'''
<figure class="fig fig--video" data-video="{vid}">
  <div class="video-frame">
    <button class="video-load" type="button" aria-label="{html.escape(label, quote=True)}">
      <img src="{html.escape(poster)}" alt="{title}" width="1280" height="720" loading="lazy" decoding="async">
      <span class="video-play" aria-hidden="true"><svg viewBox="0 0 68 48" width="68" height="48"><path d="M66.52 7.74a8 8 0 00-5.6-5.66C56.06 1 34 1 34 1s-22.06 0-26.92.08a8 8 0 00-5.6 5.66A83.2 83.2 0 001 24a83.2 83.2 0 00.48 17.26 8 8 0 005.6 5.66C11.94 47 34 47 34 47s22.06 0 26.92-.08a8 8 0 005.6-5.66A83.2 83.2 0 0067 24a83.2 83.2 0 00-.48-16.26z" fill="#c4302b"/><path d="M27 34l18-10-18-10z" fill="#fff"/></svg></span>
      <span class="video-bar"><span class="video-title">{title}</span><span class="video-chan">{html.escape(rec['channel'])}</span></span>
    </button>
    <noscript><p class="video-noscript">This video needs JavaScript to load. It is at <a href="{html.escape(rec['url'])}" rel="noopener" target="_blank">{html.escape(rec['url'])}</a>.</p></noscript>
  </div>
  <figcaption><span class="fig-kicker">Video</span>{html.escape(rec['caption'])} {_credit(rec)}</figcaption>
</figure>
'''


def inject_video(body_html, slug, code, rel, rec):
    """Place the video after the first section, so it is not above the lede.

    Photos take the slot directly under the opening prose; a video is a much
    heavier thing to put there, and a reader who has not read a sentence yet is
    being asked to leave for YouTube. One section in is close enough to be
    useful and far enough not to interrupt.

    English only: the caption is written in English, the same reason
    photos.inject_photos() is English only.
    """
    if not rec or code != 'en':
        return body_html
    block = video_html(slug, rec, rel)
    # Same split points as photos.inject_photos(): guides use <h3> for
    # sections, reference pages use <h2>.
    parts = re.split(r'(?=<h[23][\s>])', body_html)
    if len(parts) < 3:
        return body_html + block
    # parts[0] is the lede, parts[1] the first section. Drop the video at the
    # end of that first section.
    return ''.join(parts[:2]) + block + ''.join(parts[2:])


# ────────────────────────────────────────────────────────────── the loader
# Inlined once per page rather than fetched: it is a dozen lines, and a page
# with an external script for this would pay a round trip to save nothing.
# It only runs on click, so a page with no video costs nothing.
LOADER = '''
<script>
(function () {
  var btns = document.querySelectorAll('.video-load');
  for (var i = 0; i < btns.length; i++) {
    btns[i].addEventListener('click', function () {
      var fig = this.closest('[data-video]');
      var id = fig.getAttribute('data-video');
      var frame = fig.querySelector('.video-frame');
      var title = this.getAttribute('aria-label') || 'Video';
      var iframe = document.createElement('iframe');
      // youtube-nocookie.com: no advertising cookie on playback. autoplay=1 is
      // in response to a click, which every browser allows.
      iframe.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) +
                   '?autoplay=1&rel=0&modestbranding=1';
      iframe.title = title;
      iframe.setAttribute('allow',
        'accelerometer; encrypted-media; gyroscope; picture-in-picture');
      iframe.setAttribute('allowfullscreen', '');
      iframe.setAttribute('referrerpolicy', 'strict-origin-when-cross-origin');
      iframe.className = 'video-iframe';
      frame.innerHTML = '';
      frame.appendChild(iframe);
    });
  }
})();
</script>
'''


def loader_html(has_video):
    return LOADER if has_video else ''
