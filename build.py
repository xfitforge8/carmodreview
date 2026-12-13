#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build.py — turn ~/carmodreview/content/*.md into a static site in ~/carmodreview/docs/.

No framework, no build step in CI. Run locally, commit the output.

Design contract (matches the existing hand-written pages):
  * English is the primary route at /<category>/<slug>.html
  * Every page: "What we could not verify"
    block before the footer, real publish dates only.
"""
import os
import re, json, html, shutil, datetime, sys, subprocess, hashlib, functools

import markdown
import yaml

ROOT = os.path.expanduser('~/carmodreview')
SRC = os.path.join(ROOT, 'content')
OUT = os.path.join(ROOT, 'docs')
PHOTO_ROOT = os.path.join(SRC, 'photos')
# Product shots are a separate tree from the body photos, because they are a
# different thing: one exact listing's own photograph, placed inside that
# listing's buy box, rather than a component illustration distributed through
# the prose. See product_photos.py.
PRODUCT_ROOT = os.path.join(SRC, 'products')
# One JSON record per article that embeds a third-party video, plus the poster
# still beside it. Separate from photos/ because a video is credited to a named
# channel and carries a source URL that a photograph does not.
VIDEO_ROOT = os.path.join(SRC, 'videos')
DOMAIN = 'https://carmodreview.com'

# What each generated static page is rendered FROM, so its sitemap <lastmod>
# can name the input that changed instead of the build clock.
#
# build.py is deliberately NOT listed even though it emits the markup. It is
# committed on nearly every working day, so including it would put all seven
# pages on the same recent date again -- the exact uniform-timestamp problem
# this is meant to fix. That leaves a page's lastmod understated when a commit
# changes its markup without touching its content, which is the lesser error
# and the same trade the article dates make: a stale date is a smaller lie than
# a fresh one that is false.
#
# A page missing from this map, or whose sources git cannot date, gets no
# <lastmod> at all rather than a guessed one. See _source_date().
STATIC_SOURCES = {
    'index.html': ['content/homepage.md'],
    'about.html': ['content/about-us.md'],
    'methodology.html': ['content/legacy/methodology.src.html'],
    'data.html': ['content/reviews'],
    # The archive is generated from the article frontmatter, so its honest
    # lastmod is the newest guide it lists -- build_sitemap overrides this below
    # rather than letting the article directory's commit date stand.
    'archive.html': [],
    'contact.html': ['content/site.json'],
    'legal/privacy-policy.html': ['content/legal/privacy-policy.md'],
    'legal/terms-of-service.html': ['content/legal/terms-of-service.md'],
}


@functools.lru_cache(maxsize=None)
def git_date(path):
    """Date of the last commit that touched this file, or None.

    The caller is content_date(); on its own this is the wrong number to publish
    as dateModified, because it counts any commit at all. Kept for that helper.
    Falls back to None when git is unavailable or the file is untracked, so a
    source tarball still builds.
    """
    try:
        out = subprocess.run(
            ['git', 'log', '-1', '--format=%ad', '--date=short', '--', path],
            cwd=ROOT, capture_output=True, text=True, timeout=10)
        stamp = out.stdout.strip()
        if out.returncode == 0 and re.fullmatch(r'\d{4}-\d{2}-\d{2}', stamp):
            return stamp
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def git_dates(paths):
    """One `git log` for the whole content tree: {path: last commit date}.

    A single pass instead of one subprocess per article. build.py asks for about
    ninety of these across the render loop, the sitemap and the hub pages.
    """
    try:
        out = subprocess.run(
            ['git', 'log', '--format=@%ad', '--date=short', '--name-only'],
            cwd=ROOT, capture_output=True, text=True, timeout=120)
        if out.returncode != 0:
            return {}
    except (OSError, subprocess.SubprocessError):
        return {}
    seen, stamp = {}, None
    for line in out.stdout.splitlines():
        if line.startswith('@'):
            stamp = line[1:]
            continue
        if not line.strip() or not stamp or line in seen:
            continue
        # git log walks newest first, so the first date a path appears under is
        # its most recent commit. Skip dated commits that only touch other
        # files, which is most of them.
        if line in paths:
            seen[line] = stamp
    return seen


def content_date(path, meta):
    """The date this article's CONTENT last changed -- the honest dateModified.

    Frontmatter last_updated: is the authority. It is the only value that knows
    whether a commit changed the article or merely touched the file.

    The commit date is deliberately NOT a floor here, though it looks like one.
    This file used a commit date until 2026-11-18, and it went wrong exactly the
    way a mechanical edit should be expected to: one commit removed a single
    disclosure line from all 41 articles for a reason that had nothing to do with
    their content, and every page on the site started claiming it had been
    revised that day. The byline read "Updated 2026-11-18" on guides where the
    only change was a deleted line -- false, on our own page, and invisible
    unless you go looking. A site whose whole argument is that its numbers are
    checkable cannot afford a date that is not.

    The failure this replaces was last_updated: drifting *stale* -- nine guides
    claiming May when they had been rewritten in November. That is a real
    problem, so it is still checked, but the answer is to say so at build time
    rather than to let git inflate the date on our behalf. See date_drift().
    """
    declared = str(meta.get('last_updated') or '').strip()
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}', declared):
        return declared
    # No usable frontmatter: fall back rather than publish nothing.
    return commit_dates().get(rel_key(path))


def date_drift(articles):
    """Articles whose file changed on a later day than last_updated: claims.

    Not an error -- a mechanical commit that touches the file without changing
    the article is legitimate and common, and it is the case this check exists
    to keep out of the published date. It is a nudge: if a commit DID revise the
    prose, last_updated: was not bumped and the date in the sitemap is now older
    than the work it describes. Only a human can tell the two apart, so the build
    prints the list and moves on.
    """
    out = []
    for a in articles:
        declared = str(a['meta'].get('last_updated') or '').strip()
        committed = commit_dates().get(rel_key(a['path']))
        if (re.fullmatch(r'\d{4}-\d{2}-\d{2}', declared) and committed
                and committed > declared):
            out.append((a['file'], declared, committed))
    return out


def rel_key(path):
    """Repo-relative path, because that is what `git log --name-only` prints.

    The article loader hands us an absolute path under ROOT. Without this the
    commit_dates() lookup misses every article and returns None, which makes the
    floor in content_date() silently do nothing -- a bug that looks exactly like
    working code, since a missing floor still produces a plausible date.
    """
    return os.path.relpath(path, ROOT).replace(os.sep, '/')


@functools.lru_cache(maxsize=1)
def commit_dates():
    """git_dates() over every markdown source, computed once per build."""
    paths = set()
    for d in (os.path.join(SRC, 'articles'), os.path.join(SRC, 'legal')):
        if not os.path.isdir(d):
            continue
        for name in os.listdir(d):
            if name.endswith('.md'):
                paths.add(f'content/{os.path.basename(d)}/{name}')
    return git_dates(paths)


def css_version():
    """Short content hash of style.css, appended to every stylesheet URL.

    The zone's Browser Cache TTL is 4 hours and applies to everything that is
    not HTML, so a plain /style.css is reused from each reader's disk cache for
    four hours after a deploy. That is exactly what happened on 4 November: the
    markup changed, the stylesheet did not reload, and the new .masthead-right
    and .share-icon rules never applied. Fingerprinting the URL makes every CSS
    change a URL the browser has never seen, so no cache -- browser or edge --
    can answer with the old bytes. Cloudflare and GitHub Pages both ignore the
    query string when resolving the file, so this costs nothing at the origin.
    """
    with open(os.path.join(ROOT, 'style.css'), 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()[:10]


def icon_version():
    """Short content hash of the icon set, appended to every icon URL.

    Same failure as the stylesheet, one layer more stubborn. The favicon was
    redrawn three times and the tab kept showing an old mark, because a plain
    /favicon.ico is cached for the zone's 4-hour TTL and browsers cache
    favicons harder still -- Chrome keeps them in a separate store that
    survives a hard reload, and only a URL it has never seen forces a refetch.
    Hashing all five files into one token means any redraw changes every icon
    URL at once, so no reader ever gets the new markup with the old icon.
    """
    h = hashlib.md5()
    for f in ('favicon.ico', 'favicon.svg', 'apple-touch-icon.png',
              'icon-192.png', 'icon-512.png'):
        p = os.path.join(ROOT, f)
        if os.path.exists(p):
            with open(p, 'rb') as fh:
                h.update(fh.read())
    return h.hexdigest()[:10]

import photos
from photos import (inject_photos, find_photos, photo_html, category_photo,
                    CATEGORY_SOURCE)
import product_photos
import vehicles
import hub_bodies
import videos

# ───────────────────────────────────────────────────── analytics (Cloudflare)
# Cloudflare Web Analytics: cookieless, collects no personal data, no consent
# banner needed.
#
# Deliberately not Google Analytics: GA4 sets cookies, which under CCPA (the
# site is in California) means a consent banner and a cookie policy rewrite.
# This site's whole pitch is being more credible than its competitors, and the
# least-invasive analytics is the consistent choice.
#
# The token is the site tag from the Web Analytics dashboard snippet for
# carmodreview.com. It identifies the site to Cloudflare; it is not a secret,
# which is why it is committed here rather than held in an env var.
#
# The snippet must be type="module", not defer: Cloudflare's own installation
# instructions use a module script, and the docs note that manual installs need
# it set by hand. A deferred classic script still loads, but the module type is
# what the dashboard tells you to ship, so ship that.
CF_BEACON_TOKEN = 'a46f49fdad9f46a49898c4c3899110a0'

CF_BEACON_SNIPPET = (
    '<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" '
    'data-cf-beacon=\'{{"token": "{token}"}}\'></script>'
)


# ─────────────────────────────────────────────────────────── AdSense
#
# The publisher ID is public -- it is the number that appears in every ad
# request and in ads.txt, and it identifies the account rather than
# authorising anything. Committed here for the same reason the Cloudflare
# token is: it is configuration, not a secret.
#
# This is the verification snippet only. It loads the AdSense library so
# Google can confirm the site and serve into it later. No <ins class=
# "adsbygoogle"> unit is emitted anywhere in this file, so no ad renders and
# no layout changes until an ad unit is deliberately added.
ADSENSE_CLIENT = 'ca-pub-5923752113598101'

ADSENSE_SNIPPET = (
    '<script async src="https://pagead2.googlesyndication.com/pagead/js/'
    'adsbygoogle.js?client={client}" crossorigin="anonymous"></script>'
)


def adsense_tag():
    """The AdSense verification snippet, or '' when no client is configured."""
    if not ADSENSE_CLIENT:
        return ''
    return ADSENSE_SNIPPET.format(client=ADSENSE_CLIENT)


def analytics_tag():
    """The head scripts every page carries: analytics, then AdSense.

    Both go through here rather than being concatenated at the call site so
    that a page is never covered by one and missed by the other. The empty
    case still returns '' so a build with neither configured emits no stray
    blank line in <head>.
    """
    tags = []
    if CF_BEACON_TOKEN:
        tags.append(CF_BEACON_SNIPPET.format(token=CF_BEACON_TOKEN))
    if ADSENSE_CLIENT:
        tags.append(ADSENSE_SNIPPET.format(client=ADSENSE_CLIENT))
    return '\n'.join(tags)


# ──────────────────────────────────────────────────────── contact address
# Read from site.json so there is one place to change it. It used to be written
# literally into three content files plus two contact blocks in this file, which
# is how the site ended up publishing three different domain addresses -- none
# of which existed. Gmail is the honest choice until a real mailbox exists; the
# privacy policy promises a 30-day response, so the address behind it has to be
# one somebody reads.
def _site_config():
    try:
        with open(os.path.join(SRC, 'site.json'), encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


CONTACT_EMAIL = _site_config().get('contact_email') or 'contact@carmodreview.com'


def stamp_email(html_text, email=None):
    """Rewrite the contact placeholder in authored markdown.

    Content files carry {email} rather than a literal address, so changing the
    mailbox is a one-line edit to site.json and a rebuild, not a hunt through
    three legal documents.
    """
    return html_text.replace('{email}', email or CONTACT_EMAIL)


def inject_analytics(html_text):
    """Add the beacon to a hand-written page that does not go through PAGE.

    The legacy pages are copied forward verbatim, and search.html is a raw
    string, so neither picks up render_page's insertion. Walking them is the
    only way to keep analytics coverage complete -- a page without the beacon
    is invisible in the dashboard, and the gap would not be obvious.
    """
    tag = analytics_tag()
    if not tag or '</head>' not in html_text:
        return html_text
    return html_text.replace('</head>', tag + '\n</head>', 1)


# ─────────────────────────────────────────────────── affiliate configuration
#
# Programs live in content/affiliate.json, not in this file. The site has to be
# able to carry several at once -- RealTruck and Summit Racing both run on
# Impact, Amazon runs its own network, eBay runs a third -- and each builds a
# tracking link a different way. Hardcoding one host here made every other
# program impossible to switch on.
#
# The file ships with every program disabled and empty IDs. Nothing is tagged,
# no disclosure claims a relationship, and the build stays byte-identical until
# an ID is actually pasted in. That is deliberate: rel="sponsored" on a link to
# a merchant that has not approved you is a false statement to Google and to
# the reader, so the default state must be "no relationship".
#
# See content/affiliate.json for the per-network link rules and what to paste
# where. See affiliate-setup.md for the walk-through.
AFFILIATE_CONFIG_PATH = os.path.join(SRC, 'affiliate.json')


def _load_affiliate_config():
    """Programs from content/affiliate.json, or an empty list if absent.

    A missing or malformed file is not fatal: the site simply has no affiliate
    relationships, which is exactly the state it shipped in for its first
    months. Failing the build here would make the file's absence a deploy
    blocker for a site that never had affiliates in the first place.
    """
    try:
        with open(AFFILIATE_CONFIG_PATH, encoding='utf-8') as f:
            data = json.load(f)
        return data.get('programs') or []
    except (OSError, ValueError):
        return []


PROGRAMS = _load_affiliate_config()


def _enabled_programs():
    """Programs with both an enabled flag and a non-empty ID.

    Both conditions matter. 'enabled' alone lets a half-filled row through and
    produces links tagged with an empty string; a non-empty ID alone would let
    a program the site is not actually in start tagging links.
    """
    return [p for p in PROGRAMS if p.get('enabled') and str(p.get('id', '')).strip()]


def active_hosts():
    """Every hostname that belongs to a live affiliate program."""
    return [p['host'].lower() for p in _enabled_programs() if p.get('host')]


def program_for_url(url):
    """The enabled program whose host matches this URL, or None.

    A template-wrapped URL already points at the network's own host (eBay's
    rover hosts), so it must be recognised as already tagged. Without the
    template_host check a second pass would match 'ebay.com' inside the
    encoded destination and wrap the wrapper again, nesting one rover link
    inside another until the destination is unreadable.
    """
    lowered = url.lower()
    for p in _enabled_programs():
        tpl_host = (p.get('template_host') or '').lower()
        if tpl_host and tpl_host in lowered:
            return p
        host = (p.get('host') or '').lower()
        if host and host in lowered:
            return p
    return None


# Legacy single-program names, kept so the rest of this file and any content
# that refers to them keeps working. AFFILIATE_HOST is what the disclosure
# logic keys off: any merchant the site links to commercially.
AFFILIATE_HOST = 'americantrucks.com'

CATEGORIES = {
    'Suspension':      ('suspension',      'Suspension',      '서스펜션',      'Suspensión'),
    'Wheels & Tires':  ('wheels-tires',    'Wheels & Tires',  '휠 & 타이어',   'Llantas y neumáticos'),
    'Engine':          ('engine',          'Engine & Intake', '엔진 & 인테이크', 'Motor y admisión'),
    'Exhaust':         ('exhaust',         'Exhaust',         '배기',          'Escape'),
    'Brakes':          ('brakes',          'Brakes',          '브레이크',      'Frenos'),
    # Bed coverage was the site's largest gap: the truck catalog's highest-volume
    # accessory category had no article at all, so every bed-cover search landed
    # nowhere. HUBLESS is unchanged -- this gets a real hub because there is an
    # article to fill it.
    'Tonneau & Bed':   ('tonneau',          'Tonneau & Bed',   '토노 & 베드',   'Cubiertas y caja'),
    # Windows, locks, lighting and 12V are the most-asked questions on every
    # truck forum and the site had nowhere to file them, so they were being
    # forced into Engine. A distinct hub is honest about what the guides cover.
    'Electrical':      ('electrical',       'Electrical',      '전장',          'Eléctrico'),
    'Tuning':          ('tuning',          'Tuning',          '튜닝',          'Reprogramación'),
    # Pinion angle, regear ratios and U-joints are drivetrain parts, not engine
    # parts, and labelling them "Engine & Intake" was simply wrong. They are
    # deliberately filed under the 'engine' slug anyway: those three guides are
    # already published at /engine/<slug>.html, and moving a live URL to give a
    # three-article topic its own directory would cost three redirects to buy
    # nothing a reader can see. So the LABEL is honest and the URL stays put.
    # build_category_pages() and build_vehicle_pages() both merge by slug, so
    # this shares the Engine hub rather than creating a second one that
    # overwrites it -- which is exactly what happened while it was missing from
    # this table entirely.
    'Drivetrain':      ('engine',          'Drivetrain',      '구동계',        'Transmisión'),
    # Towing had no entry here at all, so CATEGORIES.get() fell through to its
    # 'engine' default: three guides were published at /engine/, labelled
    # "Towing" in their own kicker and listed under an "Engine & Intake" hub.
    # That is the same label-versus-URL mismatch the Drivetrain note above
    # accepts only because moving those URLs would cost redirects and buy
    # nothing. Here it buys something: the two older towing guides were
    # published at /engine/ and indexed there, so both get a stub (REDIRECTS,
    # below) and the topic stops being filed under an engine hub.
    'Towing':          ('towing',          'Towing',          '견인',          'Remolque'),
}

# English only. The site published machine-translated Korean and Spanish
# tracks alongside every guide, and the translations read badly enough that
# they were worse than no translation at all -- a reader who lands on one
# judges the English guide by it. The UI tables below still carry their kr/es
# strings because the retired pages still need them: see RETIRED_LANGS.
LANGS = [('en', 'EN', '')]

# Language prefixes that are no longer built. Every URL under these prefixes has
# been public and indexed, so each one gets a redirect stub to its English
# counterpart rather than a 404. Generated from what the previous build actually
# wrote, not from a hand-kept list, so nothing is retired and then forgotten.
RETIRED_LANGS = [('kr', '/kr'), ('es', '/es')]

# Categories with no hub page of their own; their nav entry points at the article
# that covers them, so no page ever links to a URL that does not exist.
#
# Tuning used to sit here, and that was a bug rather than a design: 'tuning' is
# also a key in CATEGORIES, so build_category_pages still wrote /tuning/ and the
# sitemap still listed it, while every nav link pointed at the Engine article
# instead. The result was a hub in the sitemap with zero inbound internal links
# -- a page no crawler could reach except through the sitemap, which is the
# classic way to end up "Discovered - currently not indexed".
#
# It also did quiet damage to the homepage. index_list_html re-files the HUBLESS
# target under the hubless slug, overwriting by_cat['tuning'] with that one
# Engine guide and dropping the six real Tuning articles off the index. Removing
# the entry fixes the hub, the nav and the homepage in one go.
#
# Two pages that predate this generator and are carried across by
# build_legacy_pages: the hand-written F-150 5.0L intake guide and the
# cold-air-intakes hub above it. They are not articles, so nothing here parses
# them, which means nothing here lists them either -- and until this list
# existed they were reachable only from the sitemap.
#
# That was a regression introduced by moving the full guide list off the
# homepage. The old homepage appended these two under its Engine heading; the
# card rewrite dropped that block and a comment claimed they were "reached from
# the Engine hub and the archive". Neither was true: /archive.html builds from
# index_entries, which holds parsed articles only, and /engine/ lists the parsed
# Engine articles only. So both legacy URLs went to zero inbound internal links
# while staying in the sitemap and staying indexable -- the exact shape of
# "Discovered - currently not indexed" this file warns about elsewhere.
#
# Filed on the Engine hub, which is the section they belong to and the page a
# reader looking for intake material already opens.
LEGACY_LINKS = {
    'engine': [
        ('cold-air-intakes/index.html', 'All cold air intake guides',
         'Intake hub &middot; fitment, price and CARB status'),
        ('cold-air-intakes/best-cold-air-intake-f150-50l.html',
         'Best cold air intake for a 5.0L F-150',
         'F-150 5.0L buying guide'),
    ],
}

# The same carried-forward pages, filed again on the vehicle page they are about.
#
# LEGACY_LINKS above fixes a link-graph hole: a hand-written page that no build
# step knows about gets zero inbound internal links. Filing it on the Engine hub
# fixes that for a reader browsing by part. It does not fix it for a reader
# browsing by vehicle -- someone on /truck/ looking for intake material for their
# F-150 will not guess that intake guides are indexed under Engine, so the page
# that matches their truck never shows them the guide that matches their truck.
#
# Keyed by vehicle slug, then by the category section on that page the row
# belongs in. The category name has to match a key of CATEGORIES, or the row
# lands in its own section at the end of the page.
#
# These rows are counted in the page's guide total and its meta description --
# see build_vehicle_pages -- so a page never lists more guides than it claims.
VEHICLE_LEGACY_LINKS = {
    'truck': [
        ('Engine',
         'cold-air-intakes/best-cold-air-intake-f150-50l.html',
         'Best cold air intake for a 5.0L F-150',
         'F-150 5.0L buying guide'),
    ],
}

# Kept as a mapping because the pattern is still right for a category that has
# guides but has not earned a hub yet: add it back the day that is true.
HUBLESS = {}


def veh_count(slug, buckets):
    """How many guides a vehicle page actually lists.

    A vehicle page lists its parsed articles plus its carried-forward rows from
    VEHICLE_LEGACY_LINKS, so every place that prints that number has to agree --
    the page's own dek, its meta description, the "Other vehicle types" list on
    the sibling pages, and the homepage's By-vehicle block. Four independent
    len() calls drifting apart is how a site ends up claiming 100 guides in one
    place and 101 in another about the same page.

    Gating is not this function's job: a type only earns a page once
    vehicles.live() clears MIN_PAGES, and a carried-forward row must not be able
    to promote a hidden type. This only counts what a live page will show.
    """
    return len(buckets.get(slug, ())) + len(VEHICLE_LEGACY_LINKS.get(slug, ()))

# Every published guide's slug mapped to its built path, filled in by build()
# before any page is rendered, so prose can link to a specific article with
# `article:<slug>`.
#
# Without it, prose had no way to link to a particular guide: resolve_links only
# understood `cat:<hub>` and `page:<static>`, so an author wanting to point at one
# article either wrote a category link instead (imprecise) or a bare relative
# path. A bare relative path is the trap this exists to close -- articles are
# built one directory deep, so `tonneau-cover-mpg-test.html` is correct from
# /tonneau/ and a 404 from /engine/, and nothing in the pipeline would say so.
# Resolved here, relative to whatever page is being rendered, once.
#
# Populated from parsed articles only, so a link to a draft does not resolve --
# which is right, since the draft has no page to land on.
ARTICLE_PATH = {}


# Vehicle types that have earned a page this build, as {slug: guide count},
# filled in by build() before any page is rendered. The sidebar and the homepage
# both read it, and both are built for every page, so it has to be a module-level
# value rather than a local -- otherwise each would have to be told which vehicle
# pages exist, and the one place that knows is the build loop. Empty until then,
# which is why a page rendered before the assignment silently loses its
# "By vehicle" block rather than crashing.
VEHICLE_LIVE = {}

# An intro paragraph for each category hub.
#
# Every hub under about 160 words is a heading and a list of links: nothing on
# the page says what the category covers, so it has nothing to rank for beyond
# the three words in its title. These are written from what the guides in each
# category actually say -- no new claims, no keyword stuffing, no sentence that
# could be generated from the category name alone. A category with one guide
# gets an intro that names that guide's real subject, because that is the
# search the page can plausibly answer.
HUB_INTRO = {
    'engine': (
        'Intakes, tuning and the things that go wrong after both. These guides '
        'cover what a cold air intake does and does not change, why the MAF '
        'sensor is the part that actually fails, how flash and piggyback tuning '
        'differ, and what owners report when a part does not fit. Prices are '
        'the ones we checked, with the date we checked them.'),
    'suspension': (
        'Leveling kits and suspension upgrades, and what each one costs you in '
        'ride, geometry and parts wear. A leveling kit is the cheapest way to '
        'change how a truck sits and the easiest way to wear out a ball joint; '
        'these guides explain the trade before you buy rather than after.'),
    'wheels-tires': (
        'Wheel offset, tire load range and the numbers that decide whether a '
        'set actually fits. Load range E is the spec most often bought by '
        'mistake on a truck that never tows, and offset is the spec most often '
        'guessed. Both are covered here with the figures named.'),
    'exhaust': (
        'Cat-back against axle-back, where drone comes from, and what the law '
        'requires where you live. Exhaust is the upgrade with the widest gap '
        'between the marketing and the measurement, which is why this guide '
        'starts with the mechanisms rather than the sound clips.'),
    'brakes': (
        'Pads and rotors: what an upgrade actually changes, how bedding works, '
        'and which pads trade dust for bite. Brakes are the one system where '
        'the cheap option is not automatically the wrong one, and this guide '
        'explains where the money does and does not buy stopping power.'),
    'tonneau': (
        'Tonneau covers from roughly $190 to $1,500, compared by the job they '
        'do rather than the name on the box. Roll-up, tri-fold and retractable '
        'covers protect different things, and the cheapest one is the right '
        'answer more often than the category admits.'),
    'electrical': (
        'The small electrical behaviour nobody documents: why one window has '
        'auto-up and the others do not, what the reset procedure really does, '
        'and what it takes to add the function to the remaining doors.'),
    'tuning': (
        'Boost and timing live in the calibration, not in the parts bolted to '
        'the engine, which is why two cars with the same bolt-ons can make '
        'different power. These guides cover what a flash or piggyback tune '
        'actually changes, the order to buy parts so the calibration matches '
        'them, and which programmers publish a CARB EO number you can hand '
        'to a smog inspector.'),
}


def hub_intro(catslug, n_articles):
    """The standfirst on a category hub, or '' when none is written."""
    txt = HUB_INTRO.get(catslug)
    if not txt:
        return ''
    return f'  <p class="dek">{html.escape(txt)}</p>\n'


# <title> and meta description per hub. Without this every hub shipped as
# "Exhaust | Car Mod Review" with a description that was the category name
# dropped into one shared sentence -- four words of unique text on a page whose
# only job is to rank for the category. Each pair below names the questions the
# guides under it actually answer, so the hub competes for the category term
# instead of the boilerplate.
#
# Kept under 60 chars for the title and 160 for the description: the title is
# used verbatim (no site-name suffix appended, so the budget is the whole tag),
# and a description past 160 is truncated in the result with an ellipsis.
HUB_META = {
    'engine': (
        'Cold Air Intakes and ECU Tuning: What They Change',
        'Cold air intake and tuning guides: what each part changes, why the MAF '
        'sensor fails, CARB legality in California, and what owners report after '
        'install.'),
    'suspension': (
        'Leveling Kits and Lift Kits: Spacers vs Control Arms',
        'Leveling and lift kit guides: what each changes in ride and geometry, '
        'why ball joints wear out early, and how two kits at the same height '
        'still differ.'),
    'wheels-tires': (
        'Wheel Offset and Tire Load Range: What Actually Fits',
        'Wheel and tire guides: how offset decides fitment, why load range E is '
        'bought by mistake, and which specs to check before you order a set.'),
    'exhaust': (
        'Cat-Back vs Axle-Back Exhaust: Sound, Drone and the Law',
        'Exhaust guides: cat-back against axle-back, where highway drone comes '
        'from, what muffler and resonator changes do, and what the noise law '
        'requires.'),
    'brakes': (
        'Brake Pads and Rotors: Compounds, Bedding and Bite',
        'Brake guides: what each pad compound changes, which rotor type to pick, '
        'and how to bed new pads so they bite. Priced from listings we checked.'),
    'tonneau': (
        'Tonneau Covers: Roll-Up, Folding, Hinged, Retractable',
        'Tonneau cover guides compared by the job they do: roll-up, folding, '
        'hinged and retractable, with the prices and review counts we read on '
        'the live listings.'),
    'electrical': (
        'Auto-Up Windows and GM Infotainment: What Actually Works',
        'Electrical guides: why only one window has auto-up, what the reset '
        'procedure does, and what it takes to add the function to the other '
        'doors.'),
    'cold-air-intakes': (
        'Cold Air Intakes: Fitment, Sound and CARB Legality',
        'Cold air intake guides by engine and by state: fitment, what the intake '
        'actually changes, and whether a given part is CARB-legal in California.'),
    'tuning': (
        'ECU Tuning: Boost, Timing and the CARB Question',
        'Tuning guides: what a flash or piggyback actually changes, which truck '
        'programmers carry a CARB EO number, and the order to buy bolt-ons in.'),
}


def hub_title_desc(catslug, name):
    """Title and description for a category hub, with a safe fallback."""
    if catslug in HUB_META:
        return HUB_META[catslug]
    return (f'{name} Guides',
            f'{name} guides built from published specifications: fitment, sizing '
            'and what the numbers actually mean.')



UI = {
    'en': dict(all_posts='All posts', how='How we pick', home='Home',
               archive='All guides',
               published='Published', updated='Updated', minread='min read', verified='What we could not verify',
               nav_cats='Categories', on='on',
               key_label='The short answer', fun_label='The detail worth repeating',
               search='Search', search_label='Search guides', by='By', contact='Contact', about='About', privacy='Privacy',
               terms='Terms',
               foot_tag=('car parts coverage that states its sources and says when it '
                         "doesn't know.")),
    'kr': dict(all_posts='모든 글', how='선정 기준', home='홈',
               archive='모든 가이드',
               published='발행일', updated='수정', minread='분 소요', verified='확인하지 못한 것',
               nav_cats='카테고리', on='',
               key_label='한 줄 답', fun_label='기억할 만한 디테일',
               search='검색', search_label='가이드 검색', by='글쓴이', contact='문의', about='소개', privacy='개인정보처리방침',
               terms='이용약관',
               foot_tag='출처를 밝히고, 모르는 것은 모른다고 말하는 자동차 부품 정보.'),
    'es': dict(all_posts='Todas las guías', how='Cómo elegimos', home='Inicio',
               archive='Todas las guías',
               published='Publicado', updated='Actualizado', minread='min de lectura', verified='Lo que no pudimos verificar',
               nav_cats='Categorías', on='',
               key_label='La respuesta corta', fun_label='El detalle que vale repetir',
               search='Buscar', search_label='Buscar guías', by='Por', contact='Contacto', about='Sobre nosotros',
               privacy='Privacidad', terms='Términos',
               foot_tag=('información de piezas de auto que cita sus fuentes y dice '
                         'cuándo no lo sabe.')),
}

SITE_URLS = {'en': '', 'kr': '/kr', 'es': '/es'}
HTML_LANG = {'en': 'en', 'kr': 'ko', 'es': 'es'}
OG_LOCALE = {'en': 'en_US', 'kr': 'ko_KR', 'es': 'es_ES'}


# ─────────────────────────────────────────────────────────────── helpers
def slugify(s):
    s = re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
    return s


def read_doc(path):
    raw = open(path, encoding='utf-8').read()
    meta, body = {}, raw
    m = re.match(r'^---\n(.*?)\n---\n', raw, re.S)
    if m:
        meta = yaml.safe_load(m.group(1)) or {}
        body = raw[m.end():]
    return meta, body


def split_langs(body):
    """Split on top-level '## EN' / '## KR — 한국어' / '## ES' headings.

    Returns {lang: markdown}, plus any trailing section with no lang marker
    under key '_after' so we don't silently drop content.
    """
    pattern = re.compile(r'^##[ \t]+(EN|KR|ES)\b[^\n]*$', re.M)
    marks = list(pattern.finditer(body))
    if not marks:
        return {'en': body}, ''
    out, trailing = {}, ''
    for i, mk in enumerate(marks):
        lang = mk.group(1).lower()
        start = mk.end()
        end = marks[i + 1].start() if i + 1 < len(marks) else len(body)
        out[lang] = body[start:end]

    # A shared H1 that sits above the first language marker is the page title
    # for every language; about-us.md is written that way. So is everything
    # else in the preamble -- the privacy policy, affiliate disclosure and
    # terms each carry a "Last updated" line up there, and the privacy policy
    # tells the reader to look at the top of the page for it. Keeping only the
    # H1 silently threw that date away, so the page promised a date it never
    # showed.
    preamble = body[:marks[0].start()]
    h1 = re.search(r'^#[ \t]+[^\n]+', preamble, re.M)
    # Everything that is not the H1: the date line, and the horizontal rule
    # that separates the title block from the body. The rule is dropped rather
    # than carried onto every language section.
    rest = (preamble[:h1.start()] + preamble[h1.end():]) if h1 else preamble
    rest = re.sub(r'^[ \t]*-{3,}[ \t]*$', '', rest, flags=re.M).strip()
    lead = '\n\n'.join(x for x in ((h1.group(0) if h1 else ''), rest) if x)
    if lead:
        for lang, sec in out.items():
            own_h1 = re.search(r'^#[ \t]+[^\n]+', sec, re.M)
            if not own_h1:
                out[lang] = lead + '\n\n' + sec.lstrip('\n')
            elif rest:
                # The section has its own title, so the H1 is redundant but the
                # date is not. Put it straight after their heading.
                out[lang] = (sec[:own_h1.end()] + '\n\n' + rest
                             + '\n' + sec[own_h1.end():].lstrip('\n'))

    # A trailing non-language H2 (e.g. "## Vehicle of Record") is written in
    # English and belongs on the English page, not glued onto the last
    # language block, which may be Korean or Spanish.
    last = marks[-1].group(1).lower()
    sec = out.get(last, '')
    m = re.search(r'^##[ \t]+(?!(?:EN|KR|ES)\b)[^\n]*$', sec, re.M)
    if m:
        tail = sec[m.start():]
        out[last] = sec[:m.start()].rstrip()
        out['en'] = (out.get('en', '').rstrip() + '\n\n' + tail).strip()
    return out, trailing


def clean_md(text):
    """Drop editor notes and normalise whitespace.

    An editor note is a blockquote and may wrap across several '> ' lines.
    The previous pattern consumed only the first line, so a wrapped note left
    its continuation behind as an orphan blockquote -- which then rendered
    live. Swallow every '> ' continuation plus the blank line after it.
    """
    text = re.sub(r'^> \*\*Editor.s note[^\n]*(?:\n> [^\n]*)*\n?', '',
                  text, flags=re.M)
    # The note sat under a '---' rule; with the note gone the rule dangles at
    # the end of the page and renders as a stray horizontal line.
    text = re.sub(r'(?:\n\s*---\s*)+$', '', text.rstrip())
    return text.strip()


def extract_preamble(md_text):
    """Everything before the first '###' becomes the dek."""
    parts = re.split(r'^###', md_text, maxsplit=1, flags=re.M)
    return parts[0].strip()


def extract_unverified(md_text):
    """Pull a 'what we could not verify' section if the author wrote one."""
    m = re.search(r'^#{2,3}\s*(?:What we could not verify|What we didn.t verify|'
                  r'확인하지 못한 것|Lo que no pudimos verificar)\s*\n(.*?)(?=\n#{2,3}\s|\Z)',
                  md_text, re.M | re.S | re.I)
    return m.group(1).strip() if m else None


def resolve_links(html_text, rel=''):
    """Rewrite internal placeholder links written in markdown.

    `cat:<slug>`     -> the category hub for the current language
    `page:<path>`    -> a static page (legal, about, contact, methodology)
    `article:<slug>` -> one specific guide, in whatever directory it was built

    A category with no hub of its own is redirected to the article that covers
    it, so we never emit a link to a page that does not exist. A few pages are
    emitted under a different filename than the content file (about-us.md becomes
    about.html), so those are mapped explicitly.

    `article:` exists because guides cross-reference each other constantly and
    the target is one directory deep. A bare relative path only happens to work
    when source and target share a category, and nothing in the pipeline fails
    when they do not -- the link just goes to a 404 on a published page. An
    unknown slug is left as written rather than rewritten to a guess, so a typo
    shows up as itself when the link checker runs instead of being papered over.
    """
    page_alias = {'about-us': 'about'}

    def cat_sub(m):
        slug = m.group(1)
        if slug in HUBLESS:
            return f'href="{rel}{HUBLESS[slug]}"'
        return f'href="{rel}{slug}/"'

    def page_sub(m):
        path = m.group(1)
        return f'href="{rel}{page_alias.get(path, path)}.html"'

    def art_sub(m):
        slug = m.group(1).strip('/')
        if slug in ARTICLE_PATH:
            return f'href="{rel}{ARTICLE_PATH[slug]}"'
        return m.group(0)

    html_text = re.sub(r'href="cat:([a-z0-9-]+)"', cat_sub, html_text)
    html_text = re.sub(r'href="page:([a-z0-9/.-]+)"', page_sub, html_text)
    html_text = re.sub(r'href="article:([a-z0-9/.-]+)"', art_sub, html_text)
    return html_text


def md2html(text, rel=''):
    # Python-Markdown accepts '#word' and '#1 word' at the start of a line as headings,
    # where CommonMark requires the space and treats them as text. Prose that begins a
    # line with a part number therefore renders as a stray <h1> -- article 23 had
    # '#1 main bearing ...' come out as a second page heading. Escape the hash on any
    # line-initial run that a real heading cannot use (i.e. not followed by a space).
    text = re.sub(r'^(#{1,6})(?=[^\s#])', r'\\\1', text, flags=re.M)
    out = markdown.markdown(
        text,
        extensions=['extra', 'sane_lists', 'smarty'],
        output_format='html5',
    )
    out = resolve_links(out, rel)
    # Articles write their product cards as literal HTML inside the markdown,
    # so those anchors never pass through action() and would otherwise go out
    # untagged even with a live program configured -- the site would look
    # correctly set up while every click earned nothing. Tag here, at the one
    # point every markdown body goes through.
    return tag_affiliate_links(out, rel)


# ───────────────────────────────────────────────── affiliate link handling
# One place decides whether a commercial link carries an affiliate tag, and
# what rel attributes it gets. There are two distinct states and the site was
# previously conflating them:
#
#   AFFILIATE_ID empty   -> we have no affiliate relationship. Links to a
#                           retailer are ordinary outbound links. rel="nofollow"
#                           is correct; rel="sponsored" would be a lie, since
#                           "sponsored" means someone paid for the placement.
#                           The FTC-affiliate / Google-sponsored claim is false
#                           in this state, so we must not emit it.
#
#   a program is enabled -> a real relationship exists. Every link to that
#                           program's host is tagged, carries
#                           rel="sponsored nofollow noopener", and the page must
#                           display a disclosure (enforced by
#                           assert_disclosure(), which fails the build).
#
# With the token filled in, tags appear on the next build with no content edits.


def _affiliate_programs():
    """Programs the site actually participates in, from site.json.

    Kept in the data file rather than hardcoded here so the disclosure page
    cannot claim a relationship the site does not have. Empty list -> the
    disclosure renders an honest "we have no affiliate relationships yet".
    """
    try:
        with open(os.path.join(SRC, 'site.json'), encoding='utf-8') as f:
            return json.load(f).get('affiliate_programs') or []
    except (OSError, ValueError):
        return []


def affiliate_active():
    """True when at least one program is switched on and has a real ID."""
    return bool(_enabled_programs())


def affiliate_url(url):
    """Apply this URL's program tracking, if the site is in that program.

    Each network builds links differently, so the rule comes from the program's
    own 'link_format' in affiliate.json rather than from a guess here. Guessing
    wrong does not fail loudly -- it silently produces untracked links, which
    means every sale earns nothing while the site looks correctly configured.
    """
    program = program_for_url(url)
    if program is None:
        return url

    fmt = program.get('link_format') or 'query_param'
    pid = str(program['id']).strip()

    if fmt == 'query_param':
        # Impact and most in-house programs: append ?param=id, joining with &
        # when the product URL already carries query parameters.
        param = program.get('param') or 'utm_source'
        if f'{param}=' in url:
            return url
        sep = '&' if '?' in url else '?'
        return f'{url}{sep}{param}={pid}'

    if fmt == 'path_segment':
        # Amazon Associates: the tag goes in the path as /dp/ASIN/ref=<tag>.
        # Product URLs on this site are Amazon-format already, so insert the
        # tag before any query string rather than after it.
        tag = program.get('param') or 'tag'
        head, _, query = url.partition('?')
        head = head.rstrip('/')
        if f'{tag}=' in url:
            return url
        out = f'{head}/{tag}={pid}'
        return f'{out}?{query}' if query else out

    if fmt == 'template':
        # Programs that hand you a wrapper URL (eBay's rover links). 'template'
        # holds it with {url} and {id} substituted, and the destination is
        # percent-encoded so its own query string cannot break the wrapper.
        from urllib.parse import quote
        tpl = program.get('template') or ''
        if not tpl:
            # A template program with no template would otherwise emit an
            # empty href. Leave the plain destination instead of a dead link.
            return url
        # Already wrapped: returning the input unchanged keeps repeated builds
        # from nesting rover links inside each other.
        tpl_host = (program.get('template_host') or '').lower()
        if tpl_host and tpl_host in url.lower():
            return url
        return tpl.replace('{url}', quote(url, safe='')).replace('{id}', pid)

    return url


def affiliate_rel(url):
    """rel attributes for an outbound link, depending on whether it is one.

    'sponsored' is decided per host, not globally. If RealTruck approves the
    site but AmericanTrucks has not, an AmericanTrucks link is still an
    ordinary commercial outlink: rel="nofollow", never rel="sponsored".
    Claiming a paid relationship with a merchant that has no agreement is a
    false statement to Google, and it is the kind of error that survives
    review because the page looks correctly marked up.
    """
    if not url_links_to_merchant(url):
        return 'rel="noopener" target="_blank"'
    if program_for_url(url) is not None:
        return 'rel="sponsored nofollow noopener" target="_blank"'
    return 'rel="nofollow noopener" target="_blank"'


def merchant_hosts():
    """Every host the site links to commercially, live program or not.

    The disclosure is owed whenever a page links to a merchant at all -- a
    page full of AmericanTrucks links needs one whether or not that program
    has approved the site yet.
    """
    hosts = set(active_hosts())
    hosts.add(AFFILIATE_HOST.lower())
    for p in PROGRAMS:
        if p.get('host'):
            hosts.add(p['host'].lower())
    return hosts


def url_links_to_merchant(url):
    lowered = url.lower()
    return any(h in lowered for h in merchant_hosts())


def action(url):
    """Render an inline markdown link or a bracketed CTA as an anchor."""
    if not url.startswith('http'):
        return url, ''
    return affiliate_url(url), affiliate_rel(url)


def tag_affiliate_links(html_text, url_prefix):
    """Rewrite the hand-written buy links in a carried-forward page.

    These pages predate the generator and carry their cards as literal HTML, so
    they never pass through action(). Returning the text unchanged when no tag
    is configured keeps the build byte-identical until a relationship is real.
    """
    if not affiliate_active():
        return html_text

    def sub(m):
        open_q, url = m.group(1), m.group(2)
        if not url_links_to_merchant(url):
            return m.group(0)
        return f'href={open_q}{affiliate_url(url)}{open_q}'

    html_text = re.sub(r'href=(["\'])(https?://[^"\']+)\1', sub, html_text)

    # Lift rel on those same anchors to sponsored. Done as one pass over each
    # <a ...> tag: find the href, decide the rel from it, then replace the
    # existing rel attribute or insert one. A link earns rel="sponsored" only
    # when ITS OWN merchant is a live program -- an AmericanTrucks link is not
    # sponsored just because RealTruck approved the site.
    def rel_sub(m):
        tag_html = m.group(0)
        href_m = re.search(r'href=["\'](https?://[^"\']+)["\']', tag_html)
        if not href_m or not url_links_to_merchant(href_m.group(1)):
            return tag_html
        is_sponsored = program_for_url(href_m.group(1)) is not None
        new_rels = 'sponsored nofollow noopener' if is_sponsored else 'nofollow noopener'
        if re.search(r'\brel=["\'][^"\']*["\']', tag_html):
            return re.sub(r'\brel=["\'][^"\']*["\']', f'rel="{new_rels}"', tag_html)
        return tag_html.replace('<a ', f'<a rel="{new_rels}" ', 1)

    return re.sub(r'<a\b[^>]*>', rel_sub, html_text)


def assert_disclosure(html_text, where):
    """A page with affiliate links must carry a visible disclosure.

    Amazon Associates terminates accounts for a missing disclosure, and the FTC
    requires one before the first affiliate link rather than buried in a footer.
    Failing the build is deliberate: a silent miss here is a compliance problem
    that only shows up when a program audits the site, by which point the links
    have been live for months.

    Checked whenever a page links to a merchant at all, not only when a program
    is live: the obligation to disclose comes from having the links.
    """
    if not any(url_links_to_merchant(u) for u in
               re.findall(r'href=["\'](https?://[^"\']+)["\']', html_text)):
        return
    if not affiliate_active():
        return
    if AFFILIATE_HOST not in html_text:
        return
    lowered = html_text.lower()
    if 'affiliate' not in lowered and 'commission' not in lowered:
        raise SystemExit(
            f'build failed: {where} carries merchant links but no '
            f'disclosure. Add the disclosure block before shipping.')


# ───────────────────────────────────────────────────────────── templates
PAGE = """<!DOCTYPE html>
<html lang="{lang_attr}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canonical}">
{alt_links}
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Car Mod Review">
<meta property="og:locale" content="{og_locale}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{og_image}">
<link rel="alternate" type="application/rss+xml" title="Car Mod Review" href="{domain}/feed.xml">
<!-- Icons are absolute paths on purpose. The retired /es/ and /kr/ stubs sit
     two directories down, so a relative href there would resolve to
     /es/favicon.ico and 404. The ?v= token is the content hash of the icon set;
     see icon_version(). -->
