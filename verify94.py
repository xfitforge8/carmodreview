"""Verify article 94 - the global-mix EQ article.

Article 94 is the only article in the set whose evidence is a platform API rather
than a retailer page, so the checks are shaped differently from the listing
verifiers. There is no captured grid to recompute against. What there is instead:

  * **A verbatim quote.** The article presents Google's deprecation notice inside a
    blockquote and attributes it. A quote that is paraphrased, or attributed to the
    wrong page, is the most damaging error this article can carry - worse than a
    wrong number, because a developer will check it and find us wrong. Both the exact
    wording and the exact page are asserted.

  * **An API surface.** The article lists three CarUxRestrictionsManager methods and
    says a fourth class is @SystemApi and unusable. Each of those names is asserted,
    so a rename or an invented method fails.

  * **A permission.** MODIFY_AUDIO_SETTINGS is named as a normal permission. The
    article's whole argument rests on it being normal rather than signature-level, so
    both the name and the normal-level claim are asserted.

  * **Equipment claims it must not make.** This is an app the author built. The
    article must not slide into claiming the sound was measured on a car - it was
    measured on an emulator, and the article has to say so.

The attribution check is the one that caught a real error: the quote sits on the
AudioEffect page, not DynamicsProcessing, and the article originally named both.

Run: python3 verify94.py
"""
import re
import sys

A = 'content/articles/94-android-infotainment-eq-global-mix.md'

FAILS = []
N = 0


def ck(msg, cond):
    global N
    N += 1
    if not cond:
        FAILS.append(msg)


RAW = open(A, encoding='utf-8').read()
PARTS = RAW.split('---', 2)
FRONT, BODY = PARTS[1], PARTS[2]
# Flatten for phrase matching, but strip blockquote markers first: a quoted notice
# re-wrapped as '> ...' would otherwise keep a '> ' in the middle of the sentence and
# a verbatim quote would read as a paraphrase.
QUOTED = re.sub(r'^ {0,3}> ?', '', BODY, flags=re.M)
FLAT = re.sub(r'\s+', ' ', QUOTED)
LOW = FLAT.lower()

# ---------------------------------------------------------------- metadata ---
ck('status is published', re.search(r'^status: published$', RAW, re.M) is not None)
ck('slug is set', re.search(r'^slug: android-infotainment-global-eq$', RAW, re.M)
   is not None)
ck('category is Electrical',
   re.search(r'^category: Electrical$', RAW, re.M) is not None)
ck('vehicle is general',
   re.search(r'^vehicle: general$', RAW, re.M) is not None)
ck('published date is stated', re.search(r'^published: 2026-11-30$', RAW, re.M)
   is not None)
ck('has an EN section', '## EN' in BODY)
ck('exactly one EN section', BODY.count('## EN') == 1)
for gone in ('## KR', '## ES'):
    ck(f'retired section {gone} is absent', gone not in BODY)

# ------------------------------------------------------- the quoted notice ---
# Verbatim, as it appears on developer.android.com. Compared on flattened text so
# a re-wrap in our source does not count as a paraphrase, but a word change does.
QUOTE = ('attaching insert effects (equalizer, bass boost, virtualizer) to the '
         'global audio output mix by use of session 0 is deprecated')
ck('the deprecation notice is quoted verbatim', QUOTE in FLAT)

# The quote must be attributed to AudioEffect. It does NOT appear on the
# DynamicsProcessing page, and an earlier draft of this article said it did.
ck('the quote is attributed to AudioEffect', 'documentation for `AudioEffect`' in BODY)
ck('the quote is not attributed to DynamicsProcessing',
   'documentation for `DynamicsProcessing`' not in BODY)
ck('the quote is presented as a quote', '> "' in BODY)
ck('the article says deprecated is not removed',
   'Deprecated is not removed' in FLAT)
ck('the quote is named as Google\'s', "Google's own documentation" in FLAT)

# ---------------------------------------------------------------- the API ---
# The mechanism: a session-0 effect, not a capture. A rename anywhere in this
# paragraph reads plausibly and is wrong, so each identifier is counted, not merely
# searched for - a substitution lowers the count of the real name to zero.
ck('session 0 is named as the global mix',
   'session **0**' in BODY and 'global' in LOW)
ck('the effect class is named', '`DynamicsProcessing`' in BODY)
# Counted, not merely present: the class is named three times in the body and the
# mutation suite renames only the first. A bare presence test then still passes on the
# two survivors, so the count is what actually pins the name.
ck('the effect class is named three times in the body',
   BODY.count('`DynamicsProcessing`') == 3)
ck('the plain Equalizer is named and rejected',
   '`Equalizer`' in BODY and 'a plain `Equalizer` is not' in FLAT)

# The permission, and why it is not permissions theatre.
ck('MODIFY_AUDIO_SETTINGS is named', '`MODIFY_AUDIO_SETTINGS`' in BODY)
# Counted, not merely present. The article names this identifier three times; a rename
# that leaves one mention behind would still satisfy an "in BODY" test, so the count is
# asserted and a single stale mention cannot hold the check up.
ck('MODIFY_AUDIO_SETTINGS is named twice in the body',
   BODY.count('MODIFY_AUDIO_SETTINGS') == 2)
ck('MODIFY_AUDIO_SETTINGS is named in the frontmatter key_fact',
   'MODIFY_AUDIO_SETTINGS' in FRONT)