<link rel="icon" href="/favicon.ico?v={iconv}" sizes="any">
<link rel="icon" type="image/svg+xml" href="/favicon.svg?v={iconv}">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v={iconv}">
<link rel="manifest" href="/site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=PT+Sans:ital,wght@0,400;0,700;1,400&display=swap">
<link rel="stylesheet" href="{rel}style.css?v={cssv}">
{jsonld}{analytics}
</head>
<body>

<header class="masthead">
  <div class="wrap masthead-inner">
    <div>
      <a class="brand" href="{rel}index.html">Car Mod<span>.Review</span></a>
      <span class="brand-sub">{tagline}</span>
    </div>
    <div class="masthead-right">
      <nav class="nav">
        <a href="{rel}index.html">{all_posts}</a>{archive_nav}
        <a href="{rel}methodology.html">{how}</a>
        <a href="{rel}contact.html">{contact}</a>
      </nav>
      <form class="nav-search" action="{rel}search.html" method="get" role="search">
        <label class="sr-only" for="navq">{search_label}</label>
        <input id="navq" type="search" name="q" placeholder="{search}" autocomplete="off">
        <button type="submit" aria-label="{search_label}">&#8981;</button>
      </form>
    </div>
  </div>
</header>

<main class="wrap">
{disclosure_block}<div class="layout">
<article>
{body}
</article>
<aside class="side">
{sidebar}
</aside>
</div>
</main>

<footer>
  <div class="wrap">
    <p><strong>Car Mod Review</strong> &mdash; {foot_tag}</p>
    <p>
      <a href="{rel}methodology.html">{how}</a> &middot;
      <a href="{rel}data.html">Data</a> &middot;
      <a href="{rel}contact.html">{contact}</a> &middot;
      <a href="{rel}about.html">{about}</a> &middot;
      <a href="{rel}legal/privacy-policy.html">{privacy}</a> &middot;
      <a href="{rel}legal/terms-of-service.html">{terms}</a>
    </p>
    {foot_social}
  </div>
</footer>

</body>
</html>
"""

# One copy of the footer social link, shared by the generated pages and the two
# hand-written ones that predate the generator. {rel} is the only variable.
# rel="me" is deliberate: it is the standard way to assert that this site and
# that profile are the same entity, which is what a search engine needs to
# connect them.
FOOT_ICONS = {
    'instagram': '<path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zM12 0C8.741 0 8.333.014 7.053.072 2.695.272.273 2.69.073 7.052.014 8.333 0 8.741 0 12c0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98C8.333 23.986 8.741 24 12 24c3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98C15.668.014 15.259 0 12 0zm0 5.838a6.162 6.162 0 100 12.324 6.162 6.162 0 000-12.324zM12 16a4 4 0 110-8 4 4 0 010 8zm6.406-11.845a1.44 1.44 0 100 2.881 1.44 1.44 0 000-2.881z"/>',
    # YouTube's own mark, drawn as the rounded-rect play button rather than the
    # wordmark, so it reads at 14px next to the Instagram glyph.
    'youtube': '<path d="M23.498 6.186a3.016 3.016 0 00-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 00.502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 002.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 002.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"/>',
}

# One entry per profile. Order is display order. Adding a network here is the
# only edit needed -- the footer, search.html and the two hand-written pages all
# read from this list.
FOOT_PROFILES = [
    ('instagram', 'Instagram', 'https://www.instagram.com/carmodreview/'),
    ('youtube', 'YouTube', 'https://www.youtube.com/@CarModReview'),
]


def foot_social_html(indent='    '):
    """Social links for a page footer, or '' when no profiles are configured.

    rel="me" is deliberate on each: it is the standard assertion that this site
    and that profile are the same entity, and it is what a search engine reads
    to connect them. Claiming it on a profile we have not confirmed is a real
    cost, which is why FOOT_PROFILES only ever holds URLs someone has checked.
    """
    if not FOOT_PROFILES:
        return ''
    rows = ''.join(
        f'{indent}  <a class="foot-social-link" href="{html.escape(url)}"\n'
        f'{indent}     target="_blank" rel="noopener me" '
        f'aria-label="{html.escape(name)}">\n'
        f'{indent}    <svg class="foot-icon" viewBox="0 0 24 24" '
        f'aria-hidden="true" focusable="false">{FOOT_ICONS[key]}</svg>\n'
        f'{indent}    <span class="foot-social-label">'
        f'{html.escape(name)}</span>\n'
        f'{indent}  </a>\n'
        for key, name, url in FOOT_PROFILES
    )
    return f'{indent}<p class="foot-social">\n{rows}{indent}</p>'

TAGLINE = {
    # Kept short on purpose. This line sits under the 30px wordmark and is the
    # least important text in the masthead, so it has to measure shorter than
    # the brand or the eye reads the caption as the headline — which is exactly
    # what a 43-character sentence did at 321px against a 155px wordmark. At
    # 12.5px this one sets 170px against the wordmark's 194px, so the lockup
    # steps down instead of competing. "Published" stays because checking
    # against the published spec rather than a bench test is the whole claim.
    'en': 'Checked against published specs',
    'kr': '공개 스펙과 대조하는 자동차 부품 정보',
    'es': 'Contrastadas con especificaciones publicadas',
}

# The site is on AdSense, not affiliate programs, so there is no commission
# disclosure to show. Kept as an empty mapping rather than deleted so
# build_disclosure() below stays a no-op instead of raising KeyError on the
# caller, and so re-enabling a program later is a one-line change.
#
# If an affiliate program is ever turned on, a disclosure block has to come
# back here *and* the assert_disclosure() check below re-enabled, because
# rel="sponsored" without a visible disclosure is a compliance problem.
DISCLOSURE = {}


SHARE_LABEL = {
    'en': 'Share',
    'kr': '공유',
    'es': 'Compartir',
}

# Inline SVG marks for the share row. Drawn inline rather than loaded as files
# or as an icon font: one fewer request, they inherit the link's colour through
# currentColor so hover states need no extra CSS, and they cannot flash a
# fallback glyph the way a webfont does.
#
# No emoji here on purpose. There is no Facebook, X or LinkedIn character in
# Unicode, so an emoji row would be four different-looking pictures on four
# platforms (and, for the ones that do exist, a coloured emoji that fights the
# muted type it sits in). These are the networks' own marks, monochrome, sized
# to the text.
SHARE_ICONS = {
    'facebook': '<path d="M24 12.073C24 5.446 18.627 0 12 0S0 5.446 0 12.073C0 18.063 4.388 23.027 10.125 23.927v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.063 24 12.073z"/>',
    'x': '<path d="M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z"/>',
    'linkedin': '<path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 1 1 0-4.125 2.062 2.062 0 0 1 0 4.125zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>',
    # An envelope, drawn to the same 24-unit grid as the brand marks so the
    # row's optical size stays even.
    'email': '<path d="M2 4h20a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1H2a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1zm10 8.2 8.6-6.2H3.4l8.6 6.2zm0 2.4L2.6 8.4V18h18.8V8.4l-9.4 6.2z"/>',
}

# The byline. Duffy Vance is a pen name, stated as one on the About page, so the
# site never implies a verifiable legal identity it cannot produce. Naming the
# author in the byline and in the Article JSON-LD keeps the page and its
# structured data saying the same thing -- previously the visible page named
# nobody while the markup credited an Organization.
EDITOR = {
    'en': ('Duffy Vance', 'Editor'),
    'kr': ('더피 밴스', '편집자'),
    'es': ('Duffy Vance', 'Editor'),
}


RELATED_LABEL = {
    'en': 'Related guides',
    'kr': '관련 가이드',
    'es': 'Guías relacionadas',
}

TOPICS_LABEL = {
    'en': 'Topics',
    'kr': '주제',
    'es': 'Temas',
}


def build_related(lang, rel, entries, current_slug, current_cat):
    """Links from the foot of an article to the other guides in its category.

    Every article on the site used to link to zero other articles in its own
    body. The only paths between pages were the sidebar's six "recent posts"
    and the category hubs, so a guide that fell out of the recent window was
    reachable only by going Home -> category -> guide. Google reads that as a
    deep, sparsely linked site and crawls it accordingly: it had indexed 3 of
    59 URLs. An explicit related block gives every article a short, stable path
    to its siblings in both directions.

    Same-category first, because that is the link a reader actually wants; the
    list is capped at four so it stays a pointer and not a second navigation.
    Nothing is invented here -- these are the same entries the sidebar uses.
    """
    if not entries:
        return ''
    # How many guides each category has. A category with one guide can never be
    # anyone's same-category sibling, so the related block is its ONLY in-body
    # route and the cross-category filler is its only chance of being linked to
    # at all. Ordering the filler by filename gave every slot to whichever
    # categories happened to sort early, and Brakes, Tonneau and Electrical --
    # one guide each -- sat on three inbound links while ecu-tuning-explained
    # collected eighteen. Feeding the scarcest categories the filler slots is
    # what balances that.
    per_cat = {}
    for _d, _s, cat, *_rest in entries:
        per_cat[cat] = per_cat.get(cat, 0) + 1

    same, other = [], []
    lrel = lang_root(rel, lang)
    for date, slug, cat, cs, cl, ck, ce, meta in entries:
        if slug == current_slug:
            continue
        if lang not in (meta.get('langs_all') or set()):
            continue
        title = (meta.get('title') or {}).get(lang) or \
                (meta.get('title') or {}).get('en') or slug
        title = re.sub(r'^#+\s*', '', title).strip().strip('"')
        catlabel = {'en': cl, 'kr': ck, 'es': ce}[lang]
        row = (f'        <li><a href="{lrel}{cs}/{slug}.html">'
               f'{html.escape(title)}</a>'
               f'<span class="side-cat">{html.escape(catlabel)}</span>'
               f'</li>\n')
        if cat == current_cat:
            same.append(row)
        else:
            other.append(((per_cat.get(cat, 99), slug), row))
    # Every same-category sibling goes in; only the cross-category filler is
    # capped. The old rule capped one flat (same + other) list at four, so in
    # Engine -- six guides -- the fifth and sixth siblings were dropped from
    # every other Engine guide's related block, permanently. That is how
    # listing-install-time and what-owners-complain-about ended up with zero
    # inbound links from any article while four guides they outrank linked past
    # them. A reader on a brakes guide wants the other brakes guide, not four
    # essays about intakes.
    # The comment above says "every same-category sibling goes in", but the
    # slice used to cap the COMBINED list, so in Engine -- 29 guides against 6
    # slots -- the same six siblings were linked from all 29 pages and the
    # other 23 were linked to by no article at all. Those 23 were exactly the
    # set Google reported as "Discovered - currently not indexed" with
    # "No referring sitemaps detected".
    #
    # Emitting every sibling fixes the crawl path but turns the block into a
    # 31-link wall, so the fix is a rotating window instead: each page shows
    # six siblings, but the window starts at that page's own position in the
    # list. Every sibling is therefore linked from six other same-category
    # pages, and every page still shows only six pointers. The rotation key is
    # the current slug's index, so it is stable across builds and does not
    # reshuffle the block when an unrelated guide is added.
    other.sort(key=lambda r: r[0])
    filler = [row for _k, row in other][:6]
    if same:
        order = [slug for _d, slug, _c, *_r in entries if _c == current_cat]
        try:
            start = order.index(current_slug)
        except ValueError:
            start = 0
        shift = start % len(same)
        rows = (same[shift:] + same[:shift])[:6] + filler
    else:
        rows = filler
    if not rows:
        return ''
    return (f'\n  <div class="related">\n'
            f'    <h2 class="related-title">{RELATED_LABEL[lang]}</h2>\n'
            f'    <ul class="side-list">\n{"".join(rows)}    </ul>\n'
            f'  </div>\n')


def build_keyfacts(meta, lang, rel):
    """The two sentences a reader came for, pulled out of the prose.

    Every guide here is written from verification, and the verification is the
    reason to read it -- but the finding arrives eight paragraphs down, behind
    the history and the caveats. A reader deciding in four seconds whether the
    page answers their question never reaches it.

    So each article names two things in its frontmatter: the short answer, and
    the one fact in the piece a reader is most likely to repeat to somebody
    else. Both are the author's own words lifted from the body, never new
    claims -- the block cannot introduce a figure the article does not already
    source. An article that declares neither simply renders without the block.
    """
    def pick(field):
        val = (meta.get(field) or {}).get(lang) or (meta.get(field) or {}).get('en')
        if not val:
            return ''
        out = md2html(str(val), rel)
        return re.sub(r'^<p>|</p>\s*$', '', out.strip())

    key = pick('key_fact')
    fun = pick('fun_fact')
    if not key and not fun:
        return ''
    cells = []
    if key:
        cells.append(f'    <div class="keyfact keyfact--key">\n'
                     f'      <div class="keyfact-label">{UI[lang]["key_label"]}</div>\n'
                     f'      <p class="keyfact-text">{key}</p>\n'
                     f'    </div>\n')
    if fun:
        cells.append(f'    <div class="keyfact keyfact--fun">\n'
                     f'      <div class="keyfact-label">{UI[lang]["fun_label"]}</div>\n'
                     f'      <p class="keyfact-text">{fun}</p>\n'
                     f'    </div>\n')
    both = ' keyfacts--pair' if len(cells) == 2 else ''
    return (f'\n  <div class="keyfacts{both}">\n{"".join(cells)}  </div>\n')


def build_topics(lang, rel, body_html, cat, catlabel, title):
    """The topic row at the foot of an article, as magazines close a piece.

    Every tag comes from something the article already says, never from a
    keyword list. Brands are read off the products the article actually
    recommends (its pick headings) rather than off its prose -- "fuel" appears
    in a paragraph about fuel economy and is not the wheel brand, and a loose
    match on the body would tag an article with a company it never mentions.

    Vehicle tags come from the listing titles too, which carry the fitment.

    Nothing here links anywhere yet: the site has no tag archives, and a row of
    sentences dressed as links would be a dead end for a reader and a crawl
    trap for Google. They render as plain labels until those pages exist.
    """
    import re as _re
    picks = ' '.join(_re.findall(r'<h3>(.*?)</h3>', body_html, _re.S))
    # Articles that write buy links as bare paragraphs have no pick headings,
    # so their recommended products are named only in the link labels. Those
    # are part names too -- "aFe Magnum FLOW Pro DRY S filter" -- so they count
    # as titles rather than prose.
    picks += ' ' + ' '.join(_re.findall(r'class="buy"[^>]*>(.*?)</a>', body_html, _re.S))
    picks = html.unescape(_re.sub(r'<[^>]+>', ' ', picks))

    # Articles that write their buy links as bare paragraphs have no pick
    # headings at all, so fall back to the prose. Only the English article is
    # in body_html -- the KR and ES sections are separate documents here -- so
    # this cannot pick up a translation's wording.
    prose = html.unescape(_re.sub(r'<[^>]+>', ' ', body_html))

    BRANDS = ('K&N', 'aFe', 'AIRAID', 'S&B', 'Corsa', 'MBRP', 'Rough Country',
              'ReadyLIFT', 'Supreme Suspensions', 'Mammoth', 'Fuel Wheels',
              'NITTO', 'Milestar', 'Mickey Thompson', 'BAK', 'Barricade',
              'Proven Ground', 'RedRock', 'PowerStop', 'Hawk', 'EBC',
              'Edge', 'HP Tuners', 'Livernois', 'AutoLöc', 'Roush',
              'SR Performance', 'C&L')
    # Named in prose but never in a pick title, and safe to match there.
    PROSE_BRANDS = ('AutoLöc', 'Proven Ground', 'Barricade', 'Rough Country',
                    'RedRock', 'Roush', 'SR Performance', 'Livernois',
                    'HP Tuners', 'Supreme Suspensions', 'Mickey Thompson',
                    'Milestar', 'NITTO', 'PowerStop')
    tags = []
    picksrc = picks.lower()
    src = (picks + ' ' + prose).lower()

    def names(word, hay=None):
        # Word boundaries, because "GM" sits inside "algorithm" and "Edge"
        # inside "inner edge". The & in S&B and C&L is not a word character,
        # so those two fall back to a plain containment test.
        hay = picksrc if hay is None else hay
        if _re.search(r'[^a-z0-9]', word):
            return word in hay
        return _re.search(r'(?<![a-z0-9])' + _re.escape(word) + r'(?![a-z0-9])',
                          hay) is not None

    # Brands the article recommends are read off its pick titles ONLY. The
    # prose is where "fuel economy" and "the inner edge" live, and matching
    # there tagged an intake article with the wheel brand Fuel and a wheel
    # article with the tuner Edge.
    for b in BRANDS:
        if names(b.lower(), picksrc):
            tags.append(b if b != 'Fuel Wheels' else 'Fuel')

    # A few more are named only in the prose, and are unambiguous there: no
    # ordinary English word collides with "AutoLöc" or "Barricade".
    for b in PROSE_BRANDS:
        if names(b.lower(), src):
            tags.append(b)

    VEHICLES = ('Silverado 1500', 'F-150', 'Duramax', 'TurboMax', '5.3L',
                '6.2L', '2.7L', '3.0L', '4.3L')
    seen = set()
    for v in VEHICLES:
        if names(v.lower(), src) and v not in seen:
            seen.add(v)
            tags.append(v)

    if catlabel and catlabel not in tags:
        tags.insert(0, catlabel)
    # de-dup preserving order, and cap it so it reads as a row, not a list
    out, got = [], set()
    for t in tags:
        if t.lower() not in got:
            got.add(t.lower())
            out.append(t)
    out = out[:8]
    if not out:
        return ''
    items = ''.join(f'      <li>{html.escape(t)}</li>\n' for t in out)
    return (f'\n  <div class="topics">\n'
            f'    <h2 class="topics-title">{TOPICS_LABEL[lang]}</h2>\n'
            f'    <ul class="topics-list">\n{items}    </ul>\n'
            f'  </div>\n')


def build_share(lang, canonical, title):
    """Share links for the foot of an article.

    Plain links, no third-party script and no tracking pixel: each one is just
    the network's own share URL with the article's absolute address in it. That
    keeps the page free of the 200 KB of JavaScript the usual share widgets
    pull in, and it means a share works with JavaScript disabled.

    The email link deliberately opens the reader's own mail client with the
    title and address pre-filled rather than using a mailto: with a body -- a
    subject and link is enough, and a pre-written body would be putting words
    in the reader's mouth.
    """
    from urllib.parse import quote
    u = quote(canonical, safe='')
    t = quote(title, safe='')
    items = (
        ('facebook', 'Facebook',
         f'https://www.facebook.com/sharer/sharer.php?u={u}'),
        ('x', 'X',
         f'https://twitter.com/intent/tweet?url={u}&text={t}'),
        ('linkedin', 'LinkedIn',
         f'https://www.linkedin.com/sharing/share-offsite/?url={u}'),
        ('email', 'Email',
         f'mailto:?subject={t}&body={u}'),
    )
    links = ''.join(
        f'      <li><a class="share-{key}" href="{html.escape(href)}"'
        f'{" target=\"_blank\" rel=\"noopener\"" if key != "email" else ""}>'
        f'<svg class="share-icon" viewBox="0 0 24 24" aria-hidden="true"'
        f' focusable="false">{SHARE_ICONS[key]}</svg>'
        f'<span>{name}</span></a></li>\n'
        for key, name, href in items
    )
    return (f'  <div class="share">\n'
            f'    <span class="share-label">{SHARE_LABEL[lang]}</span>\n'
            f'    <ul class="share-list">\n{links}    </ul>\n'
            f'  </div>\n')


def build_disclosure(lang, rel, body_html):
    """Empty on an AdSense site: no commission relationship, so no note.

    The site monetises through ads rather than affiliate programs, so there is
    nothing to disclose here. Kept as a function so the call sites do not
    change, and so a future affiliate program only has to populate DISCLOSURE
    to bring the block back.
    """
    return ''


def lang_root(rel, lang):
    """Path prefix that stays inside the reader's language.

    `rel` alone is the way back to the site root, so on a localised page it
    climbs straight out of /kr/ or /es/. Every sidebar and related link was
    built as rel+path, which meant a reader on a Korean guide who clicked the
    next guide in the rail landed on the English one -- and, for a crawler, left
    the Korean pages with no internal links pointing at them at all.

    Not used for the masthead or footer nav: about/ exists in all three
    languages but methodology, contact and terms do not, so a language-relative
    prefix there would advertise URLs that are not built. Those links keep
    pointing at the English page, which does exist.
    """
    seg = {'en': '', 'kr': 'kr/', 'es': 'es/'}[lang]
    return rel + seg


def default_sidebar(lang, rel, entries=None):
    """The right-hand panel: recent posts, then categories.

    Order follows CATEGORIES exactly -- the same order the homepage lists the
    categories in. It used to be sorted alphabetically by label, which put
    "Brakes" first in the rail and "Suspension" first in the body: two different
    orders for the same six things on the same page, with no way for a reader to
    reconcile them. Editorial order is a decision; alphabetical by translated
    label is just a property of the words.

    Recent posts come first because that is what a reader arriving from search
    actually wants: something else to read, not a taxonomy. The list is drawn
    from the same index_entries the homepage uses, so the two can never drift
    apart.
    """
    labels = {'en': 1, 'kr': 2, 'es': 3}
    t = {
        'en': ('Recent posts', 'Categories'),
        'kr': ('최근 글', '카테고리'),
        'es': ('Artículos recientes', 'Categorías'),
    }[lang]

    recent = ''
    lrel = lang_root(rel, lang)
    if entries:
        # Newest first. The primary key is published -- what a reader landing on
        # the page means by "latest". date is the revision date and is the
        # tiebreaker, so a genuinely revised guide still floats up among articles
        # published the same day.
        #
        # Both keys are needed. date alone was tried first and broke: it came
        # from the commit date at the time, so a batch of edits stamped every
        # article with one date and the list collapsed into alphabetical order by
        # slug. It is content_date() now, which fixes that, but published alone
        # would still lose the "keeps its figures current" signal the site is
        # built on.
        order = sorted(
            entries,
            key=lambda e: (str(e[7].get('published') or ''), e[0], e[1]),
            reverse=True)
        # The homepage leads with the single newest article above the list, so
        # remove it here rather than showing it twice.
        lead, rest = (order[0], order[1:]) if order else (None, [])
        ordered = ([lead] if lead else []) + rest[:5]
        rows = []
        for date, slug, cat, cs, cl, ck, ce, meta in ordered:
            if lang not in (meta.get('langs_all') or set()):
                continue
            title = (meta.get('title') or {}).get(lang) or \
                    (meta.get('title') or {}).get('en') or slug
            title = re.sub(r'^#+\s*', '', title).strip().strip('"')
            catlabel = {'en': cl, 'kr': ck, 'es': ce}[lang]
            rows.append(
                f'        <li><a href="{lrel}{cs}/{slug}.html">{html.escape(title)}</a>'
                f'<span class="side-cat">{html.escape(catlabel)}</span></li>\n')
        if rows:
            recent = (f'    <div class="side-block">\n'
                      f'      <h2 class="side-title">{t[0]}</h2>\n'
                      f'      <ul class="side-list side-list--posts">\n'
                      f'{"".join(rows)}      </ul>\n'
                      f'    </div>\n')

    # One entry per slug, not one per category name. Two categories can share a
    # slug (Engine and Drivetrain both write to /engine/), and listing both put
    # two different names on the same link in the same sidebar -- a reader has no
    # way to know they lead to the same page. First declaration wins, so the rail
    # matches the hub's own <h1>. A Drivetrain guide still labels itself
    # Drivetrain in its kicker and in its Related list; only the nav is shared.
    _navcats, _navseen = [], set()
    for c in CATEGORIES.values():
        if c[0] in _navseen:
            continue
        _navseen.add(c[0])
        _navcats.append(c)
    items = ''.join(
        f'        <li><a href="{lrel}{HUBLESS.get(slug, slug + "/")}">'
        f'{html.escape(label)}</a></li>\n'
        for slug, label in ((c[0], c[labels[lang]]) for c in _navcats)
    )
    cats = (f'    <div class="side-block">\n'
            f'      <h2 class="side-title">{t[1]}</h2>\n'
            f'      <ul class="side-list">\n{items}      </ul>\n'
            f'    </div>\n')

    # Vehicle types, when at least one has earned a page. This sits under the
    # categories because it is the second question a reader asks -- "what part"
    # and then "for what car" -- and it is the only way into those pages from
    # anywhere but the homepage.
    veh = ''
    if lang == 'en' and VEHICLE_LIVE:
        vitems = ''.join(
            f'        <li><a href="{lrel}{v}/">{html.escape(vehicles.VEHICLES[v][0])}</a></li>\n'
            for v in VEHICLE_LIVE)
        veh = (f'    <div class="side-block">\n'
               f'      <h2 class="side-title">By vehicle</h2>\n'
               f'      <ul class="side-list">\n{vitems}      </ul>\n'
               f'    </div>\n')

    return recent + cats + veh


def render_page(*, lang, title, desc, canonical, body_html, rel, jsonld='',
                og_type='website', alts=None, og_image=None, robots=None,
                sidebar='', entries=None):
    alts = alts or {}
    # hreflang only means something while more than one language is published.
    # The site is English-only now, so a single self-referential alternate pair
    # would be noise -- and the old pair pointed at 49 URLs that no longer exist.
    alt = ''
    if len(alts) > 1:
        lines = []
        hreflang = {'en': 'en', 'kr': 'ko', 'es': 'es'}
        for code, url in alts.items():
            lines.append(f'<link rel="alternate" hreflang="{hreflang[code]}" href="{url}">')
        lines.append(f'<link rel="alternate" hreflang="x-default" href="{alts.get("en", canonical)}">')
        alt = '\n'.join(lines)
    ui = UI[lang]
    return PAGE.format(
        lang_attr=HTML_LANG[lang], title=html.escape(title), desc=html.escape(desc),
        robots=robots or 'index, follow, max-image-preview:large, max-snippet:-1',
        canonical=canonical, alt_links=alt, og_type=og_type, og_locale=OG_LOCALE[lang],
        og_image=og_image or f'{DOMAIN}/og.png',
        domain=DOMAIN, rel=rel, jsonld=(jsonld + site_jsonld()), body=body_html,
        cssv=css_version(), iconv=icon_version(), foot_social=foot_social_html('    '),
        analytics=('\n' + analytics_tag()) if analytics_tag() else '',
        tagline=TAGLINE[lang], all_posts=ui['all_posts'], how=ui['how'],
        # Only English is a live language, so a link to archive.html would 404
        # from /kr/ and /es/. Empty string, not a broken href.
        archive=ui['archive'],
        archive_nav=(f'\n        <a href="{rel}archive.html">{ui["archive"]}</a>'
                     if lang == 'en' else ''),
        search=ui['search'], search_label=ui['search_label'], by=ui['by'], contact=ui['contact'],
        about=ui['about'],
        privacy=ui['privacy'], terms=ui['terms'], foot_tag=ui['foot_tag'],
        disclosure_block=build_disclosure(lang, rel, body_html),
        sidebar=sidebar or default_sidebar(lang, rel, entries),
    )


def site_jsonld():
    """Organization + WebSite graph, emitted on every page.

    WebSite carries a SearchAction, which is only declared because search.html
    actually exists and honours the q= parameter.
    """
    return ('<script type="application/ld+json">\n' + json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'Organization',
                '@id': f'{DOMAIN}/#org',
                'name': 'Car Mod Review',
                'url': f'{DOMAIN}/',
                'logo': {'@type': 'ImageObject', 'url': f'{DOMAIN}/og.png',
                         'width': 1200, 'height': 630},
                'description': ('Car and truck parts guides built from published '
                                'specifications, with every source named.'),
                'foundingDate': '2026',
            },
            {
                '@type': 'WebSite',
                '@id': f'{DOMAIN}/#site',
                'url': f'{DOMAIN}/',
                'name': 'Car Mod Review',
                'publisher': {'@id': f'{DOMAIN}/#org'},
                # English only. This used to list ko and es, left over from the
                # three-language build; those pages are now redirect stubs and
                # announcing them in schema.org tells Google the site has
                # content it cannot crawl.
                'inLanguage': 'en',
                # site search is real (search.html), so declaring it is honest
                'potentialAction': {
                    '@type': 'SearchAction',
                    'target': {'@type': 'EntryPoint',
                               'urlTemplate': f'{DOMAIN}/search.html?q={{search_term_string}}'},
                    'query-input': 'required name=search_term_string',
                },
            },
        ],
    }, ensure_ascii=False, indent=2) + '\n</script>')


def breadcrumb_jsonld(trail):
    """trail: [(name, url), ...] from the homepage down to this page."""
    return ('<script type="application/ld+json">\n' + json.dumps({
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': name, 'item': url}
            for i, (name, url) in enumerate(trail)
        ],
    }, ensure_ascii=False, indent=2) + '\n</script>')


def faq_jsonld(pairs):
    return ('<script type="application/ld+json">\n' + json.dumps({
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        'mainEntity': [
            {'@type': 'Question', 'name': q,
             'acceptedAnswer': {'@type': 'Answer', 'text': a}}
            for q, a in pairs
        ],
    }, ensure_ascii=False, indent=2) + '\n</script>')


def disclosure_html(lang):
    """Empty on an AdSense site — see DISCLOSURE above."""
    return ''


def extract_faq(md_text):
    """Question/answer pairs from a 'Frequently asked questions' section.

    The section is written in the article as a bolded question followed by a
    paragraph, which is what a reader scrolls past. Structured data has to
    match what is visible on the page -- Google treats a FAQPage that lists
    questions the page does not show as spam -- so this reads the same text
    the renderer prints rather than keeping a separate copy.

    Returns a list of (question, answer) tuples, or [] when there is no FAQ.
    """
    m = re.search(r'^###?\s*Frequently asked questions\s*\n(.*?)(?=\n#{2,3}\s|\Z)',
                  md_text, re.M | re.S | re.I)
    if not m:
        return []
    pairs = []
    block = m.group(1)
    # **Question?** followed by one or more lines of answer.
    for qm in re.finditer(r'\*\*(.+?)\*\*\s*\n+(.+?)(?=\n\s*\*\*|\Z)', block, re.S):
        q = re.sub(r'\s+', ' ', qm.group(1)).strip()
        a = re.sub(r'\s+', ' ', qm.group(2)).strip()
        a = re.sub(r'[*_`]', '', a)
        if q and a:
            pairs.append((q, a))
    return pairs


def faq_jsonld(pairs):
    """FAQPage structured data for the pairs above, or '' when there are none."""
    if not pairs:
        return ''
    return ('<script type="application/ld+json">\n' + json.dumps({
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        'mainEntity': [
            {'@type': 'Question',
             'name': q,
             'acceptedAnswer': {'@type': 'Answer', 'text': a}}
            for q, a in pairs],
    }, ensure_ascii=False, indent=2) + '\n</script>')


def article_jsonld(title, desc, canonical, published, modified, section, lang, image=None):
    return ('<script type="application/ld+json">\n' + json.dumps({
        '@context': 'https://schema.org',
        '@type': 'Article',
        'headline': title,
        'description': desc,
        'datePublished': published,
        'dateModified': modified,
        'inLanguage': HTML_LANG[lang],
        'articleSection': section,
        'image': [image or f'{DOMAIN}/og.png'],
        'author': {'@type': 'Person', 'name': EDITOR['en'][0],
                   'url': f'{DOMAIN}/about.html'},
        'publisher': {'@type': 'Organization', 'name': 'Car Mod Review', '@id': f'{DOMAIN}/#org'},
        'isAccessibleForFree': True,
        'mainEntityOfPage': {'@type': 'WebPage', '@id': canonical},
    }, ensure_ascii=False, indent=2) + '\n</script>')


# ─────────────────────────────────────────────────────────────── build
def build():
    # Before the rmtree: this reads the previous build to learn which retired
    # language URLs need a stub. Afterwards there is nothing left to read.
    inventory_retired_langs()
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT, exist_ok=True)
    # Shorts published for the Instagram Graph API. It fetches video from a URL
    # rather than accepting an upload, so the renders have to be served from the
    # site. They live at social/public/ in the repo root because rmtree above
    # takes docs/ with it -- parked under docs/ they would vanish on the next
    # build and every already-queued Reel would 404 at post time.
    social_pub = os.path.join(ROOT, 'social', 'public')
    if os.path.isdir(social_pub):
        shutil.copytree(social_pub, os.path.join(OUT, 'social'))
    # photo width/height must describe the resized file the browser fetches
    photos.configure(PHOTO_ROOT, os.path.join(OUT, 'img', 'photos'))
    # Video posters are served whole rather than through the photo pipeline:
    # photos.py caps height at 620px for portrait photography, which would
    # letterbox a 16:9 still into a box it does not fit.
    videos.configure(VIDEO_ROOT, os.path.join(OUT, 'video'))

    # keep the hand-written assets that aren't generated
    shutil.copy(os.path.join(SRC, '..', 'docs', 'CNAME'), os.path.join(OUT, 'CNAME')) \
        if os.path.exists(os.path.join(SRC, '..', 'docs', 'CNAME')) else open(
            os.path.join(OUT, 'CNAME'), 'w').write('carmodreview.com\n')

    # GitHub Pages runs Jekyll over every deploy unless this file is present.
    # The site is already-rendered HTML, so Jekyll is pure overhead: it added
    # minutes to each build and, worse, would silently mangle a page containing
    # Liquid-looking braces. An empty file is the whole fix, but rmtree above
    # deletes it each time -- so it is written here, on every build.
    open(os.path.join(OUT, '.nojekyll'), 'w').close()

    arts = []
    for fn in sorted(os.listdir(os.path.join(SRC, 'articles'))):
        if not fn.endswith('.md'):
            continue
        meta, body = read_doc(os.path.join(SRC, 'articles', fn))
        langs_md, _ = split_langs(body)
        arts.append(dict(meta=meta, langs=langs_md, file=fn,
                         path=os.path.join(SRC, 'articles', fn)))

    print(f'  parsed {len(arts)} articles')
    # Fill the slug -> path map before anything renders. It is used by
    # resolve_links, and pages render inside the loop further down, so doing this
    # in that loop would leave every page written before an article's own turn
    # with an incomplete map -- a link would silently not resolve.
    for a in arts:
        m = a['meta']
        cslug = CATEGORIES.get(m.get('category', 'Engine'),
                               ('engine',))[0]
        ARTICLE_PATH[m.get('slug') or slugify(a['file'])] = \
            f'{cslug}/{m.get("slug") or slugify(a["file"])}.html'

    # Every `article:` placeholder has to name a guide that is actually built.
    # A misspelled slug is left as written by resolve_links, so without this it
    # ships as <a href="article:typo"> -- a dead link that no browser, and no
    # link checker that follows rendered hrefs, would flag as broken, because it
    # looks like a custom scheme rather than a URL. Reported before rendering so
    # it cannot be missed in the tail of a long build log.
    unresolved = set()
    for a in arts:
        for body in a['langs'].values():
            for slug in re.findall(r'\]\(article:([a-z0-9/.-]+)\)', body):
                if slug.strip('/') not in ARTICLE_PATH:
                    unresolved.add((a['file'], slug))
    for fn, slug in sorted(unresolved):
        print(f'    ! {fn}: article:{slug} names no built guide')
    for a in arts:
        # Only the built languages are checked. The content files still carry
        # their KR and ES sections; reporting those as missing would cry wolf on
        # every article forever, which is how a real missing translation gets
        # missed. What matters now is that nothing is missing from English.
        miss = [l for l, _, _ in LANGS if l not in a['langs']]
        if miss:
            print(f'    ! {a["file"]}: missing {",".join(miss)}')

    # Second axis: what vehicle the guide is about, on top of what part it is
    # about. Front matter wins; the scorer is only a fallback so a new guide
    # cannot ship unfiled. See vehicles.py for why the two thresholds differ.
    for a in arts:
        prim, also = vehicles.classify(a['meta'], a['langs'].get('en', ''))
        a['vehicle_primary'] = prim
        a['vehicle_also'] = also
    v_buckets = vehicles.group(arts)
    v_live = vehicles.live(v_buckets)
    # Set before any page renders: the sidebar on every page reads it.
    global VEHICLE_LIVE
    VEHICLE_LIVE = {v: veh_count(v, v_buckets) for v in v_live}
    print('  vehicle types: ' + ', '.join(
        f'{v}({veh_count(v, v_buckets)})' for v in v_live)
        + ' | hidden: ' + (', '.join(
            f'{v}({len(v_buckets[v])})' for v in vehicles.ORDER
            if v not in v_live) or 'none'))

    # A commit that revises prose without bumping last_updated: publishes a date
    # older than the work it describes. Only a human can tell that apart from a
    # mechanical commit, so this reports and continues rather than guessing.
    #
    # One line by default. The bulk case is legitimate -- on 2026-11-18 a single
    # mechanical commit touched 41 files -- and printing 38 filenames on every
    # build would train everyone to scroll past the check entirely. Set
    # DATES_VERBOSE=1 when auditing before a release to see the whole list.
    drift = date_drift(arts)
    if drift:
        print(f'  date drift: {len(drift)} file(s) committed after '
              f'last_updated: (DATES_VERBOSE=1 for the list)')
        if os.environ.get('DATES_VERBOSE'):
            for fn, declared, committed in drift:
                print(f'    {fn}: last_updated {declared}, '
                      f'last commit {committed}')

    # grab the assets we want to preserve from the existing site
    prev = os.path.join(ROOT, '_prev_docs')
    if os.path.isdir(prev):
        for asset in ('og.png',):
            p = os.path.join(prev, asset)
            if os.path.exists(p):
                shutil.copy(p, os.path.join(OUT, asset))
    # style.css is tracked in the repo root now, not carried from _prev_docs
    shutil.copy(os.path.join(ROOT, 'style.css'), os.path.join(OUT, 'style.css'))

    # The editor avatar, referenced from about-us.md. It lives in the repo root
    # next to style.css for the same reason: rmtree above takes docs/ with it,
    # and a missing avatar would leave a broken image on the about page.
    for f in ('avatar.svg',):
        p = os.path.join(ROOT, f)
        if os.path.exists(p):
            shutil.copy(p, os.path.join(OUT, f))

    # IndexNow key file. Bing, Yandex and Naver fetch /<key>.txt to prove the
    # submitter controls the domain; without it their submissions are rejected.
    # It must sit at the site root and be reachable, so it is copied every build
    # for the same reason as the icons: rmtree takes docs/ with it.
    for f in os.listdir(ROOT):
        if f.endswith('.txt') and len(f) == 36 and re.fullmatch(r'[0-9a-f]{32}\.txt', f):
            shutil.copy(os.path.join(ROOT, f), os.path.join(OUT, f))

    # Browser-tab icon set. All of these live in the repo root and are copied
    # here because rmtree wiped them from docs/. Missing icons are silent --
    # the tab just shows a blank page glyph -- so they are easy to lose without
    # noticing. favicon.ico is what older browsers and Safari pinned tabs
    # fetch; the SVG is what modern browsers prefer; the PNGs cover iOS home
    # screens and Android. Regenerated from favicon.svg with:
    #   sips -s format png favicon.svg --out out.png --resampleWidth N
    for f in ('favicon.ico', 'favicon.svg', 'apple-touch-icon.png',
              'icon-192.png', 'icon-512.png'):
        p = os.path.join(ROOT, f)
        if os.path.exists(p):
            shutil.copy(p, os.path.join(OUT, f))
        else:
            print(f'    ! icon missing from repo root: {f}')

    # Web app manifest. Android Chrome uses these icons when a reader adds the
    # site to a home screen; without a manifest it falls back to a screenshot.
    # Written rather than copied because it is five lines and lives nowhere else.
    iconv = icon_version()
    with open(os.path.join(OUT, 'site.webmanifest'), 'w', encoding='utf-8') as fh:
        json.dump({
            'name': 'Car Mod Review',
            'short_name': 'Car Mod Review',
            'description': 'Car and truck parts guides built from published '
                           'specifications, with every source named.',
            'start_url': '/',
            'display': 'browser',
            'background_color': '#fbfaf7',
            'theme_color': '#14161a',
            # Same token as the <link> tags in the page head. A home-screen
            # shortcut reads its icon from here, not from the head, so a
            # redraw that only changed the head would update the tab and
            # leave the installed icon stale indefinitely.
            'icons': [
                {'src': f'/icon-192.png?v={iconv}', 'sizes': '192x192',
                 'type': 'image/png'},
                {'src': f'/icon-512.png?v={iconv}', 'sizes': '512x512',
                 'type': 'image/png'},
            ],
        }, fh, indent=2)

    # Google Search Console proves ownership by fetching this exact file at the
    # site root. It has to survive every rebuild -- rmtree at the top of build()
    # takes docs/ with it -- or verification lapses and Search Console drops the
    # property. Tracked in the repo root next to style.css for that reason.
    for f in os.listdir(ROOT):
        if f.startswith('google') and f.endswith('.html'):
            shutil.copy(os.path.join(ROOT, f), os.path.join(OUT, f))

    # Photography is published per page, not per directory on disk. A photo
    # directory is named after the slug of the page that uses it, and drafts
    # have directories long before they have pages: the tundra and audi drafts
    # alone carried 3.2 MB of images that no built page referenced. Copying
    # everything under content/photos/ and content/products/ shipped all of it
    # to the live site on every deploy -- weight in the repo, weight in the
    # Pages artefact, and a directory listing that quietly announces which
    # articles are still unpublished.
    #
    # So the set of slugs below is the set of pages actually written this
    # build, plus the two names that are not article slugs: 'home' for the
    # homepage photography and 'legacy-f150-intake' for the carried-forward
    # F-150 page, which predates the generator and has no .md of its own.
    built_slugs = {(a['meta'].get('slug') or '') for a in arts}
    built_slugs |= {'home', 'legacy-f150-intake'}
    built_slugs.discard('')

    # real photographs, copied from content/photos/. Only image files are
    # published — the sidecar captions and the README stay out of the build.
    if os.path.isdir(PHOTO_ROOT):
        for dirpath, _, files in os.walk(PHOTO_ROOT):
            rel_dir = os.path.relpath(dirpath, PHOTO_ROOT)
            top = rel_dir.split(os.sep)[0]
            if top not in (os.curdir, '') and top not in built_slugs:
                continue
            for f in files:
                if not f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.avif')):
                    continue
                srcp = os.path.join(dirpath, f)
                relp = os.path.relpath(srcp, PHOTO_ROOT)
                dst = os.path.join(OUT, 'img', 'photos', relp)
                photos.publish_image(srcp, dst)

    # Product photographs, published to img/products/. Sidecars stay out for
    # the same reason the photo captions do: they record where an image came
    # from and are not part of the site.
    n_prod = product_photos.publish(PRODUCT_ROOT,
                                    os.path.join(OUT, 'img', 'products'),
                                    only=built_slugs)
    if n_prod:
        print(f'  product photos: {n_prod}')

    # 3:2 card thumbnails for the homepage and the archive, one per guide.
    #
    # Both of those pages put a photograph beside every entry, so they are the
    # only two pages where a full-size photo multiplies. Written from the
    # already-published 1200px file rather than from content/, so the crop is
    # applied to exactly the bytes a reader would otherwise download and the
    # two copies can never drift apart.
    n_card = publish_card_thumbs(arts)
    if n_card:
        print(f'  card thumbnails: {n_card}')

    index_entries = []
    feed_items = []
    search_items = []
    # Built from the same source as index_entries below, but before the render
    # loop: the sidebar on every page lists recent posts, and a page cannot wait
    # for a list that is only finished after it has been written.
    sidebar_entries = []
    for a in arts:
        m = a['meta']
        cslug, clabel, ckr, ces = CATEGORIES.get(m.get('category', 'Engine'),
                                                 ('engine', 'Engine', '엔진', 'Motor'))
        sidebar_entries.append((
            content_date(a['path'], m),
            m.get('slug') or slugify(a['file']),
            m.get('category', 'Engine'), cslug, clabel, ckr, ces,
            # published has to travel with the entry: default_sidebar sorts on
            # it first, and an entry without it sorts as '' -- which put the
            # newest guide first only because "what-owners-..." happened to beat
            # "tonneau-..." alphabetically. The next guide whose slug starts with
            # an early letter would have dropped down the rail.
            {'title': m.get('title') or {}, 'langs_all': set(a['langs']),
             'published': str(m.get('published') or '')},
        ))
    for a in arts:
        meta = a['meta']
        meta['langs_all'] = set(a['langs'])
        cat = meta.get('category', 'Engine')
        catslug, catlabel, catkr, cates = CATEGORIES.get(cat, ('engine', cat, cat, cat))
        slug = meta.get('slug') or slugify(a['file'])
        # dateModified has to describe the content, and the frontmatter's
        # last_updated: is where that is recorded. This used to read the commit
        # date instead -- see content_date() for what that cost.
        date = content_date(a['path'], meta) or '2026-11-01'
        # datePublished must not move -- it is when the page first existed, and
        # rewriting last_updated: must never be able to restate it.
        published = str(meta.get('published', date))
        index_entries.append((date, slug, cat, catslug, catlabel, catkr, cates, meta))

        en_path = f'{catslug}/{slug}.html'
        altmap = {'en': f'{DOMAIN}/{en_path}'}
        for code, _, prefix in LANGS[1:]:
            if code in a['langs']:
                altmap[code] = f'{DOMAIN}{prefix}/{catslug}/{slug}.html'

        for code, label, prefix in LANGS:
            if code not in a['langs']:
                continue
            raw = clean_md(a['langs'][code])
            title = (meta.get('title') or {}).get(code) or (meta.get('title') or {}).get('en') or slug
            title = re.sub(r'^#+\s*', '', title).strip().strip('"')
            # seo_title keeps the full headline as the H1 while giving the <title>
            # tag something that fits a search result. Falls back to the headline.
            seo_title = ((meta.get('seo_title') or {}).get(code)
                         or (meta.get('seo_title') or {}).get('en') or title)
            seo_title = re.sub(r'^#+\s*', '', str(seo_title)).strip().strip('"')
            # the site name is appended by the template, so budget for it here
            page_title = (seo_title if len(seo_title) + 18 > 60
                          else f'{seo_title} | Car Mod Review')
            body_md = re.sub(r'^#[^\n]*\n', '', raw, count=1).lstrip()
            pre_md = extract_preamble(body_md)
            # The dek must be computed before seo_desc falls back to it: lining
            # the two up the other way round leaves `dek` holding the previous
            # article's opening, so a page with no written description silently
            # ships another page's meta description.
            dek = re.sub(r'\s+', ' ', re.sub(r'[#*_>`]', '', pre_md))[:300].strip()
            # the dek is the opening prose trimmed mid-sentence, which makes a
            # 300-character meta description. Use the written one when present.
            seo_desc = ((meta.get('seo_desc') or {}).get(code)
                        or (meta.get('seo_desc') or {}).get('en') or dek or title)
            seo_desc = re.sub(r'\s+', ' ', str(seo_desc)).strip()
            unver = extract_unverified(body_md)
            words = len(re.findall(r'\w+', body_md))
            mins = max(1, round(words / 220))
            inner = re.sub(r'^#{2,3}\s*(?:What we could not verify|확인하지 못한 것|Lo que no pudimos verificar)[\s\S]*?(?=\n#{2,3}\s|\Z)', '',
                           body_md, flags=re.M | re.I)
            inner = re.sub(r'^\s*###.*?(?=\n)', '', inner, count=1, flags=re.M) if False else inner

            body_html = []
            body_html.append(f'  <div class="kicker">{html.escape(catlabel if code=="en" else (catkr if code=="kr" else cates))}</div>\n')
            body_html.append(f'  <h1>{html.escape(title)}</h1>\n')
            if dek:
                body_html.append(f'  <p class="dek">{html.escape(dek)}</p>\n')
            revised = (f' &middot; {UI[code]["updated"]} {date}'
                       if published != date else '')
            rel = '../' if not prefix else '../../'
            editor_name, editor_role = EDITOR[code]
            body_html.append(f'  <div class="byline">\n'
                             f'    <span class="byline-author">{UI[code]["by"]} '
                             f'<a href="{lang_root(rel, code)}about.html">'
                             f'{html.escape(editor_name)}</a>, '
                             f'{html.escape(editor_role)}</span>\n'
                             f'    <span>{UI[code]["published"]} {published}{revised}</span>\n'
                             f'  </div>\n')
            body_html.append(build_keyfacts(meta, code, rel))
            art_html = md2html(inner, rel)
            art_html = inject_photos(art_html, slug, code, rel,
                                     find_photos(PHOTO_ROOT, slug))
            # After the photographs, so the video lands below them rather than
            # pushing the hero further down the page.
            vid = videos.find_video(slug)
            if vid:
                videos.publish_poster(slug, vid)
                art_html = videos.inject_video(art_html, slug, code, rel, vid)
            # Product shots go into the buy boxes, after the body photographs.
            # Order matters only in that both split the same html; running the
            # product pass second means it sees the body html already settled.
            if code == 'en':
                art_html = product_photos.inject_product_photos(
                    art_html, slug, rel, PRODUCT_ROOT)
            body_html.append(art_html)
            if unver:
                body_html.append(
                    f'\n  <div class="unverified">\n'
                    f'    <h3>{UI[code]["verified"]}</h3>\n'
                    f'    {md2html(unver, rel)}\n'
                    f'  </div>\n')

            body_html.append(build_topics(code, rel, art_html, cat, catlabel, title))
            body_html.append(build_related(code, rel, sidebar_entries, slug, cat))
            body_html.append(build_share(code, altmap[code], title))
            # Only pages that actually carry a video pay for the loader.
            body_html.append(videos.loader_html(bool(vid)))

            canon = altmap[code]
            shots = find_photos(PHOTO_ROOT, slug)
            hero_img = (f'{DOMAIN}/img/photos/{slug}/{os.path.basename(shots[0])}'
                        if shots else None)
            trail = [('Home', f'{DOMAIN}{prefix}/' if prefix else f'{DOMAIN}/'),
                     (catlabel if code == 'en' else cat,
                      f'{DOMAIN}{prefix}/{catslug}/'),
                     (title, canon)]
            jsonld = (article_jsonld(title, seo_desc, canon, published, date,
                                     catlabel if code == 'en' else cat, code, hero_img)
                      + faq_jsonld(extract_faq(inner) if code == 'en' else [])
                      + breadcrumb_jsonld(trail))
            search_items.append({
                'u': canon.replace(DOMAIN, '') or '/',
                't': title,
                'd': seo_desc,
                'c': (catlabel if code == 'en' else (catkr if code == 'kr' else cates)),
                'l': code,
            })
            if code == 'en':
                feed_items.append({'title': title, 'desc': seo_desc,
                                   'url': canon, 'published': published,
                                   'modified': date, 'section': catlabel,
                                   'slug': slug})
            page = render_page(
                lang=code, title=page_title, desc=seo_desc, canonical=canon,
                body_html='\n'.join(body_html), rel=rel,
                jsonld=jsonld, og_type='article', alts=altmap, og_image=hero_img,
                entries=sidebar_entries,
            )
            outdir = os.path.join(OUT, *( ([prefix.strip('/')] if prefix else []) + [catslug] ))
            os.makedirs(outdir, exist_ok=True)
            with open(os.path.join(outdir, f'{slug}.html'), 'w', encoding='utf-8') as f:
                f.write(page)
    print(f'  wrote {len(arts)} articles x {len(LANGS)} langs')

    build_static_pages(index_entries, sidebar_entries, arts)
    build_archive_page(index_entries, sidebar_entries)
    build_category_pages(arts, sidebar_entries)
    build_vehicle_pages(arts, sidebar_entries)
    build_legacy_pages(sidebar_entries)
    build_redirects()
    build_sitemap(arts)
    # The F-150 guide is hand-written HTML that predates the generator, so it
    # never enters feed_items with the rest. It is a published article and the
    # feed is meant to carry every one of them, so it goes in here rather than
    # being the single published guide a subscriber never sees.
    feed_items.append({
        'title': 'Best Cold Air Intake for a 5.0L F-150',
        'desc': 'Roush, SR Performance and aFe compared for the 5.0L F-150, '
                'with CARB status, prices and review counts off the listings.',
        'url': f'{DOMAIN}/cold-air-intakes/best-cold-air-intake-f150-50l.html',
        'published': '2026-10-30', 'modified': '2026-11-14',
        'section': 'Engine'})
    build_feed(feed_items)
    build_search(search_items)


# Pages that moved. GitHub Pages is static and cannot issue a 301, so a page
# that changes its URL would simply 404 for anyone holding the old link. A stub
# at the old path forward to the new one instead.
REDIRECTS = {
    'suspension/silverado-rst-leveling-kit.html': 'leveling-kit-guide.html',
    'kr/suspension/silverado-rst-leveling-kit.html': 'leveling-kit-guide.html',
    # The guides themselves stopped being about one truck. Each of these three
    # is a URL that has been public and indexed, so it gets a stub rather than
    # a 404. The targets carry the new slug; the category path is unchanged.
    'suspension/silverado-leveling-kit.html': 'leveling-kit-guide.html',
    'kr/suspension/silverado-leveling-kit.html': 'leveling-kit-guide.html',
    'es/suspension/silverado-leveling-kit.html': 'leveling-kit-guide.html',
    'engine/silverado-27-turbomax-cold-air-intake.html':
        'turbo-four-cold-air-intake.html',
    'kr/engine/silverado-27-turbomax-cold-air-intake.html':
        'turbo-four-cold-air-intake.html',
    'es/engine/silverado-27-turbomax-cold-air-intake.html':
        'turbo-four-cold-air-intake.html',
    'wheels-tires/silverado-4x4-tire-buying-guide.html':
        '4x4-tire-buying-guide.html',
    'kr/wheels-tires/silverado-4x4-tire-buying-guide.html':
        '4x4-tire-buying-guide.html',
    'es/wheels-tires/silverado-4x4-tire-buying-guide.html':
        '4x4-tire-buying-guide.html',
}

# Moves that change directory as well as filename. Kept separate from REDIRECTS
# because every value in that table is a bare filename joined onto the old
# path's own directory ("the category path is unchanged"), and a 'towing/...'
# value there would be joined into engine/towing/... and 404. Values here are
# site-root-relative, which is what the stub's canonical needs anyway.
CROSS_REDIRECTS = {
    # Towing gained its own hub (see CATEGORIES). These two were published and
    # indexed at /engine/ because the category had no table entry, so each needs
    # a stub from its old path. The third towing guide was written after the fix
    # and was never published at /engine/, so it correctly has no stub here --
    # listing one would create a redirect for a URL that never existed.
    'engine/towing-listings-two-spec-fields.html':
        'towing/towing-listings-two-spec-fields.html',
    'engine/hitch-rattle-which-fix-silverado.html':
        'towing/hitch-rattle-which-fix-silverado.html',
}


def retired_vehicle_redirects():
    """Stubs for vehicle hubs whose slug no longer exists.

    vehicles.py replaced `sports-car`, `sedan` and `general` with a size ladder.
    Those three URLs were live, in the sitemap and internally linked for as long
    as the axis has shipped, so deleting them would 404 a reader and hand a
    crawler three dead hub URLs at once. Each gets a stub to its successor.

    Generated from vehicles.RETIRED rather than added to REDIRECTS by hand,
    because a hand-written entry is a thing the next person has to remember:
    the mapping already has to exist for the taxonomy to make sense, so it is
    the right place for the redirect to come from.
    """
    return {f'{old}/index.html': f'{new}/index.html'
            for old, new in vehicles.RETIRED.items()}


def build_redirects():
    """Emit meta-refresh stubs for URLs that have moved.

    Three sources, all resolved to a path relative to the site root before
    anything is written:

      * REDIRECTS            -- slugs that were renamed, same directory
      * CROSS_REDIRECTS      -- moves that change directory too, values
                                 site-root-relative
      * retired_vehicle_redirects -- vehicle hubs from the old taxonomy, one
                                 stub each, to whichever size class absorbed them
      * retired_lang_redirects -- every URL the previous build published under a
                                 retired language prefix, mapped to its English
                                 twin. Generated, so retiring a language cannot
                                 strand a URL somebody forgot to list.

    The first version of this wrote the refresh target verbatim, which was fine
    while every target was a bare filename in the same directory. Retired
    language targets are not: /kr/exhaust/index.html has to point at
    /exhaust/index.html, two levels up, and writing "exhaust/index.html" asked
    the browser for /kr/exhaust/exhaust/index.html -- a 404 that looked like a
    working stub in the markup. Both the link and the canonical are now computed
    from the stub's own depth.
    """
    # old site path -> new site path, both relative to the output root
    moves = {old: os.path.join(os.path.dirname(old), new)
             for old, new in REDIRECTS.items()}
    moves.update(CROSS_REDIRECTS)
    moves.update(retired_vehicle_redirects())
    moves.update(retired_lang_redirects)

    for old, new in moves.items():
        dst = os.path.join(OUT, old)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        href = os.path.relpath(new, os.path.dirname(old) or '.')
        full = f'{DOMAIN}/{new}'
        # Canonical must agree with the target page's own canonical, or the stub
        # asserts a different preferred URL than the page it points at. Every
        # real page canonicalises "/" rather than "/index.html" (see the note in
        # render_page: both serve identical bytes, and the pair shows up in
        # Search Console as "Duplicate, Google chose different canonical"). A
        # stub that named /index.html would hand Google a URL the site itself
        # says is not the canonical one.
        if full.endswith('/index.html'):
            full = full[:-len('index.html')]
        open(dst, 'w', encoding='utf-8').write(
            f'<!DOCTYPE html>\n<html lang="en">\n<head>\n'
            f'<meta charset="UTF-8">\n'
            f'<title>Moved</title>\n'
            f'<meta name="robots" content="noindex, follow">\n'
            f'<link rel="canonical" href="{full}">\n'
            f'<meta http-equiv="refresh" content="0; url={href}">\n'
            f'</head>\n<body>\n'
            f'<p>This guide moved to <a href="{full}">{full}</a>.</p>\n'
            f'</body>\n</html>\n'
        )
    n = len(moves)
    print(f'  redirects: {n} stub(s)'
          + (f' ({len(retired_lang_redirects)} retired language)'
             if retired_lang_redirects else ''))


# Filled by inventory_retired_langs() before build_redirects() runs.
retired_lang_redirects = {}


def _follow_stub(path):
    """Resolve a stub to the real page it points at, or None if it is real.

    Retiring a language happens in one build, but the hand-kept REDIRECTS above
    means some of the previous build's pages were already stubs. Copying those
    as targets would give /kr/x -> /y -> /z: two hops, and a canonical that
    names a redirect. Follow the chain to whatever actually has content.
    """
    seen = set()
    while path not in seen:
        seen.add(path)
        p = os.path.join(OUT, path)
        if not os.path.exists(p):
            return None
        m = re.search(r'http-equiv="refresh" content="0; url=([^"]+)"',
                      open(p, encoding='utf-8').read())
        if not m:
            return path
        path = os.path.normpath(
            os.path.join(os.path.dirname(path), m.group(1))).replace(os.sep, '/')
    return None


def inventory_retired_langs():
    """Stub every page under a retired language prefix to its English twin.

    Read from the previous build's output rather than from a list, because a
    list is exactly what goes stale. Every page under /kr/ and /es/ has an
    English counterpart at the same path minus the prefix; that is checked
    rather than assumed, so a page with no twin is reported instead of being
    redirected into a 404.

    Runs before the rmtree, because it reads docs/. A clean clone has no docs/
    and so nothing already indexed to preserve -- an empty dict is correct
    there, not a failure.
    """
    retired_lang_redirects.clear()
    missing = []
    for _, prefix in RETIRED_LANGS:
        lang = prefix.strip('/')
        root = os.path.join(OUT, lang)
        if not os.path.isdir(root):
            continue
        for dirpath, _, files in os.walk(root):
            for f in files:
                if not f.endswith('.html'):
                    continue
                stem = os.path.relpath(os.path.join(dirpath, f), root)
                target = _follow_stub(stem.replace(os.sep, '/'))
                # Only a genuinely unresolvable target is a problem. The English
                # twin's path is normally identical to the stem minus the
                # language prefix -- /kr/about.html -> about.html -- so an
                # earlier version that compared target to stem flagged every
                # correct redirect as missing and stubbed only the handful that
                # chained through REDIRECTS.
                if not target:
                    missing.append(f'{prefix}/{stem}')
                    continue
                retired_lang_redirects[f'{lang}/{stem}'.replace(os.sep, '/')] = target
    if retired_lang_redirects:
        print(f'  retired languages: {len(retired_lang_redirects)} url(s) stubbed')
    if missing:
        print(f'  ! retired url(s) with no English twin: {len(missing)}')
        for m in missing[:5]:
            print(f'      {m}')


def build_legacy_pages(sidebar_entries=None):
    """Carry the hand-written pages that predate this generator forward verbatim.

    These are real published articles, not generated output; rmtree at the top
    of build() would otherwise delete them. The F-150 guide also gets the intake
    diagram spliced in, since it predates the figure pipeline.

    The F-150 page used to be read from `_prev_docs/`, which is gitignored and
    has never been committed. A fresh clone therefore had no copy of it, this
    function silently skipped (`continue` below), and the page simply vanished
    -- along with the methodology page, which is read from the same directory.
    So the file a reader sees could not be rebuilt from the repo at all, and an
    edit to it could not be committed either: docs/ is wiped by rmtree before
    every build. It now lives in `content/legacy/`, which IS tracked, and
    `_prev_docs/` is only a fallback for a checkout that predates the move.
    """
    prev = os.path.join(ROOT, '_prev_docs')
    tracked = os.path.join(ROOT, 'content', 'legacy')
    legacy = [('cold-air-intakes/best-cold-air-intake-f150-50l.html',
               'f150-50l-intake.src.html'),
              ('cold-air-intakes/index.html', 'cold-air-intakes-hub.src.html')]
    n = 0
    for relp, tracked_name in legacy:
        candidates = [os.path.join(tracked, tracked_name)] if tracked_name else []
        candidates.append(os.path.join(prev, relp))
        src = next((c for c in candidates if c and os.path.exists(c)), None)
        if not src:
            continue
        dst = os.path.join(OUT, relp)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        txt = open(src, encoding='utf-8').read()
        if relp.endswith('best-cold-air-intake-f150-50l.html'):
            shots = find_photos(PHOTO_ROOT, 'cold-air-intake-guide')
            if shots:
                fig = photo_html(shots[:1], 'cold-air-intake-guide', 'en', '../')
                txt = txt.replace('  <h2>The short answer</h2>',
                                  fig + '  <h2>The short answer</h2>', 1)
            # The same rule the generated articles follow: the photograph next
            # to a price is a photograph of that product. This page bypasses
            # render_article, so without this it is the one page on the site
            # whose buy boxes carry no picture.
            txt = product_photos.inject_product_photos(
                txt, 'legacy-f150-intake', '../', PRODUCT_ROOT)
        else:
            # The legacy hub had no photograph and no way to get one, since it
            # is carried across verbatim rather than generated. It is the only
            # remaining page above the post list that was pure text, so it gets
            # the same listing shot its own guide uses for its first pick.
            fig = hub_product_photo(['legacy-f150-intake'], '../')
            if fig:
                txt = txt.replace('  <ul class="post-list">',
                                  fig + '  <ul class="post-list">', 1)
        # these pages predate the generator and carry their own stale affiliate
        # note and reading-time byline. Strip them, then re-add a disclosure
        # below only if the page actually links to a retailer -- the old text
        # made claims about commission that were not true.
        txt = re.sub(r'\s*<div class="disclosure">.*?</div>\s*', '\n', txt, flags=re.S)
        txt = re.sub(r'\s*<p[^>]*>\s*<strong>Affiliate note:</strong>.*?</p>\s*', '\n', txt, flags=re.S)
        txt = re.sub(r'\s*<p[^>]*>\s*We earn commissions?[^<]*</p>\s*', '\n', txt, flags=re.S)
        txt = re.sub(r'\s*<span>\d+\s+min read</span>', '', txt)
        # These pages hard-code ../style.css; they were written before the
        # generator fingerprinted the URL. Left alone, the two legacy pages --
        # one of which is the F-150 guide Google actually indexed -- would keep
        # loading whatever CSS the reader cached hours ago.
        txt = txt.replace('href="../style.css"',
                          f'href="../style.css?v={css_version()}"')
        # These two carry a hand-written footer, so they miss every footer
        # change the generator makes. They are also the pages Google has
        # actually indexed, so leaving them without the social link puts it
        # everywhere except where the traffic is.
        # The commission-claim strip above runs first and leaves this line
        # unindented, so match it without a leading-whitespace prefix.
        txt = txt.replace(
            '<p><a href="../methodology.html">How we pick products</a></p>',
            '<p><a href="../methodology.html">How we pick products</a></p>\n'
            + foot_social_html(''), 1)

        # The legacy pages were written before there was a named editor, so the
        # byline says only "Published <date>" and the JSON-LD credits the
        # Organization as author. Every generated article credits the Person.
        # Two different authors on one site is a contradiction a search engine
        # has to resolve by trusting neither, so bring the old page in line.
        if relp.endswith('best-cold-air-intake-f150-50l.html'):
            name, role = EDITOR['en']
            txt = txt.replace(
                '  <div class="byline">\n'
                '    <span>Published 30 October 2026</span>\n'
                '    <span>14 products compared</span>\n'
                '  </div>',
                '  <div class="byline">\n'
                f'    <span class="byline-author">{UI["en"]["by"]} '
                f'<a href="../about.html">{html.escape(name)}</a>, '
                f'{html.escape(role)}</span>\n'
                '    <span>Published 30 October 2026</span>\n'
                '    <span>14 products compared</span>\n'
                '  </div>', 1)
            txt = txt.replace(
                '"author": {\n        "@id": "https://carmodreview.com/#org"\n      },',
                '"author": {\n        "@type": "Person",\n'
                f'        "name": "{name}",\n'
                '        "url": "https://carmodreview.com/about.html"\n      },', 1)
            # and give it the same related block the generated articles get, or
            # it stays the one page with no route to its siblings
            rel_html = build_related('en', '../', sidebar_entries,
                                     'cold-air-intake', 'Engine')
            if rel_html:
                art = re.search(r'<article[^>]*>.*?</article>', txt, re.S)
                topics = build_topics('en', '../',
                                      art.group(0) if art else txt,
                                      'cold-air-intake', 'Engine & Intake', '')
                txt = txt.replace('</article>', topics + rel_html + '</article>', 1)

            # The same FAQ the generated articles carry. This page is hand-
            # written HTML rather than markdown, so the questions go in as HTML
            # and the FAQPage JSON-LD is built from the same list -- Google
            # penalises a FAQPage whose questions are not visible on the page,
            # so the two must be generated from one source rather than typed
            # twice. Every answer below is a sentence this page already makes;
            # nothing new is claimed here.
            legacy_faq = [
                ('What is the best cold air intake for a 5.0L F-150?',
                 'Best all-round is the Roush, around $430: CARB-legal, 4.7 '
                 'stars over 770 ratings, and the longest track record on '
                 'this platform. Best value is the SR Performance at around '
                 '$150, a third of the price and rated slightly higher, though '
                 'you give up brand resale and some fit-and-finish polish.'),
                ('Does a cold air intake add horsepower to a 5.0L F-150?',
                 'An intake on a modern, factory-tuned truck typically '
                 'produces a gain in the low single digits at the wheels, and '
                 'the gain tends to be larger at high RPM than where you '
                 'actually drive. What is reliably real is the sound. We found '
                 'no dyno sheet published alongside these specific listings and '
                 'we did not run one, so we print no horsepower number.'),
                ('Is a cold air intake legal in California?',
                 'Only the Roush listing we checked states an exemption '
                 'outright. If smog inspection matters where you live, that '
                 'single fact outweighs every other consideration on this '
                 'page. For the other products, CARB status is listed as "not '
                 'stated" rather than "not legal" &mdash; absence of a stated '
                 'executive order number is not proof either way, but a part '
                 'without a CARB EO will fail a California smog visual '
                 'inspection.'),
                ('Will these intakes fit my F-150?',
                 'Only if year and engine both match. The 2015&ndash;2020 and '
                 '2021&ndash;2026 trucks take different parts &mdash; confirm '
                 'from the sticker in the driver\'s door jamb &mdash; and the '
                 '5.0L V8, 2.7L EcoBoost and 3.5L EcoBoost take different '
                 'intakes. Several products in the comparison table look '
                 'identical and are not interchangeable.'),
            ]
            faq_html = ('\n  <h2>Frequently asked questions</h2>\n'
                        + ''.join(
                            f'  <p><strong>{html.escape(q)}</strong></p>\n'
                            f'  <p>{a}</p>\n'
                            for q, a in legacy_faq))
            txt = txt.replace('</article>', faq_html + '</article>', 1)
            faq_ld = ('<script type="application/ld+json">\n' + json.dumps({
                '@context': 'https://schema.org',
                '@type': 'FAQPage',
                'mainEntity': [
                    {'@type': 'Question', 'name': q,
                     'acceptedAnswer': {
                         '@type': 'Answer',
                         'text': html.unescape(re.sub(r'<[^>]+>', '', a))}}
                    for q, a in legacy_faq],
            }, ensure_ascii=False, indent=2) + '\n</script>')
            txt = txt.replace('</head>', faq_ld + '\n</head>', 1)

        # affiliate tagging and the matching disclosure, for pages that bypass
        # render_page and so never pass through action()
        txt = tag_affiliate_links(txt, relp)
        disc = build_disclosure('en', '../', txt)
        if disc:
            txt = txt.replace('<main class="wrap">',
                              f'<main class="wrap">\n{disc}', 1)
        assert_disclosure(txt, relp)

        open(dst, 'w', encoding='utf-8').write(inject_analytics(txt))
        n += 1
    if n:
        print(f'  carried forward {n} legacy page(s)')


def build_static_pages(index_entries, sidebar_entries=None, arts=None):
    """homepage, about, methodology, contact, legal x3, 404"""
    meta_about, body_about = read_doc(os.path.join(SRC, 'about-us.md'))
    langs_about, _ = split_langs(body_about)
    meta_home, body_home = read_doc(os.path.join(SRC, 'homepage.md'))
    langs_home, _ = split_langs(body_home)

    for code, label, prefix in LANGS:
        rel = '../' if prefix else ''
        # The canonical is the bare root, not /index.html. GitHub Pages serves
        # identical bytes from both, which makes them duplicates, and Google
        # reports the pair as "Duplicate, Google chose different canonical"
        # rather than merging cleanly. Pointing every signal at "/" makes the
        # choice unambiguous. The og:url and sitemap follow the same URL.
        alts = {'en': f'{DOMAIN}/'}
        for c, _, p in LANGS[1:]:
            alts[c] = f'{DOMAIN}{p}/index.html'
        if code in langs_home:
            md = clean_md(langs_home[code])
            # the dek is the first blockquote-ish bold line
            title = 'Car Mod Review'
            body = md2html(md, rel)
            # No homepage photography. The three stock shots that used to sit
            # here were generic pickups on dirt roads -- a reference vehicle in
            # everything but name, captioned with a description of the stock
            # photo rather than anything about a part. On a site whose whole
            # claim is that every picture shows the actual component, a
            # decorative truck was the thing working against it. The call stays
            # so that dropping real photos into content/photos/home/ still
            # places them; with nothing on disk it is a no-op.
            body = inject_photos(body, 'home', code, rel,
                                 find_photos(PHOTO_ROOT, 'home'))
            # The .home-hero scoping that used to be here capped the homepage
            # photograph so it did not push the lead block off screen. That
            # photograph is gone; if one is ever added back it will need the cap
            # again, and the measurement to check it against was 798px on an
            # 807px viewport.
            # The newest guide goes above the fold. It sits directly after the
            # site's one-line description and before the "Browse guides" links,
            # which is the first place it can go without pushing the h1 down:
            # putting it after the <hr> worked but landed at 798px on an 807px
            # screen, so the title cleared the fold by nine pixels and nothing
            # else did. Anchor on the dek paragraph, falling back to the first
            # <hr> and then the end of the body, so the guide stays on the page
            # if the homepage copy is rewritten.
            lead = featured_html(index_entries, code, rel)
            if lead:
                dek = re.search(r'<p><a href="#guides">[^<]*(?:<[^>]+>[^<]*)*?</p>\s*', body)
                if dek:
                    body = body[:dek.start()] + lead + body[dek.start():]
                elif '<hr>' in body:
                    body = body.replace('<hr>', '<hr>\n' + lead, 1)
                else:
                    body = body + lead
            # The product rail goes between the newest-guide block and the
            # "Browse guides" line: high enough to be seen, low enough not to
            # push the h1 or the lead below the fold.
            strip = homepage_strip_html(index_entries, rel)
            if strip:
                if '<hr>' in body:
                    body = body.replace('<hr>', strip + '<hr>', 1)
                else:
                    body = strip + body
            body_with_lead = body + '\n' + index_list_html(index_entries, code, rel)
            page = render_page(
                lang=code, title=title if code != 'en' else
                # 50 characters. The old wording ran to 63, and Google cuts the
                # tail around 60 -- which threw away "Against the Specs", the one
                # phrase that says what this site does differently from every
                # other parts blog. "Spec-Checked" keeps that claim inside the
                # limit instead of shortening it away.
                'Car Mod Review — Car and Truck Parts, Spec-Checked',
                desc='Car and truck parts guides built from published specifications: '
                     'fitment, sound, tuning and braking, with every source named. '
                     'No invented numbers.',
                canonical=alts[code], body_html=body_with_lead,
                rel=rel, alts=alts, entries=index_entries)
            d = os.path.join(OUT, prefix.strip('/')) if prefix else OUT
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page)

        if code in langs_about:
            md = clean_md(langs_about[code])
            page = render_page(
                lang=code, title=('About CarModReview' if code == 'en'
                                  else '소개 | Car Mod Review' if code == 'kr'
                                  else 'Sobre CarModReview'),
                desc={'en': 'Who writes CarModReview, how a guide gets written, and what '
                             'this site will not do.',
                      'kr': 'CarModReview를 누가 쓰는지, 가이드가 어떻게 만들어지는지, '
                            '그리고 이 사이트가 하지 않는 것.',
                      'es': 'Quién escribe CarModReview, cómo se escribe una guía y lo que '
                            'este sitio no hace.'}[code],
                canonical=f'{DOMAIN}{prefix}/about.html',
                body_html=md2html(md, rel), rel=rel, entries=sidebar_entries,
                # English only. These pointed at /kr/ and /es/ pages that are
                # no longer built, which is a hreflang pair advertising a 404.
                alts={'en': f'{DOMAIN}/about.html'})
            d = os.path.join(OUT, prefix.strip('/')) if prefix else OUT
            open(os.path.join(d, 'about.html'), 'w', encoding='utf-8').write(page)

    # methodology (existing hand-written page, re-emitted with new nav)
    # Tracked source first, _prev_docs as fallback -- same reason as
    # build_legacy_pages(): the gitignored copy does not exist in a fresh clone,
    # and this page was silently skipped there too.
    old = os.path.join(ROOT, 'content', 'legacy', 'methodology.src.html')
    if not os.path.exists(old):
        old = os.path.join(ROOT, '_prev_docs', 'methodology.html')
    if os.path.exists(old):
        txt = open(old, encoding='utf-8').read()
        m = re.search(r'<article>(.*?)</article>', txt, re.S)
        if m:
            inner = m.group(1)
            inner = re.sub(r'</?article>', '', inner)
            # the money section belongs on a page about funding, and there is no
            # longer one; how products get picked is the whole subject here
            inner = re.sub(r'\s*<h2>How we make money.*?(?=<h2)', '\n\n  ', inner,
                           flags=re.S)
            # Photographs, because this is six screens of unbroken prose about
            # method -- the driest page on the site and the one that most needs
            # something to stop the eye. They are borrowed from the guides,
            # not new: each is a real component photograph already licensed and
            # captioned, shown beside the section it illustrates (a laptop
            # reading data next to how reviews are collected, a torque
            # measurement next to how claims get checked). The caption always
            # describes what is actually in frame, so none of them is standing
            # in as proof of work we did not do.
            photo_blocks = {
                'What we actually do':
                    ('ecu-tuning-explained', '02-10490631'),
                'The three rankings':
                    ('wheels-buying-guide', '03-5504082'),
                "What we won't do":
                    ('brake-pads-rotors-guide', '04-6870299'),
                'Corrections':
                    ('cold-air-intake-guide', '04-11074558'),
            }
            for heading, (ph_slug, stem) in photo_blocks.items():
                src = os.path.join(PHOTO_ROOT, ph_slug, stem + '.jpg')
                if not os.path.exists(src):
                    continue
                fig = photos.photo_html([src], ph_slug, 'en', '')
                # Place the figure just before the heading it belongs to, so it
                # closes the previous section rather than opening the next one.
                pat = re.compile(r'(\s*<h2>' + re.escape(heading) + r'</h2>)')
                if pat.search(inner):
                    inner = pat.sub(fig + r'\1', inner, count=1)
            # The first entry lands directly after the dek, because "What we
            # actually do" is the first heading on the page. A photograph
            # wedged between the standfirst and the opening section reads as a
            # mistake -- the dek belongs to the title. Pull that one out and
            # make it a hero above the dek instead, which is where every article
            # on the site puts its lead photo.
            lead_fig = ''
            m_lead = re.search(r'\n\s*<figure class="fig fig--photo">.*?</figure>', inner, re.S)
            if m_lead and m_lead.start() < inner.find('<h2>'):
                lead_fig = m_lead.group(0)
                inner = inner[:m_lead.start()] + inner[m_lead.end():]
                lead_fig = lead_fig.replace('class="fig fig--photo"',
                                            'class="fig fig--photo fig--hero"', 1)
            if lead_fig:
                inner = re.sub(r'(<p class="dek">.*?</p>)',
                               r'\1' + lead_fig, inner, count=1, flags=re.S)
            page = render_page(
                lang='en', title='How we pick products | Car Mod Review',
                desc='Our selection method: how products are compared, ranked and sourced.',
                canonical=f'{DOMAIN}/methodology.html', body_html=inner, rel='',
                entries=sidebar_entries)
            open(os.path.join(OUT, 'methodology.html'), 'w', encoding='utf-8').write(page)

    # The dataset page. Every number on it is computed from content/reviews/,
    # the same JSON the guides quote, so it cannot drift from what the articles
    # say. That is the point of publishing it: a table a reader can check
    # against the guides is a citation, and a citation is the only kind of
    # link-earning asset this site can produce without pretending to be
    # somebody's forum friend.
    build_dataset_page(sidebar_entries, arts)

    # legal pages x3 languages. The affiliate disclosure is published now that
    # the footer links to it; its body states the true current status (no paid
    # relationships yet) rather than the participation list it used to claim.
    for fn, slug in (('privacy-policy.md', 'privacy-policy'),
                     ('terms-of-service.md', 'terms-of-service')):
        meta, body = read_doc(os.path.join(SRC, 'legal', fn))
        langs, _ = split_langs(body)
        os.makedirs(os.path.join(OUT, 'legal'), exist_ok=True)
        for code, label, prefix in LANGS:
            if code not in langs:
                continue
            md = clean_md(langs[code])
            # these pages get their own <h1> below; drop any heading the
            # source carries (the shared trilingual one, or a per-language one),
            # but leave the "Last updated" line that follows it in place
            md = re.sub(r'^#[ \t]+[^\n]*\n?', '', md, count=1).strip()
            title = {('privacy-policy', 'en'): 'Privacy Policy',
                     ('privacy-policy', 'kr'): '개인정보 처리방침',
                     ('privacy-policy', 'es'): 'Política de privacidad',
                     ('terms-of-service', 'en'): 'Terms of Service',
                     ('terms-of-service', 'kr'): '이용약관',
                     ('terms-of-service', 'es'): 'Términos del servicio'}[(slug, code)]
            # English only; see the note on the about page above.
            alts = {'en': f'{DOMAIN}/legal/{slug}.html'}
            legal_desc = {
                ('privacy-policy', 'en'): 'What data Car Mod Review collects, how analytics are '
                    'handled, and how to request deletion.',
                ('privacy-policy', 'kr'): 'Car Mod Review가 수집하는 데이터, 분석 도구와 제휴 링크 처리 방식, 삭제 요청 방법.',
                ('privacy-policy', 'es'): 'Qué datos recoge Car Mod Review, cómo se manejan las '
                    'analíticas y los enlaces de afiliado, y cómo solicitar su eliminación.',
                ('terms-of-service', 'en'): 'The terms that govern use of Car Mod Review: '
                    'accuracy, liability, external links and third-party platforms.',
                ('terms-of-service', 'kr'): 'Car Mod Review 이용에 적용되는 정확성, 책임의 한계, '
                    '외부 링크 및 제3자 플랫폼 관련 약관입니다.',
                ('terms-of-service', 'es'): 'Los términos que rigen el uso de Car Mod Review: '
                    'exactitud, responsabilidad, enlaces externos y plataformas de terceros.',
            }.get((slug, code), title)
            page = render_page(
                lang=code, title=f'{title} | Car Mod Review',
                desc=legal_desc, canonical=alts[code],
                body_html=stamp_email(f'  <h1>{html.escape(title)}</h1>\n'
                                      + md2html(md, '../../' if prefix else '../')),
                rel='../../' if prefix else '../', alts=alts, og_type='article',
                entries=sidebar_entries)
            d = os.path.join(OUT, *( ([prefix.strip('/')] if prefix else []) + ['legal'] ))
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, f'{slug}.html'), 'w', encoding='utf-8').write(page)

    # contact. The terms page used to be hardcoded right here; it lives in
    # content/legal/terms-of-service.md now, beside the other two legal pages,
    # because it grew the same trilingual body they have and a second copy in
    # this function is exactly how the two drift apart.
    contact_inner = """
  <h1>Contact</h1>
  <p class="dek">One person reads this inbox. Expect a reply within a few days,
  sooner if you are correcting something we got wrong.</p>
  <div class="callout">
    <div class="callout-title">Corrections first</div>
    <p>If a spec on this site is wrong, tell us which page and what the correct
    number is. Corrections get priority over everything else, and we will publish
    the fix with a note.</p>
  </div>
  <p><strong>Email:</strong> <a href="mailto:{email}">{email}</a></p>
  <p><strong>Products / PR:</strong> we do not accept paid placement. If you want a part
  considered for a guide, send the published specs and the manufacturer documentation,
  not a press release.</p>
  <p><strong>Partnerships:</strong> same address, subject line "partnership".</p>