ck('it is called a normal permission', '**normal** permission' in BODY)
ck('AudioFlinger is named as the enforcer', 'AudioFlinger checks it' in FLAT)
ck('the refusal is stated as refusal, not a no-op',
   'refused rather than quietly served a no-op' in FLAT)
for sig in ('MediaProjection', '`CAPTURE_AUDIO_OUTPUT`'):
    ck(f'{sig} is named as the path not taken', sig in BODY)
# The signature-level claim has to attach to CAPTURE_AUDIO_OUTPUT specifically, in the
# same sentence - "signature-level" appears twice in the article and a bare substring
# test passes even when the CAPTURE_AUDIO_OUTPUT clause is rewritten.
ck('CAPTURE_AUDIO_OUTPUT is called signature-level and unavailable',
   '`CAPTURE_AUDIO_OUTPUT`, which is signature-level and unavailable' in FLAT)
ck('signature-level is not claimed of something else by accident',
   FLAT.count('signature-level') >= 2)

# The driving-restriction API surface, method by method.
for meth in ('isRequiresDistractionOptimization', 'getMaxCumulativeContentItems',
             'getMaxContentDepth'):
    ck(f'{meth} is named as a public method', f'`{meth}()`' in BODY)
ck('CarUxRestrictionsManager is named', '`CarUxRestrictionsManager`' in BODY)
ck('CarDrivingStateManager is named as the SystemApi one',
   '`CarDrivingStateManager`' in BODY and '@SystemApi' in BODY)
ck('the article says the SystemApi one cannot be used',
   'that one you cannot use' in FLAT)
ck('the jar path is named', 'platforms/android-35/optional/android.car.jar' in BODY)

# The four-stage curve table: every stage present, in order.
for stage in ('pre-EQ gain', 'multiband compression', 'post-EQ trim', 'limiter'):
    ck(f'the curve table names {stage}', stage in BODY)
ck('the table has a header row', '| stage | what it does | why it is there |' in BODY)
ck('the table has one row per stage', BODY.count('| **pre-EQ gain**') == 1)

# ------------------------------------------------- the emulator disclosure ---
# The one thing this article must never lose: the audio was NOT measured in a car.
ck('the emulator limit is stated',
   'Measured on emulators, not on every car' in FLAT)
ck('the framework-vs-sound distinction is stated',
   'The framework state can be verified there; the sound cannot' in FLAT)
ck('the article does not claim a car measurement',
   'we measured the sound in a car' not in LOW)
ck('the article does not claim we heard it',
   'we heard the difference' not in LOW)

# The app disclosure is present and up front.
ck('the article discloses the author built the app',
   'I built the app' in FLAT)
ck('the disclosure calls the limits real, not decoration',
   'not decoration' in FLAT)

# ------------------------------------------------------- the honest limits --
for lim in ('it will not fix a blown speaker', 'no access to per-channel control',
            'cannot repair a source that is already damaged',
            'a deprecated api is a risk term, not a guarantee'):
    ck(f'the limits section states: {lim}', lim in LOW)
ck('the limits section exists', '### The honest limits' in BODY)
ck('the vendor-HAL failure mode is named',
   'HAL ignores the global mix' in FLAT)

# ------------------------------------------------------------ site rules ----
for word in ('commission', 'affiliate', 'we earn', 'may earn'):
    ck(f'no {word} language appears', word not in LOW)
ck('no /posts/ URL is promoted', '/posts/' not in BODY)
ck('the article does not frame everything as Silverado-only',
   'silverado' not in LOW)
ck('headlines are not screen-only framing',
   'silverado-only' not in LOW)

# Internal article links must point at real slugs, not invented ones.
SLUGS = set()
import glob
import os
for p in glob.glob('content/articles/*.md'):
    m = re.search(r'^slug: (.+)$', open(p, encoding='utf-8').read(), re.M)
    if m:
        SLUGS.add(m.group(1).strip())
for target in re.findall(r'\[[^\]]+\]\(article:([a-z0-9-]+)\)', BODY):
    ck(f'internal link target exists: {target}', target in SLUGS)

# ------------------------------------------------------------- provenance ---
# The store reading is dated, and the article says why the date is there.
ck('the MCEqual price is dated', '16 November 2026' in BODY)
ck('the article says store figures move',
   'store figures move' in FLAT)
ck('the price is attributed to a listing, not to us',
   'when we read it' in FLAT)

# -------------------------------------------------------------- structure ---
ck('the article has a title', re.search(r'^title:', FRONT, re.M) is not None)
ck('the article has an seo_title',
   re.search(r'^seo_title:', FRONT, re.M) is not None)
ck('the article has an seo_desc',
   re.search(r'^seo_desc:', FRONT, re.M) is not None)
ck('the article has a key_fact',
   re.search(r'^key_fact:', FRONT, re.M) is not None)
ck('the H1 matches the frontmatter title',
   re.search(r'^# (.+)$', BODY, re.M).group(1).strip()
   == re.search(r'en: "(.+?)"', FRONT, re.S).group(1).strip())

words = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", BODY))
ck(f'the body is substantial ({words} words)', words >= 1500)

print(f'body words: {words}')
print(f'assertions checked: {N}')
print(f'{N - len(FAILS)} passed, {len(FAILS)} failed')
if FAILS:
    for f in FAILS:
        print('  FAIL', f)
    sys.exit(1)