"""
    page = render_page(lang='en', title='Contact | Car Mod Review',
                       desc='How to reach Car Mod Review, how corrections are handled, '
                            'and why we do not accept paid placement.',
                       canonical=f'{DOMAIN}/contact.html',
                       body_html=stamp_email(contact_inner), rel='',
                       entries=sidebar_entries)
    open(os.path.join(OUT, 'contact.html'), 'w', encoding='utf-8').write(page)

    # a 404 has nothing to index and nothing to rank; letting it be indexed
    # puts a dead URL in the results for the brand name
    nf = render_page(lang='en', title='Page not found | Car Mod Review',
                     desc='That page does not exist. Browse the guides index instead.',
                     canonical=f'{DOMAIN}/404.html', robots='noindex, follow',
                     body_html='  <h1>Not found</h1>\n  <p>That page does not exist. '
                               '<a href="index.html">Start from the homepage</a>.</p>', rel='',
                     entries=sidebar_entries)
    open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(nf)
    print('  wrote static pages')


def featured_html(index_entries, code, rel):
    """The newest guide, as a lead block at the top of the homepage.

    Sorting the lists correctly was only half of the job. The newest guide still
    sat below the hero photograph and four paragraphs about how the site works,
    so a reader who came to see what is new had to scroll past the site's own
    introduction to find it. This puts it directly under the site title.

    Uses the same key as the sidebar and the index, so the three can never
    disagree about which guide is newest.
    """
    field = {'en': 1, 'kr': 2, 'es': 3}[code]
    rows = [e for e in index_entries
            if code in (e[7].get('langs_all') or set())]
    if not rows:
        return ''
    date, slug, cat, cs, cl, ck, ce, meta = sorted(
        rows,
        key=lambda e: (str(e[7].get('published') or ''), e[0], e[1]),
        reverse=True)[0]
    title = ((meta.get('title') or {}).get(code)
             or (meta.get('title') or {}).get('en') or slug)
    title = re.sub(r'^#+\s*', '', title).strip().strip('"')
    desc = ((meta.get('seo_desc') or {}).get(code)
            or (meta.get('seo_desc') or {}).get('en') or '')
    desc = re.sub(r'\s+', ' ', str(desc)).strip()
    catlabel = (cl, ck, ce)[field - 1]
    pub = str(meta.get('published') or date)
    try:
        pretty = datetime.datetime.strptime(pub, '%Y-%m-%d').strftime('%d %B %Y').lstrip('0')
    except ValueError:
        pretty = pub
    kicker = {'en': 'Latest guide', 'kr': '최신 가이드', 'es': 'Última guía'}[code]
    out = ['\n  <section class="lead">\n',
           f'    <p class="lead-kicker">{html.escape(kicker)}</p>\n',
           f'    <h2 class="lead-title"><a href="{rel}{cs}/{slug}.html">'
           f'{html.escape(title)}</a></h2>\n']
    if desc:
        out.append(f'    <p class="lead-desc">{html.escape(desc)}</p>\n')
    out.append(f'    <p class="lead-meta"><time datetime="{html.escape(pub)}">'
               f'{html.escape(pretty)}</time> · {html.escape(catlabel)}</p>\n')
    out.append('  </section>\n')
    return ''.join(out)


def _strip_label(name):
    """Product name with its trailing fitment removed, for a tile caption.

    The fitment is the most useful half of these names on a product page and
    the least useful half on a 168px tile, where "…(19-26 2.7L Silverado
    1500)" would take three lines and push the guide label out of the card.
    It stays in the alt text, which is where a search engine and a screen
    reader look for it.
    """
    return re.sub(r'\s*\([^()]*\)\s*$', '', name).strip() or name


def hub_product_photo(slugs, rel):
    """A listing photograph for a hub that has no body photography of its own.

    Only used when category_photo() found nothing. Two hubs were bare -- no
    image at all above the post list -- because their articles' photography is
    of the products themselves rather than of a car. The tonneau guide is the
    clearest case: the entire subject is four specific covers, so the honest
    picture of it is one of those covers, exactly as the buy box on the guide
    shows it.
    """
    for slug in slugs:
        for finder in (product_photos._shots, product_photos._sku_shots):
            found = finder(PRODUCT_ROOT, slug)
            if not found:
                continue
            img = (found[min(found)] if isinstance(next(iter(found)), int)
                   else found[sorted(found)[0]])
            alt = product_photos._alt_for(img, slug)
            return (f'  <div class="pick-photo">'
                    f'<img src="{rel}img/products/{slug}/{os.path.basename(img)}" '
                    f'alt="{html.escape(alt)}" loading="lazy" decoding="async">'
                    f'</div>\n')
    return ''


def publish_card_thumbs(arts):
    """Write a 3:2 card thumbnail per guide under docs/img/cards/. Returns count.

    Built from docs/img/photos (the published 1200px file), not from content/,
    so the card and the article hero are always the same photograph and there is
    no second decode of the originals. A guide with no photography gets no card
    image; the card then renders as text only rather than borrowing a stock
    picture, which is the same rule the article bodies follow.
    """
    n = 0
    for a in arts:
        slug = a['meta'].get('slug') or slugify(a['file'])
        shots = photos.find_photos(PHOTO_ROOT, slug)
        if not shots:
            continue
        src = os.path.join(OUT, 'img', 'photos',
                           os.path.relpath(shots[0], PHOTO_ROOT))
        dst = os.path.join(OUT, 'img', 'cards', slug,
                           os.path.splitext(os.path.basename(src))[0] + '.jpg')
        if photos.card_thumb(src, dst):
            n += 1
    return n


def card_thumb_url(slug, rel):
    """Public URL of a guide's card image, or '' when it has none.

    Checked against the published tree rather than assumed: a guide whose
    photograph failed to copy must lose its card image, not ship a broken <img>.

    Falls back to the guide's own product photograph. Six of the newest guides
    have no body photography -- the 0-60 comparisons are about published figures
    rather than about a car someone photographed, and the Silverado headers
    guide is about a listing -- and without this the three sections they lead
    would open with a hole where every other card has a picture. The product
    shots are real photographs of the exact part each guide recommends, which is
    the same standard the homepage rail and the category hubs already hold to,
    and the card crops them to 3:2 with object-fit: cover.
    """
    d = os.path.join(OUT, 'img', 'cards', slug)
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.lower().endswith('.jpg'):
                return f'{rel}img/cards/{slug}/{f}'
    p = os.path.join(OUT, 'img', 'products', slug)
    if os.path.isdir(p):
        for f in sorted(os.listdir(p)):
            if f.lower().endswith(('.webp', '.jpg', '.jpeg', '.png')):
                return f'{rel}img/products/{slug}/{f}'
    return ''


def homepage_strip_html(index_entries, rel, limit=8):
    """A rail of real product photographs across the top of the homepage.

    The homepage carried no images at all after the three stock pickup shots
    were removed in 6ef8528: they were generic trucks on dirt roads, captioned
    with a description of the photograph rather than of any part, and on a site
    whose whole claim is that every picture shows the actual component they
    worked against it. Rather than reintroduce a reference vehicle, this uses
    the photography that already exists and is already verified -- the listing
    shots fetched for the buy boxes, each one tied to the exact product its
    guide recommends.

    One tile per category, from each category's newest guide that has a photo,
    so the rail shows an intake box beside wheels, a levelling spacer and a
    brake kit instead of eight variations on one part. Every tile links to the
    guide it came from.
    """
    rows = [e for e in index_entries
            if 'en' in (e[7].get('langs_all') or set())]
    by_cat = {}
    for e in sorted(rows,
                    key=lambda e: (str(e[7].get('published') or ''), e[0], e[1]),
                    reverse=True):
        by_cat.setdefault(e[3], []).append(e)

    tiles = []
    for catslug, catlabel, _kr, _es in CATEGORIES.values():
        for _date, slug, _cat, cs, cl, _ck, _ce, meta in by_cat.get(catslug, []):
            # Two keying conventions exist and both have to be tried: most
            # guides number their photos by pick-block position (01-<sku>),
            # but the tonneau and electrical guides write bare buy links and
            # key theirs by listing sku (sku-<sku>). Reading only the first
            # dropped both of those categories out of the rail.
            shots = product_photos._shots(PRODUCT_ROOT, slug)
            if shots:
                img = shots[min(shots)]
            else:
                by_sku = product_photos._sku_shots(PRODUCT_ROOT, slug)
                if not by_sku:
                    continue
                img = by_sku[sorted(by_sku)[0]]
            name = product_photos._alt_for(img, cl)
            title = ((meta.get('title') or {}).get('en') or slug)
            title = re.sub(r'^#+\s*', '', title).strip().strip('"')
            size = photos._dimensions(photos._published_path(img))
            dims = (f' width="{size[0]}" height="{size[1]}"' if size else '')
            tiles.append(
                f'\n    <li class="home-strip-item">'
                f'<a href="{rel}{cs}/{slug}.html" title="{html.escape(title)}">'
                f'<img src="{rel}img/products/{slug}/{os.path.basename(img)}" '
                f'alt="{html.escape(name)}" loading="lazy" decoding="async"{dims}>'
                f'<span class="home-strip-name">{html.escape(_strip_label(name))}</span>'
                f'<span class="home-strip-cat">{html.escape(catlabel)}</span>'
                f'</a></li>')
            break
        if len(tiles) >= limit:
            break

    if not tiles:
        return ''
    return ('\n  <section class="home-strip" aria-label="Parts covered in the guides">\n'
            '    <p class="home-strip-kicker">Parts in these guides</p>\n'
            '    <p class="home-strip-note">Every photograph below is the listing&rsquo;s '
            'own product shot, matched to the exact part the guide recommends.</p>\n'
            '    <ul class="home-strip-rail">' + ''.join(tiles) + '\n    </ul>\n'
            '  </section>\n')


def category_sections():
    """(catslug, en label) in declaration order, one per directory.

    Two names in CATEGORIES can share one slug: Engine and Drivetrain both write
    to /engine/, and build_category_pages merges them so one slug gets one hub.
    This iterator exists because the homepage and the archive key their groups
    by slug themselves, and iterating CATEGORIES.values() directly therefore
    rendered the whole Engine group twice -- once as "Engine & Intake", once as
    "Drivetrain" -- which put 32 duplicate cards on the archive page. The label
    is the first-declared one, the same rule the hub uses for its own name, so
    the homepage, the archive and the hub cannot disagree about what /engine/ is
    called.
    """
    seen = {}
    for catslug, en, _kr, _es in CATEGORIES.values():
        if catslug not in seen:
            seen[catslug] = en
    return list(seen.items())


def _entry_title(e, code):
    t = (e[7].get('title') or {}).get(code) or (e[7].get('title') or {}).get('en') or e[1]
    return re.sub(r'^#+\s*', '', t).strip().strip('"')


def _entry_dek(e, code):
    d = ((e[7].get('seo_desc') or {}).get(code)
         or (e[7].get('seo_desc') or {}).get('en') or '')
    return re.sub(r'\s+', ' ', str(d)).strip()


def _entry_key_fact(e, code):
    """The guide's own key_fact, as plain text, or '' when it has none.

    Used only on cards with no photograph. Six guides have no image anywhere on
    disk -- the 0-60 comparisons are about published figures rather than about a
    car anyone photographed -- and three of them lead their section, so the
    newest thing in Tuning was a card with a hole where every other card has a
    picture. The key_fact is already written for exactly this job: it is the
    page's own one-paragraph answer, it carries its figures from the article,
    and it is the most useful thing that could go in that space. Nothing here is
    invented for the card.
    """
    k = ((e[7].get('key_fact') or {}).get(code)
         or (e[7].get('key_fact') or {}).get('en') or '')
    k = re.sub(r'\s+', ' ', re.sub(r'[*_`]', '', str(k))).strip()
    return k


def _pretty_date(raw):
    try:
        return datetime.datetime.strptime(str(raw), '%Y-%m-%d').strftime('%d %B %Y').lstrip('0')
    except (ValueError, TypeError):
        return str(raw or '')


def guide_card_html(e, code, rel, kicker=None, size=''):
    """One guide as a photograph, a headline and a one-line description.

    Every site this one competes with for attention -- MotorTrend, Car and
    Driver, Road & Track, Hagerty, Grassroots -- presents its index as cards
    carrying an image, not as a column of text. The improvement is not
    decoration: a title alone cannot tell you whether "Two 3.5-Inch Lift Kits,
    $230 Apart" is about a Silverado or a Tacoma, and the dek can.

    The picture is the guide's own lead photograph, cropped to 3:2. A guide with
    no photography renders without an image rather than borrowing one, so the
    grid occasionally has a text-only card; that is the honest outcome and it is
    why the card is in a grid with align-items:start rather than a fixed height.
    """
    date, slug, cat, cs, cl, ck, ce, meta = e
    title = _entry_title(e, code)
    dek = _entry_dek(e, code)
    thumb = card_thumb_url(slug, rel) if code == 'en' else ''
    field = {'en': 1, 'kr': 2, 'es': 3}[code]
    catlabel = kicker or (cl, ck, ce)[field - 1]
    pretty = _pretty_date(str(meta.get('published') or date))
    img = (f'\n      <div class="gcard-plate">'
           f'<img src="{thumb}" alt="" width="{photos.CARD_EDGE}" '
           f'height="{round(photos.CARD_EDGE * photos.CARD_RATIO_H / photos.CARD_RATIO_W)}" '
           f'loading="lazy" decoding="async"></div>'
           if thumb else '')
    # With no photograph the plate is not left empty. Six guides have no image
    # on disk at all, so the card puts the guide's own key_fact there instead --
    # the one-paragraph answer it already publishes, figures and all. That keeps
    # the grid even and puts something worth reading in the space rather than a
    # grey rectangle, and it invents nothing: the text is the page's own.
    if not thumb:
        kf = _entry_key_fact(e, code)
        if kf:
            img = (f'\n      <div class="gcard-plate gcard-plate--text">'
                   f'<p class="gcard-fact">{html.escape(kf)}</p></div>')
    # The alt is deliberately empty: the headline next to it is the link text,
    # and a screen reader announcing both the filename-derived alt and the title
    # would be reading the card twice.
    return (f'\n    <li class="gcard{size}">\n'
            f'      <a class="gcard-link" href="{rel}{cs}/{slug}.html">'
            f'{img}\n'
            f'      <div class="gcard-body">'
            f'<span class="gcard-cat">{html.escape(catlabel)}</span>'
            f'<h4 class="gcard-title">{html.escape(title)}</h4>'
            + (f'<p class="gcard-dek">{html.escape(dek)}</p>' if dek else '')
            + f'<span class="gcard-meta">{html.escape(pretty)}</span>'
            f'</div></a>\n'
            f'    </li>\n')


def index_list_html(index_entries, code, rel, per_cat=4):
    """The guides index on the homepage: newest few per category, as cards.

    This used to list all 89 guides as plain text under eight letterboxed
    category banners -- 147 entries and 104 bare links in one column. Every
    comparable site does the opposite: a photoless, sectioned index of the
    homepage, with the full archive on its own page reachable by one link. The
    cost of the old shape was not just looks. A reader scanning 89 identical
    titles cannot tell an F-150 guide from a GTI guide, because the headline is
    the only thing on the row.

    What is kept: the category order (CATEGORIES, so this page and the rail
    cannot disagree), newest-first inside each category, the same sort key the
    sidebar and the lead block use, and a real link to every guide -- the
    remainder now goes to archive.html instead of being dropped.
    """
    label_i = {'en': 1, 'kr': 2, 'es': 3}[code]
    by_cat = {}
    for e in index_entries:
        if code not in (e[7].get('langs_all') or set()):
            continue
        by_cat.setdefault(e[3], []).append(e)

    # HUBLESS is empty now that Tuning has its own hub, so this loop does
    # nothing. It is kept because the case it handles is still real: a category
    # with guides but no hub is filed under whatever article stands in for the
    # hub, and without this the homepage index and the left rail would order the
    # same guides two different ways. See the note on HUBLESS.
    for hslug, target in HUBLESS.items():
        tdir, _, tfile = target.rpartition('/')
        stem = tfile[:-5] if tfile.endswith('.html') else tfile
        for e in index_entries:
            if e[3] == tdir and e[1] == stem:
                by_cat[hslug] = [e]
                by_cat[tdir] = [x for x in by_cat.get(tdir, []) if x is not e]
                break

    total = sum(len(v) for v in by_cat.values())
    out = [f'\n  <h2 id="guides">{UI[code]["nav_cats"]}</h2>\n']
    shown = 0
    for catslug, name in category_sections():
        items = by_cat.get(catslug)
        if not items:
            continue
        # Newest first inside each category, by the same rule the sidebar uses.
        items = sorted(
            items,
            key=lambda e: (str(e[7].get('published') or ''), e[0], e[1]),
            reverse=True)
        hub = HUBLESS.get(catslug, catslug + '/')
        rest = len(items) - per_cat
        # Counted the same way the hub itself counts: its list is these guides
        # plus any carried-forward pages filed under it (see LEGACY_LINKS), so a
        # link promising "All 29" that lands on a page of 31 is wrong.
        n_hub = len(items) + len(LEGACY_LINKS.get(catslug, ()))
        more = (f'<a class="cat-more" href="{rel}{hub}">All {n_hub} '
                f'{html.escape(name.lower())} guides</a>' if rest > 0 else '')
        out.append(f'\n  <section class="home-cat">\n'
                   f'    <div class="home-cat-head">'
                   f'<h3><a href="{rel}{hub}">{html.escape(name)}</a></h3>'
                   f'{more}</div>\n'
                   f'    <ul class="gcards">')
        for e in items[:per_cat]:
            out.append(guide_card_html(e, code, rel))
        out.append('    </ul>\n  </section>\n')
        shown += len(items[:per_cat])

    # The two carried-forward pages (see LEGACY_LINKS) are not in CATEGORIES, so
    # the loop above never lists them. They are linked from the Engine hub and
    # from the archive, both of which read LEGACY_LINKS, so they keep inbound
    # links without a bespoke block here -- and this page stays a selection
    # rather than an index, which is the whole point of the archive existing.

    # The second axis. Every guide is filed under a part category above; these
    # are the same guides filed by what they fit, which is the question a reader
    # who knows their car but not this site actually arrives with. Omitted
    # entirely while no type has cleared MIN_PAGES, so the homepage never
    # advertises an empty section.
    if code == 'en' and VEHICLE_LIVE:
        out.append('\n  <h2 id="by-vehicle">By vehicle</h2>\n  <ul class="veh-links">\n')
        for v, n in VEHICLE_LIVE.items():
            label = vehicles.VEHICLES[v][0]
            plural = 'guide' if n == 1 else 'guides'
            out.append(f'    <li><a href="{rel}{v}/">{html.escape(label)}</a>'
                       f'<span class="veh-n">{n} {plural}</span></li>\n')
        out.append('  </ul>\n')

    # One obvious way to the rest. The archive lists every guide in the same
    # order, so a crawler still reaches all 89 from the homepage by one hop and
    # a reader who wants the full list knows where it is.
    if shown < total:
        archive = {'en': 'archive.html', 'kr': '', 'es': ''}[code]
        if archive:
            # The same number the archive page puts in its own heading. They
            # list the same rows, so two different totals here and there would
            # be a contradiction a reader can see on two clicks.
            n_all = total + sum(len(v) for v in LEGACY_LINKS.values())
            out.append(f'\n  <p class="home-archive-link"><a href="{rel}{archive}">'
                       f'All {n_all} guides, in one list &rarr;</a></p>\n')
    return ''.join(out)


def build_archive_page(index_entries, sidebar_entries=None):
    """Every published guide, sectioned by category, as cards.

    The homepage used to be this page. Splitting the two lets the homepage do
    what a homepage is for -- show what is new and what the site covers -- while
    keeping a single crawlable list of every guide exactly one click away. Same
    order and same data as before, so no URL, title or grouping changes; the
    list simply has a page of its own now, which is how Car and Driver, Road &
    Track and Grassroots all organise it.
    """
    code = 'en'
    rel = ''
    label_i = 1
    by_cat = {}
    for e in index_entries:
        by_cat.setdefault(e[3], []).append(e)

    total = sum(len(v) for v in by_cat.values())
    # The carried-forward pages count toward the total because they are pages
    # this index lists. A page headed "All 89 Guides" that then lists 91 is the
    # kind of small lie that makes a reader distrust the figures in the guides.
    total += sum(len(v) for v in LEGACY_LINKS.values())
    parts = ['  <div class="kicker">Car Mod Review</div>\n'
             f'  <h1>All {total} Guides</h1>\n'
             '  <p class="dek">Every published guide, newest first inside each '
             'category. Each one is built from published specifications with the '
             'source named on the page.</p>\n']

    # A jump list first: 89 guides is long enough that a reader arriving with a
    # subject in mind should not have to scroll to find their section.
    parts.append('  <ul class="archive-jump">\n')
    for catslug, name in category_sections():
        if not by_cat.get(catslug):
            continue
        n = len(by_cat[catslug]) + len(LEGACY_LINKS.get(catslug, ()))
        parts.append(f'    <li><a href="#cat-{catslug}">{html.escape(name)}'
                     f'<span class="jump-n">{n}</span></a></li>\n')
    parts.append('  </ul>\n')

    for catslug, name in category_sections():
        items = by_cat.get(catslug)
        if not items:
            continue
        items = sorted(items,
                       key=lambda e: (str(e[7].get('published') or ''), e[0], e[1]),
                       reverse=True)
        hub = HUBLESS.get(catslug, catslug + '/')
        # The carried-forward pages that belong to this section. This page is
        # the site's whole promise -- every guide in one list -- so a section
        # that omits two real, indexable pages is worse here than anywhere
        # else. See LEGACY_LINKS.
        n_legacy = len(LEGACY_LINKS.get(catslug, ()))
        parts.append(f'\n  <section class="home-cat" id="cat-{catslug}">\n'
                     f'    <div class="home-cat-head">'
                     f'<h2><a href="{hub}">{html.escape(name)}</a></h2>'
                     f'<a class="cat-more" href="{hub}">{len(items) + n_legacy} '
                     f'{"guide" if len(items) + n_legacy == 1 else "guides"} in this '
                     f'section &rarr;</a></div>\n'
                     f'    <ul class="gcards">')
        for e in items:
            parts.append(guide_card_html(e, code, rel))
        for _href, _t, _d in LEGACY_LINKS.get(catslug, ()):
            parts.append(f'\n    <li class="gcard">\n'
                         f'      <a class="gcard-link" href="{_href}">'
                         f'\n      <div class="gcard-body">'
                         f'<span class="gcard-cat">{html.escape(name)}</span>'
                         f'<h4 class="gcard-title">{html.escape(_t)}</h4>'
                         f'<span class="gcard-meta">{_d}</span>'
                         f'</div></a>\n    </li>\n')
        parts.append('    </ul>\n  </section>\n')

    body = ''.join(parts)
    canon = f'{DOMAIN}/archive.html'
    jsonld = breadcrumb_jsonld([('Home', f'{DOMAIN}/'), ('All guides', canon)]) + (
        '<script type="application/ld+json">\n' + json.dumps({
            '@context': 'https://schema.org',
            '@type': 'CollectionPage',
            'name': 'All guides',
            'description': 'Every published Car Mod Review guide, by category.',
            'url': canon,
            'isPartOf': {'@id': f'{DOMAIN}/#site'},
            'inLanguage': 'en-US',
        }, ensure_ascii=False, indent=2) + '\n</script>')
    page = render_page(
        lang='en', title='All Guides | Car Mod Review',
        desc=f'Every one of the {total} published Car Mod Review guides, newest '
             'first inside each category: fitment, tuning, exhaust, brakes, '
             'suspension and the specs behind them.',
        canonical=canon, body_html=body, rel=rel,
        alts={'en': canon}, jsonld=jsonld, entries=sidebar_entries)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, 'archive.html'), 'w', encoding='utf-8').write(page)
    print(f'  wrote archive page: {total} guides')



def build_category_pages(arts, sidebar_entries=None):
    by_cat = {}
    for a in arts:
        by_cat.setdefault(a['meta'].get('category', 'Engine'), []).append(a)
    # A category that is not in CATEGORIES falls back to the ('engine', ...)
    # slug below. That does not just misfile it -- it makes a SECOND group with
    # the same slug, and the hub loop writes them in dict order, so the
    # fallback group's page overwrote the real Engine hub. Engine has 29 guides;
    # its hub was listing the three Drivetrain ones and nothing else, while
    # every Engine guide kept a URL under /engine/ that the hub did not link.
    # Merge any such category into the group whose slug it falls back to, so
    # one slug gets one hub. Folded rather than given its own directory so no
    # published URL moves.
    _merged = {}
    for _cat, _items in by_cat.items():
        _slug = CATEGORIES.get(_cat, ('engine', _cat, _cat, _cat))[0]
        _merged.setdefault(_slug, []).extend(_items)
    _by_slug = {}
    # Which category name a shared slug gets displayed under. Two categories in
    # CATEGORIES can share one slug (Engine and Drivetrain both write to
    # 'engine'), and the hub is one page, so it can only be called one thing.
    # Pick by CATEGORIES declaration order rather than by whichever article
    # happened to be parsed last -- the first pass used dict order of the
    # articles and renamed /engine/ to "Drivetrain", which is a worse error than
    # the one being fixed. Declaration order is stable and puts Engine first.
    _order = {_c: _i for _i, _c in enumerate(CATEGORIES)}
    for _cat in by_cat:
        _slug = CATEGORIES.get(_cat, ('engine', _cat, _cat, _cat))[0]
        _prev = _by_slug.get(_slug)
        if _prev is None or _order.get(_cat, 10**6) < _order.get(_prev, 10**6):
            _by_slug[_slug] = _cat
    by_cat = {_by_slug[_s]: _items for _s, _items in _merged.items()}
    # Newest first, matching the homepage and the sidebar. Left unsorted, a hub
    # listed its guides in article-filename order, so the one guide that had just
    # been published sat in the middle of the page.
    for lst in by_cat.values():
        lst.sort(key=lambda a: (str(a['meta'].get('published') or ''),
                                str(a['meta'].get('last_updated') or ''),
                                str(a['meta'].get('slug') or '')),
                 reverse=True)
    for cat, items in by_cat.items():
        cs, cl, ck, ce = CATEGORIES.get(cat, ('engine', cat, cat, cat))
        for code, label, prefix in LANGS:
            rel = '../../' if prefix else '../'
            rows = []
            for a in items:
                if code not in a['langs']:
                    continue
                meta = a['meta']
                slug = meta.get('slug') or slugify(a['file'])
                t = (meta.get('title') or {}).get(code) or (meta.get('title') or {}).get('en')
                t = re.sub(r'^#+\s*', '', t or slug).strip().strip('"')
                d = str(meta.get('last_updated', ''))
                rows.append(f'    <li><a href="{slug}.html">{html.escape(t)}</a>'
                            f'<div class="meta">{d}</div></li>\n')
            if not rows:
                continue
            # The two carried-forward pages that belong to this section. English
            # only: both are English pages, and a Korean list linking them would
            # be the same mistake as the old translated tracks.
            if code == 'en':
                for _href, _t, _d in LEGACY_LINKS.get(cs, ()):
                    rows.append(f'    <li><a href="{rel}{_href}">{html.escape(_t)}</a>'
                                f'<div class="meta">{_d}</div></li>\n')
            name = cl if code == 'en' else (ck if code == 'kr' else ce)
            hub_fig = category_photo(cs, code, rel, PHOTO_ROOT)
            if not hub_fig:
                # Only when the hub has no photograph of its own: two figures
                # above the post list is one too many.
                hub_fig = hub_product_photo(
                    [a['meta'].get('slug') or slugify(a['file']) for a in items], rel)
            inner = (f'  <div class="kicker">Car Mod Review</div>\n'
                     f'  <h1>{html.escape(name)}</h1>\n'
                     + hub_fig
                     + hub_intro(cs, len(items))
                     # The category's own prose, between the standfirst and the
                     # index. It used to sit *after* the post list, and on the
                     # busiest hubs that meant a reader scrolled past forty guide
                     # links to reach the writing that explains what the
                     # category is and which three guides to open. The prose is
                     # the orientation; the index is the reference. Orientation
                     # first. The one thing this breaks is that "three guides to
                     # start with" now precedes a list that repeats those three
                     # titles -- which reads as a summary rather than a
                     # contradiction, and is worth the trade.
                     + resolve_links(hub_bodies.body_for(cs), rel)
                     + f'  <h2 class="veh-cat">All {len(items)} guides</h2>\n'
                     + f'  <ul class="post-list">\n{"".join(rows)}  </ul>\n')
            # English only; see the note on the about page above.
            # "/engine/" not "/engine/index.html". GitHub Pages serves identical
            # bytes from both, and two URLs for one hub is the duplicate the
            # sitemap and every inbound link now avoid.
            alts = {'en': f'{DOMAIN}/{cs}/'}
            trail = [('Home', f'{DOMAIN}{prefix}/' if prefix else f'{DOMAIN}/'),
                     (name, alts[code])]
            hub_jsonld = breadcrumb_jsonld(trail) + (
                '<script type="application/ld+json">\n' + json.dumps({
                    '@context': 'https://schema.org',
                    '@type': 'CollectionPage',
                    'name': f'{name} guides',
                    'description': f'{name} buying and fitment guides, each built from '
                                   'published specifications with sources named.',
                    'url': alts[code],
                    'isPartOf': {'@id': f'{DOMAIN}/#site'},
                    'inLanguage': HTML_LANG[code],
                }, ensure_ascii=False, indent=2) + '\n</script>')
            hub_shots = find_photos(PHOTO_ROOT, (CATEGORY_SOURCE.get(cs) or [''])[0])
            hub_img = (f'{DOMAIN}/img/photos/{(CATEGORY_SOURCE.get(cs) or [""])[0]}/'
                       f'{os.path.basename(hub_shots[0])}' if hub_shots else None)
            # The hub's own title/description, not the category name dropped
            # into boilerplate. See HUB_META.
            hub_title, hub_desc = hub_title_desc(cs, name)
            if code != 'en':
                hub_title = f'{name} | Car Mod Review'
                hub_desc = (f'{name} guides built from published specifications — '
                            'fitment, sizing and what the numbers actually mean.')
            page = render_page(lang=code, title=hub_title, desc=hub_desc,
                               canonical=alts[code], body_html=inner, rel=rel, alts=alts,
                               jsonld=hub_jsonld, og_image=hub_img,
                               entries=sidebar_entries)
            d = os.path.join(OUT, *( ([prefix.strip('/')] if prefix else []) + [cs] ))
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page)
    print(f'  wrote {len(by_cat)} category hubs x{len(LANGS)} langs')


def build_vehicle_pages(arts, sidebar_entries=None):
    """One page per vehicle type, cross-cutting the categories.

    A reader arrives knowing what they drive and not which of nine categories
    a part was filed under, so this is the axis the site was missing. The
    groups come from vehicles.py: front matter first, body-text scoring as the
    fallback, and a type only earns a page once it clears MIN_PAGES guides.

    Only English. The retired-language stub rule in build.py applies here as
    well, and a Korean page listing eight English titles is worse than none.
    """
    buckets = vehicles.group(arts)
    live = vehicles.live(buckets)
    if not live:
        return

    for vslug in live:
        items = buckets[vslug]
        label, blurb = vehicles.VEHICLES[vslug]
        rel = '../'

        # Carried-forward pages that belong on this vehicle page. `vehicles.group()`
        # only ever sees parsed articles, so the section loop below cannot emit
        # these; see VEHICLE_LEGACY_LINKS for why the vehicle page needs them and
        # the Engine hub alone is not enough. Keyed by category so they render
        # inside the section they belong to rather than in a block at the end.
        legacy_here = VEHICLE_LEGACY_LINKS.get(vslug, ())
        legacy_by_cat = {}
        for cat, href, t_legacy, d_legacy in legacy_here:
            legacy_by_cat.setdefault(cat, []).append((href, t_legacy, d_legacy))
        n_items = veh_count(vslug, buckets)

        # Grouped by category inside the vehicle page. A flat list of 18 truck
        # guides is a wall; grouped, it reads as the same six sections the
        # sidebar uses, which is the mental model the reader already has.
        by_cat = {}
        for a in items:
            by_cat.setdefault(a['meta'].get('category', 'Engine'), []).append(a)

        sections = []
        sections_html = []
        seen_slug = {}
        for cat in CATEGORIES:
            lst = by_cat.get(cat)
            if not lst:
                continue
            cs, cl, _ck, _ce = CATEGORIES[cat]
            # Two categories can share one slug (Drivetrain lives under the
            # 'engine' slug), and this loop is per-category, so both would emit
            # an <h2> pointing at the same hub. Fold the second one into the
            # first: one heading per hub, with the guides merged under it.
            if cs in seen_slug:
                seen_slug[cs][1].extend(lst)
                continue
            entry = (cat, list(lst))
            seen_slug[cs] = entry
            sections.append(entry)
        for cat, lst in sections:
            cs, cl, _ck, _ce = CATEGORIES[cat]
            rows = []
            for a in lst:
                meta = a['meta']
                slug = meta.get('slug') or slugify(a['file'])
                t = (meta.get('title') or {}).get('en') or slug
                t = re.sub(r'^#+\s*', '', t).strip().strip('"')
                d = str(meta.get('last_updated', ''))
                rows.append(f'    <li><a href="{rel}{cs}/{slug}.html">'
                            f'{html.escape(t)}</a>'
                            f'<div class="meta">{d}</div></li>\n')
            # Carried-forward pages filed into this section by VEHICLE_LEGACY_LINKS.
            # They are already-built HTML with their own path, so they take the
            # row shape but not the article-slug path the rows above use.
            for href, t_legacy, d_legacy in legacy_by_cat.pop(cat, ()):
                rows.append(f'    <li><a href="{rel}{href}">'
                            f'{html.escape(t_legacy)}</a>'
                            f'<div class="meta">{html.escape(d_legacy)}</div></li>\n')
            sections_html.append(
                f'  <h2 class="veh-cat"><a href="{rel}{HUBLESS.get(cs, cs + "/")}">'
                f'{html.escape(cl)}</a></h2>\n'
                f'  <ul class="post-list">\n{"".join(rows)}  </ul>\n')
        # A legacy row whose category section never rendered -- no parsed article
        # in that category for this vehicle, so the loop above never visited it.
        # Emitted as its own section rather than dropped: the whole point of the
        # entry is that the page links it, so losing it silently is worse than a
        # one-row section.
        for cat, entries in legacy_by_cat.items():
            rows = ''.join(
                f'    <li><a href="{rel}{href}">{html.escape(t_legacy)}</a>'
                f'<div class="meta">{html.escape(d_legacy)}</div></li>\n'
                for href, t_legacy, d_legacy in entries)
            sections_html.append(f'  <h2 class="veh-cat">{html.escape(cat)}</h2>\n'
                                 f'  <ul class="post-list">\n{rows}  </ul>\n')

        # Any category not in CATEGORIES still has to be reachable.
        for cat, lst in by_cat.items():
            if cat in CATEGORIES:
                continue
            rows = ''.join(
                f'    <li><a href="{rel}engine/'
                f'{html.escape(str(a["meta"].get("slug") or ""))}.html">'
                f'{html.escape(re.sub(chr(94) + "#+ ", "", str((a["meta"].get("title") or {}).get("en") or a["meta"].get("slug"))))}'
                f'</a><div class="meta">{a["meta"].get("last_updated", "")}</div></li>\n'
                for a in lst)
            sections_html.append(f'  <h2 class="veh-cat">{html.escape(cat)}</h2>\n'
                            f'  <ul class="post-list">\n{rows}  </ul>\n')

        # A figure, and this is the one place a vehicle page cannot copy what a
        # hub does. A hub borrows the lead photo of a representative article,
        # which works because the hub and the article are about the same thing.
        # A vehicle page is about a *class* of vehicle, and the first guide in
        # this group is as likely to be about window switches as about a truck --
        # which is exactly what shipped on the first run: a Pickup Trucks page
        # headed by a photograph of a door switch panel, captioned with the
        # switch panel's caption.
        #
        # So a vehicle page prefers a product listing shot, which is a
        # photograph of a part that fits the class, and borrows an article's
        # editorial photography only when that article is about the vehicle
        # itself. When neither is available it ships with no figure, which is
        # honest for a page whose subject is a category of car and not a part.
        fig = hub_product_photo(
            [a['meta'].get('slug') or slugify(a['file']) for a in items], rel)

        # The other live vehicle types, so the page is not a dead end for
        # someone who landed on the wrong one.
        others = [v for v in live if v != vslug]
        more = ''
        if others:
            # Counted the same way the target page counts itself, including its
            # carried-forward rows. Using len(buckets[v]) here made /suv/ say the
            # truck page holds 100 guides while the truck page said 101 -- the
            # link and the destination disagreeing about the same number, which
            # is the kind of small tell a reader notices and a reviewer reads as
            # carelessness.
            more = ('  <h2>Other vehicle types</h2>\n'
                    '  <ul class="veh-links">\n'
                    + ''.join(
                        f'    <li><a href="{rel}{v}/">{html.escape(vehicles.VEHICLES[v][0])}</a>'
                        f'<span class="veh-n">{veh_count(v, buckets)} guides</span></li>\n'
                        for v in others)
                    + '  </ul>\n')

        plural = 'guide' if n_items == 1 else 'guides'
        inner = (f'  <div class="kicker">Vehicle type</div>\n'
                 f'  <h1>{html.escape(label)}</h1>\n'
                 + fig
                 + f'  <p class="dek">{html.escape(vehicles.VEHICLE_INTRO.get(vslug, blurb))} '
                 f'{n_items} {plural}.</p>\n'
                 + ''.join(sections_html)
                 + resolve_links(hub_bodies.vehicle_body_for(vslug), rel)
                 + more)

        url = f'{DOMAIN}/{vslug}/'
        title = f'{label} Guides and Fitment | Car Mod Review'
        desc = (f'{n_items} guides for {"pickup trucks" if vslug == "truck" else label.lower()}: '
                'fitment, prices and what the listings do not tell you.')
        # Kept honest about lastmod: the newest guide in the group, which is
        # what the sitemap reports for category hubs too.
        trail = [('Home', f'{DOMAIN}/'), (label, url)]
        page_jsonld = breadcrumb_jsonld(trail) + (
            '<script type="application/ld+json">\n' + json.dumps({
                '@context': 'https://schema.org',
                '@type': 'CollectionPage',
                'name': f'{label} guides',
                'description': desc,
                'url': url,
                'isPartOf': {'@id': f'{DOMAIN}/#site'},
                'inLanguage': 'en',
            }, ensure_ascii=False, indent=2) + '\n</script>')

        page = render_page(lang='en', title=title, desc=desc, canonical=url,
                           body_html=inner, rel=rel, alts={'en': url},
                           jsonld=page_jsonld, og_image=og_image_for(items),
                           entries=sidebar_entries)
        d = os.path.join(OUT, vslug)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page)

    print(f'  wrote {len(live)} vehicle pages: ' + ', '.join(live))


def og_image_for(items):
    """A product listing photograph from a group's guides, as an absolute URL.

    Deliberately a listing shot and not an article's editorial photo, for the
    same reason the vehicle page body skips category_photo(): a shared image
    should show a part that fits the vehicle class, not whichever photograph
    happened to lead the newest guide in the group.
    """
    for a in items:
        slug = a['meta'].get('slug') or ''
        if not slug:
            continue
        for finder in (product_photos._shots, product_photos._sku_shots):
            found = finder(PRODUCT_ROOT, slug)
            if not found:
                continue
            img = (found[min(found)] if isinstance(next(iter(found)), int)
                   else found[sorted(found)[0]])
            return f'{DOMAIN}/img/products/{slug}/{os.path.basename(img)}'
    return None


SEARCH_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Search | Car Mod Review</title>
<meta name="description" content="Search every Car Mod Review guide by part, system or problem.">
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="{domain}/search.html">
<link rel="stylesheet" href="style.css">
</head>
<body>

<header class="masthead">
  <div class="wrap masthead-inner">
    <div>
      <a class="brand" href="index.html">Car Mod<span>.Review</span></a>
      <span class="brand-sub">Car parts, checked against the published specs</span>
    </div>
    <div class="masthead-right">
      <nav class="nav">
        <a href="index.html">All posts</a>
        <a href="methodology.html">How we pick</a>
        <a href="contact.html">Contact</a>
      </nav>
      <form class="nav-search" action="search.html" method="get" role="search">
        <label class="sr-only" for="navq">Search guides</label>
        <input id="navq" type="search" name="q" placeholder="Search" autocomplete="off"
               value="">
        <button type="submit" aria-label="Search guides">&#8981;</button>
      </form>
    </div>
  </div>
</header>

<main class="wrap">
  <h1>Search</h1>
  <p class="dek">Every guide on the site, searched by title, summary and category.</p>
  <form class="search-form" role="search" onsubmit="return false;">
    <label class="sr-only" for="q">Search guides</label>
    <input id="q" type="search" name="q" placeholder="offset, exhaust drone, brake bedding&hellip;"
           autocomplete="off" autofocus>
  </form>
  <p class="search-status" id="status">Type to search.</p>
  <ul class="search-results" id="results"></ul>
  <noscript><p>Search needs JavaScript. Browse the <a href="index.html">full guide index</a> instead.</p></noscript>
</main>

<footer>
  <div class="wrap">
    <p><strong>Car Mod Review</strong> &mdash; car parts coverage that states its
    sources and says when it doesn't know.</p>
    {foot_social}
  </div>
</footer>

<script>
(function () {
  var INDEX = null, box = document.getElementById('q'),
      out = document.getElementById('results'), status = document.getElementById('status');

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];
    });
  }

  function render(items, q) {
    if (!q) { out.innerHTML = ''; status.textContent = 'Type to search.'; return; }
    if (!items.length) {
      status.textContent = 'No guides match “' + q + '”.';
      out.innerHTML = '';
      return;
    }
    status.textContent = items.length + (items.length === 1 ? ' guide' : ' guides');
    out.innerHTML = items.map(function (it) {
      return '<li><a href="' + esc(it.u) + '">' + esc(it.t) + '</a>'
           + '<p>' + esc(it.d) + '</p>'
           + '<span class="meta">' + esc(it.c) + '</span></li>';
    }).join('');
  }

  function score(it, terms) {
    // title matches outrank summary matches, and every term must appear
    // somewhere, so a two-word query cannot return a page that hits only one.
    var t = it.t.toLowerCase(), d = it.d.toLowerCase(), c = it.c.toLowerCase();
    var n = 0;
    for (var i = 0; i < terms.length; i++) {
      var term = terms[i], hit = false;
      if (t.indexOf(term) >= 0) { n += 10; hit = true; }
      if (c.indexOf(term) >= 0) { n += 4; hit = true; }
      if (d.indexOf(term) >= 0) { n += 2; hit = true; }
      if (!hit) return 0;
    }
    return n;
  }

  function run(q) {
    if (!INDEX) return;
    var terms = q.toLowerCase().split(/\s+/).filter(Boolean);
    if (!terms.length) { render([], ''); return; }
    var scored = [];
    for (var i = 0; i < INDEX.length; i++) {
      var s = score(INDEX[i], terms);
      if (s > 0) scored.push([s, INDEX[i]]);
    }
    scored.sort(function (a, b) { return b[0] - a[0]; });
    render(scored.slice(0, 30).map(function (x) { return x[1]; }), q);
  }

  // Read ?q= so a search can be linked and shared.
  var initial = new URLSearchParams(location.search).get('q') || '';
  box.value = initial;

  fetch('search-index.json')
    .then(function (r) { return r.json(); })
    .then(function (data) { INDEX = data; run(box.value); })
    .catch(function () { status.textContent = 'Search is unavailable right now.'; });

  box.addEventListener('input', function () { run(box.value); });
})();
</script>

</body>
</html>
"""


def build_search(items):
    """Emit search-index.json and search.html.

    A static site has no server to query, so the index is a flat JSON file the
    page filters in the browser. The site is English-only now, so the filter
    below keeps only English entries; it stays as a guard rather than an
    assumption, because the loader still feeds every language it finds.
    """
    en = [i for i in items if i['l'] == 'en']
    payload = [{'u': i['u'], 't': i['t'], 'd': i['d'], 'c': i['c']} for i in en]
    with open(os.path.join(OUT, 'search-index.json'), 'w', encoding='utf-8') as f:
        json.dump(payload, f, ensure_ascii=False, indent=0)
    open(os.path.join(OUT, 'search.html'), 'w', encoding='utf-8').write(
        inject_analytics(SEARCH_PAGE.replace("{domain}", DOMAIN)
                         .replace('style.css', f'style.css?v={css_version()}')
                         .replace('{foot_social}', foot_social_html('    '))))
    print(f'  search: {len(payload)} guides indexed')


def build_feed(items):
    """RSS 2.0 feed of the English guides, newest first.

    Every page links to this at /feed.xml, so it has to exist — a rel=alternate
    pointing at a 404 is worse than no link at all. Dates are the real
    datePublished values, not the build date.
    """
    def rfc822(d):
        return datetime.datetime.strptime(d, '%Y-%m-%d').strftime('%a, %d %b %Y 00:00:00 +0000')

    # published first, then modified, then url. The middle key matters: both of
    # the two newest guides carry published 2026-11-05, so without it the tie
    # fell through to the URL and listed them alphabetically -- putting the
    # older tonneau guide above the one published after it.
    #
    # The URL is a bad final key, because it starts with the category. Two
    # guides published the same day in different categories fell back to
    # /exhaust/ before /tuning/ regardless of which was written later, so the
    # feed listed the Civic guide above the WRX guide that replaced it as the
    # homepage lead. The slug orders the article number, which is authoring
    # order, so the feed now agrees with the homepage on ties.
    items = sorted(items, key=lambda i: (i['published'], i.get('modified') or '',
                                         i.get('slug') or '', i['url']),
                   reverse=True)
    last = items[0]['modified'] if items else datetime.date.today().isoformat()
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">',
           '  <channel>',
           '    <title>Car Mod Review</title>',
           f'    <link>{DOMAIN}/</link>',
           '    <description>Car and truck parts guides built from published '
           'specifications, with every source named.</description>',
           '    <language>en</language>',
           f'    <lastBuildDate>{rfc822(last)}</lastBuildDate>',
           f'    <atom:link href="{DOMAIN}/feed.xml" rel="self" type="application/rss+xml"/>']
    for i in items:
        out.append('    <item>')
        out.append(f"      <title>{html.escape(i['title'], quote=False)}</title>")
        out.append(f"      <link>{i['url']}</link>")
        out.append(f'      <guid isPermaLink="true">{i["url"]}</guid>')
        out.append(f'      <category>{html.escape(i["section"], quote=False)}</category>')
        out.append(f'      <pubDate>{rfc822(i["published"])}</pubDate>')
        out.append(f"      <description>{html.escape(i['desc'], quote=False)}</description>")
        out.append('    </item>')
    out += ['  </channel>', '</rss>']
    open(os.path.join(OUT, 'feed.xml'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print(f'  feed: {len(items)} items')


def review_corpus():
    """Every product review record on disk, deduplicated by SKU.

    Deduplication is not cosmetic. The same SKU appears in several guides --
    an intake that wins the budget comparison also appears in the category
    guide and the turbo guide -- so summing the per-file rating counts counted
    those owners two or three times and reported 11,764 ratings where the true
    figure is 8,058. A dataset page that inflates its own sample size is worse
    than no dataset page, because the first person who checks it finds the
    error.

    Returns a list of dicts, one per unique product, in a stable order.
    """
    root = os.path.join(SRC, 'reviews')
    by_sku = {}
    if not os.path.isdir(root):
        return []
    for guide in sorted(os.listdir(root)):
        d = os.path.join(root, guide)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.endswith('.json'):
                continue
            try:
                with open(os.path.join(d, fn), encoding='utf-8') as f:
                    rec = json.load(f)
            except (OSError, ValueError):
                continue
            sku = str(rec.get('sku') or fn)
            if sku in by_sku:
                by_sku[sku]['guides'].add(guide)
                continue
            by_sku[sku] = {
                'sku': sku,
                'name': rec.get('name') or fn,
                'brand': rec.get('brand') or '',
                'stars': rec.get('line_rating'),
                'n': rec.get('rating_count') or 0,
                'dist': rec.get('distribution') or {},
                'install': (rec.get('install') or '').strip(),
                'fetched': str(rec.get('fetched') or ''),
                'guides': {guide},
            }
    return [by_sku[k] for k in sorted(by_sku)]


def build_dataset_page(sidebar_entries=None, arts=None):
    """The /data/ page, built from the review corpus.

    Every figure is computed here rather than typed in, so nothing on it can
    contradict the guides that quote the same records.
    """
    rows = review_corpus()
    if not rows:
        return

    # Slug -> category, read from the articles themselves. This used to be a
    # hand-kept dict right here, and it silently went stale: article 15 was
    # added to Suspension but not to that dict, so its product rows linked to
    # /engine/leveling-kit-spacer-vs-control-arms.html and every one of those
    # links 404'd. Deriving from the frontmatter means a new guide is filed
    # correctly the moment it exists, with no second place to update.
    cat_by_slug = {}
    for a in (arts or []):
        m = a.get('meta') or {}
        slug = m.get('slug')
        cat = m.get('category')
        if slug and cat and cat in CATEGORIES:
            cat_by_slug[str(slug).strip()] = CATEGORIES[cat][0]
    total = sum(r['n'] for r in rows)
    with_dist = [r for r in rows if r['dist']]
    five = sum((r['dist'].get('5') or 0) * r['n'] / 100.0 for r in with_dist)
    five_share = (five / total * 100) if total else 0
    fetched = sorted({r['fetched'] for r in rows if r['fetched']})
    fetched_txt = fetched[-1] if len(fetched) == 1 else (
        f'{fetched[0]} to {fetched[-1]}' if fetched else 'not recorded')

    # One row per product. The install column is left as the listing states
    # it -- never normalised into a bucket, because "Less than 1 Hour" and
    # "Afternoon" mean what the retailer wrote, and reinterpreting them here
    # would make this table disagree with the guide that quotes it.
    table = []
    for r in sorted(rows, key=lambda r: (-r['n'], r['name'])):
        stars = f'{r["stars"]:.1f}' if isinstance(r['stars'], (int, float)) else '&mdash;'
        install = html.escape(r['install']) if r['install'] else 'not stated'
        guide = sorted(r['guides'])[0]
        cs = cat_by_slug.get(guide, 'engine')
        table.append(
            f'      <tr><th scope="row">{html.escape(r["name"])}</th>'
            f'<td>{html.escape(r["brand"])}</td>'
            f'<td class="num">{stars}</td>'
            f'<td class="num">{r["n"]:,}</td>'
            f'<td>{install}</td>'
            f'<td><a href="{cs}/{guide}.html">guide</a></td></tr>\n')

    body = (
        '  <div class="kicker">Car Mod Review</div>\n'
        '  <h1>The dataset behind our guides</h1>\n'
        '  <p class="dek">Every product record we work from, published as a '
        'table so you can check our arithmetic. '
        f'{len(rows)} products, {total:,} owner ratings, '
        f'collected {html.escape(fetched_txt)}.</p>\n'
        '  <h2>What this is</h2>\n'
        f'  <p>Our guides compare parts by reading what owners actually wrote, '
        f'not by repeating the listing copy. This page is the corpus those '
        f'comparisons come from: {len(rows)} distinct products across '
        f'{len({g for r in rows for g in r["guides"]})} buying guides, '
        f'carrying {total:,} individual owner ratings. The same records appear '
        'in the guides, quoted and dated.</p>\n'
        '  <h2>What the numbers say</h2>\n'
        f'  <p>Across the {len(with_dist)} products with a published star '
        f'distribution, {five_share:.1f}% of all ratings are five stars. That is '
        'not a sign the parts are excellent. It is what retailer review '
        'distributions look like: people who bothered to review a part they '
        'chose and paid for tend to be pleased with it. The low-star reviews '
        'are the useful ones, which is why our guides quote those and ignore '
        'the four-star "great product, fast shipping" ones.</p>\n'
        '  <h2>The full table</h2>\n'
        '  <div class="data-wrap">\n'
        '    <table class="data-table">\n'
        '      <thead><tr><th scope="col">Product</th><th scope="col">Brand</th>'
        '<th scope="col" class="num">Stars</th><th scope="col" class="num">Ratings</th>'
        '<th scope="col">Install, as listed</th><th scope="col">Guide</th></tr></thead>\n'
        '      <tbody>\n' + ''.join(table) + '      </tbody>\n'
        '    </table>\n'
        '  </div>\n'
        '  <h2>What this table does not tell you</h2>\n'
        '  <p>The star average and the rating count are what the retailer '
        'publishes. We did not collect these reviews, we did not verify that '
        'the reviewers owned the part, and we cannot detect a manipulated '
        'review set. The install time is the listing\'s own claim, reproduced '
        'as written rather than normalised, and a guide will always tell you '
        'where owners disagreed with it.</p>\n'
        '  <h2>Citing this</h2>\n'
        '  <p>If you want to reference these figures, cite the page and the '
        f'collection date: <em>Car Mod Review, The dataset behind our guides, '
        f'collected {html.escape(fetched_txt)}, '
        'https://carmodreview.com/data.html</em>. The table is regenerated from '
        'the same source files the guides read, so a later version may carry a '
        'different collection date and different counts.</p>\n'
    )

    ts = fetched[-1] if fetched else '2026-11-05'
    jsonld = json.dumps({
        '@context': 'https://schema.org',
        '@type': 'Dataset',
        'name': 'Car Mod Review product review corpus',
        'description': (f'{len(rows)} car and truck parts, with '
                        f'{total:,} owner ratings as published by the retailer, '
                        'collected for the buying guides on carmodreview.com.'),
        'url': f'{DOMAIN}/data.html',
        'datePublished': ts,
        'creator': {'@id': f'{DOMAIN}/#org'},
        'isAccessibleForFree': True,
        'license': f'{DOMAIN}/legal/terms-of-service.html',
        'variableMeasured': ['star rating average', 'rating count',
                             'star distribution', 'listed install time'],
    }, ensure_ascii=False, indent=2)

    page = render_page(
        lang='en',
        title='The dataset behind our guides | Car Mod Review',
        desc=(f'All {len(rows)} products our guides compare, with '
              f'{total:,} owner ratings and the install time each listing '
              'states. Published so you can check our numbers.'),
        canonical=f'{DOMAIN}/data.html',
        body_html=body,
        rel='',
        jsonld=f'\n<script type="application/ld+json">\n{jsonld}\n</script>',
        entries=sidebar_entries)
    open(os.path.join(OUT, 'data.html'), 'w', encoding='utf-8').write(page)
    print(f'  dataset page: {len(rows)} products, {total:,} ratings')


def build_sitemap(arts):
    """Write sitemap.xml and robots.txt.

    lastmod has to be true or it is worse than absent. Google only honours the
    field while it stays consistent, and this file used to stamp
    datetime.date.today() on the 30 static and hub URLs -- so every single
    deploy announced that a third of the site had just changed, on a site whose
    articles were last revised in May. That is the classic signal that trains a
    crawler to ignore lastmod entirely.

      * articles  -> the real last_updated from the frontmatter
      * hubs      -> the newest last_updated among the guides they list
      * static    -> no lastmod at all; a page rendered from a shared template
                     has no honest per-page date to report
    """
    urls = []
    today = datetime.date.today().isoformat()
    newest_by_cat = {}
    for a in arts:
        cs = CATEGORIES.get(a['meta'].get('category'), ('engine',))[0]
        slug = a['meta'].get('slug') or slugify(a['file'])
        # Same source as the Article's dateModified. These two disagreeing is
        # worse than either being stale: dateModified says the page changed
        # while a not-newer lastmod tells the crawler not to bother coming
        # back, and Google resolves that conflict by distrusting lastmod for
        # the whole file.
        d = (content_date(a['path'], a['meta'])
             or str(a['meta'].get('last_updated', today)))
        for code, _, prefix in LANGS:
            if code in a['langs']:
                urls.append((f'{DOMAIN}{prefix}/{cs}/{slug}.html', d))
                if d > newest_by_cat.get(cs, ''):
                    newest_by_cat[cs] = d
    # Static pages do not all exist in every language — about, methodology,
    # contact and terms are per-language authored, not generated. List a URL only
    # when build_static_pages actually writes it, or the sitemap advertises 404s.
    # The homepage goes in as "/" rather than "/index.html": both return the
    # same bytes, so listing the second form invites the duplicate.
    static_paths = ('about.html', 'methodology.html', 'data.html', 'contact.html',
                    'archive.html',
                    'legal/privacy-policy.html',
                    'legal/terms-of-service.html')

    def _source_date(path):
        """Newest commit date among the files that actually feed a static page.

        These pages are generated, so their lastmod cannot come from the built
        file: build.py rewrites every one of them on every run, and the bytes
        are usually identical. Reading the mtime -- what this did until
        2026-11-19 -- reported the BUILD time, so all seven static pages plus
        the homepage announced a change on every deploy of a site whose
        homepage content had not moved since 2026-11-05. That is the same
        false-uniform-timestamp failure that dateModified had, and the fix is
        the same: name the input that changed, not the clock.

        Falls back to None when git cannot answer, which omits <lastmod>
        rather than inventing one.
        """
        inputs = STATIC_SOURCES.get(path)
        if not inputs:
            return None
        dates = [d for d in (git_date(p) for p in inputs) if d]
        return max(dates) if dates else None

    for code, _, prefix in LANGS:
        if (prefix or '/') == '/':
            urls.append((f'{DOMAIN}/', _source_date('index.html')))
    for path in static_paths:
        for code, _, prefix in LANGS:
            built = os.path.join(OUT, *(prefix.strip('/').split('/')
                                        if prefix else []), path)
            if os.path.exists(built):
                # The archive's lastmod is the newest guide on it, not a commit
                # date: it is generated from the article frontmatter, so that is
                # the only input that actually changes its bytes.
                d = (max(newest_by_cat.values())
                     if path == 'archive.html' and newest_by_cat
                     else _source_date(path))
                urls.append((f'{DOMAIN}{prefix}/{path}', d))
    for c in sorted(newest_by_cat):
        for code, _, prefix in LANGS:
            urls.append((f'{DOMAIN}{prefix}/{c}/', newest_by_cat[c]))

    # Vehicle-type pages. Same lastmod rule as the category hubs: the newest
    # guide the page lists. A vehicle page that reported the build time would
    # announce that all of them changed on every deploy, which is the exact
    # mistake _source_date() above was written to stop.
    v_newest = {}
    for a in arts:
        vp = a.get('vehicle_primary')
        if vp not in vehicles.VEHICLES:
            continue
        d = (content_date(a['path'], a['meta'])
             or str(a['meta'].get('last_updated', today)))
        for v in [vp] + [x for x in (a.get('vehicle_also') or [])
                         if x in vehicles.VEHICLES]:
            if d > v_newest.get(v, ''):
                v_newest[v] = d
    for v in vehicles.live(vehicles.group(arts)):
        urls.append((f'{DOMAIN}/{v}/', v_newest.get(v)))

    # A hub's lastmod used to be its newest guide and nothing else, which was
    # true while the page was a heading plus a list: the only thing that could
    # change its bytes was a new guide. It is not true now. Each hub carries its
    # own prose, from CATEGORY_BODY / VEHICLE_BODY in hub_bodies.py, so editing
    # that one file changes eighteen pages without touching a single article --
    # and the sitemap would go on reporting the old date, which is the
    # "not-newer lastmod tells the crawler not to bother" failure the comment on
    # `d` above already describes for articles. Take the later of the two
    # inputs. git_date() returns None for an untracked or uncommitted file, so
    # this degrades to the guide date rather than inventing one.
    _bodies_src = git_date(os.path.join(ROOT, 'hub_bodies.py'))
    if _bodies_src:
        _with_body = (set(f'{DOMAIN}/{c}/' for c in hub_bodies.CATEGORY_BODY)
                      | set(f'{DOMAIN}/{v}/' for v in hub_bodies.VEHICLE_BODY))
        urls = [(u, max(d or '', _bodies_src) if u in _with_body else d)
                for u, d in urls]

    # hand-written pages carried forward from the pre-generator site. Their
    # lastmod is the date of the tracked source they are built from, for the
    # same reason every static page above uses _source_date: these are not
    # articles, so there is no frontmatter to read, and the two were pinned to
    # 2026-10-30 forever even after both were edited.
    for _relp, _src in (('cold-air-intakes/', 'content/legacy/cold-air-intakes-hub.src.html'),
                        ('cold-air-intakes/best-cold-air-intake-f150-50l.html',
                         'content/legacy/f150-50l-intake.src.html')):
        urls.append((f'{DOMAIN}/{_relp}',
                     git_date(os.path.join(ROOT, _src)) or '2026-10-30'))
    # A hub's lastmod used to be its newest guide and nothing else, which was
    # true while the page was a heading plus a list: the only thing that could
    # change its bytes was a new guide. It is not true now. Each hub carries its
    # own prose from hub_bodies.py, and /luxury/'s comes from VEHICLE_BODY, so
    # editing that file changes eighteen pages without touching a single
    # article -- and the sitemap would go on reporting the old date, which is
    # the "not-newer lastmod tells the crawler not to bother" failure the
    # comment above already describes for articles. Take the later of the two
    # inputs. git_date() returns None for an uncommitted file, so this degrades
    # to the guide date rather than inventing one.
    _hub_src = git_date(os.path.join(ROOT, 'hub_bodies.py'))
    if _hub_src:
        urls = [(u, max(d or '', _hub_src) if u.rstrip('/').rsplit('/', 1)[-1]
                 in ('brakes', 'wheels-tires', 'electrical', 'tonneau', 'tuning',
                     'suspension', 'exhaust', 'luxury', 'cold-air-intakes')
                 else d) for u, d in urls]


    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, d in urls:
        sm.append(f'  <url><loc>{u}</loc></url>' if d is None
                  else f'  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>')
    sm.append('</urlset>')
    open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(sm) + '\n')

    open(os.path.join(OUT, 'robots.txt'), 'w', encoding='utf-8').write(
        'User-agent: *\nAllow: /\n\n'
        f'Sitemap: {DOMAIN}/sitemap.xml\n')

    # ads.txt authorises which ad networks may sell this site's inventory. It is
    # generated rather than hand-written so it cannot drift from ADSENSE_CLIENT:
    # if the publisher ID changes, the ads.txt changes with it.
    #
    # The line names google.com and the account's certification authority ID
    # (f08c47fec0942fa0), which is Google's fixed value across all publishers --
    # it is not per-account and is not a secret. Written only when a client is
    # configured; an empty or wrong ads.txt is worse than none, because AdSense
    # reads a present file as a claim about who may sell.
    if ADSENSE_CLIENT:
        pub = ADSENSE_CLIENT.replace('ca-', '', 1)
        open(os.path.join(OUT, 'ads.txt'), 'w', encoding='utf-8').write(
            f'google.com, {pub}, DIRECT, f08c47fec0942fa0\n')
    print(f'  sitemap: {len(urls)} urls')


if __name__ == '__main__':
    print('building site ->', OUT)
    build()
    print('done')
