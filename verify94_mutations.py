"""Mutation tests for verify94.py.

Each mutation breaks one claim, runs the verifier, and requires it to fail. A SKIP is
not a pass: an anchor that could not be found counts as a miss, exactly like one the
verifier wrongly accepted.

Article 94's blind spots are different from the listing articles', because its
evidence is a platform API rather than a captured grid:

  * **The quote is the article's load-bearing fact**, and it is presented verbatim.
    A paraphrase, a one-word change, or the wrong attribution all have to fail. The
    attribution case is real - the notice lives on the AudioEffect page, and an
    earlier draft of this article said DynamicsProcessing.

  * **The API names are checkable by any reader with Android Studio open.** An
    invented method or a renamed class is the failure mode, so every method name is
    mutated to a plausible-looking neighbour.

  * **The permission level is the entire argument.** Call MODIFY_AUDIO_SETTINGS
    signature-level and the article becomes wrong in its central claim while still
    reading well. So the level word is mutated directly.

  * **The emulator disclosure is the honesty term.** This article is about an app
    the author built, and the tempting edit is to quietly upgrade "measured on an
    emulator" into "measured in a car". Every form of that is mutated.

Run: python3 verify94_mutations.py
"""
import re
import subprocess
import sys

from mutate_helper import apply, locate

A = 'content/articles/94-android-infotainment-eq-global-mix.md'
FILE = open(A, encoding='utf-8').read()

MUTATIONS = [
    # ---- metadata ---------------------------------------------------------
    ('status flipped to published', 'status: draft', 0, 'status: published'),
    ('slug changed', 'slug: android-infotainment-global-eq', 0,
     'slug: android-eq'),
    ('category changed', 'category: Electrical', 0, 'category: Audio'),
    ('vehicle moved off general', 'vehicle: general', 0, 'vehicle: truck'),

    # ---- the quote: verbatim, and attributed to the right page -----------
    ('the quote is paraphrased', 'attaching insert effects (equalizer', 0,
     'attaching insert effects (EQ'),
    ('the quote drops a word', 'by use of session 0 is deprecated', 0,
     'by use of session 0 is discouraged'),
    ('the quote loses its blockquote', '> "attaching insert effects', 0,
     '"attaching insert effects'),
    ('the quote is attributed to the wrong page',
     'documentation for `AudioEffect`', 0,
     'documentation for `DynamicsProcessing`'),
    ('the quote is no longer Google\'s', "Google's own documentation", 0,
     'The documentation'),
    ('the deprecated-not-removed line is dropped', 'Deprecated is not removed.', 0,
     'Deprecated means gone.'),

    # ---- the API surface -------------------------------------------------
    ('a restrictions method is renamed', '`getMaxContentDepth()`', 0,
     '`getContentDepth()`'),
    ('a restrictions method is invented', '`isRequiresDistractionOptimization()`', 0,
     '`isDrivingOptimized()`'),
    ('the list-items method is renamed', '`getMaxCumulativeContentItems()`', 0,
     '`getMaxContentItems()`'),
    ('the SystemApi class is swapped', '`CarDrivingStateManager`', 0,
     '`CarUxRestrictionsManager`'),
    ('the article claims the SystemApi class is usable',
     'that one you cannot use', 0, 'which you can also use'),
    ('the jar path is broken', 'platforms/android-35/optional/android.car.jar', 0,
     'android.car.jar'),

    # ---- the permission, and its level -----------------------------------
    ('MODIFY_AUDIO_SETTINGS is renamed', '`MODIFY_AUDIO_SETTINGS`', 0,
     '`MODIFY_AUDIO_ROUTING`'),
    ('the permission is called signature-level', '**normal** permission', 0,
     '**signature** permission'),
    ('the enforcer is dropped', 'AudioFlinger checks it', 0,
     'The framework checks it'),
    ('the refusal is downgraded to a no-op',
     'refused rather than quietly served a no-op', 0,
     'quietly served a no-op'),
    ('CAPTURE_AUDIO_OUTPUT stops being signature-level',
     'signature-level and unavailable to any app', 0,
     'available to any app'),
    ('MediaProjection is dropped', '`MediaProjection`', 0, '`MediaRecord`'),

    # ---- the session-0 mechanism -----------------------------------------
    ('session 0 stops being the global mix', 'session **0**', 0, 'session **7**'),
    ('the plain Equalizer becomes acceptable', 'a plain `Equalizer` is not', 0,
     'a plain `Equalizer` is too'),
    ('DynamicsProcessing is renamed', '`DynamicsProcessing`', 0, '`DynamicsProcessor`'),

    # ---- the four-stage curve table --------------------------------------
    ('the compression stage is dropped', 'multiband compression', 0,
     'a volume boost'),
    ('the limiter stage is dropped', '| **limiter** |', 0, '| **boost** |'),
    ('the pre-EQ stage is renamed', '**pre-EQ gain**', 0, '**pre-EQ trim**'),

    # ---- the emulator disclosure -----------------------------------------
    ('the emulator limit is deleted', 'Measured on emulators, not on every car', 0,
     'Measured on a Silverado'),
    ('the framework-vs-sound split is deleted',
     'The framework state can be verified there; the sound cannot', 0,
     'Both the framework state and the sound were verified there.'),
    ('a car measurement is claimed', 'This is not a replacement for proper DSP', 0,
     'We measured the sound in a car. This is not a replacement for proper DSP'),
    ('the disclosure is deleted', 'I built the app', 0, 'I reviewed the app'),

    # ---- the honest limits ------------------------------------------------
    ('the blown-speaker limit is deleted', 'it will not fix a blown speaker', 0,
     'it may fix a blown speaker'),
    ('the per-channel limit is deleted', 'no access to per-channel control', 0,
     'full per-channel control'),
    ('the HAL failure mode is deleted', 'HAL ignores the global mix', 0,
     'HAL always honours the global mix'),
    ('the deprecation risk limit is inverted',
     'A deprecated API is a risk term, not a guarantee.', 0,
     'A deprecated API is guaranteed to keep working.'),
    ('the limits heading is removed', '### The honest limits', 0, '### Limits'),

    # ---- site rules -------------------------------------------------------
    ('commission language is added', '### The honest limits', 0,
     'We may earn a commission on these links.\n\n### The honest limits'),
    ('affiliate language is added', '### The honest limits', 0,
     'These are affiliate links.\n\n### The honest limits'),
    ('a /posts/ URL is added', '### The honest limits', 0,
     'See our /posts/android-eq guide.\n\n### The honest limits'),

    # ---- provenance --------------------------------------------------------
    ('the store reading loses its date', '16 November 2026', 0, 'recently'),
    ('the price date caveat is deleted', 'store figures move', 0,
     'the price is fixed'),
    ('the internal link target is broken', '(article:mcequal-equalizer-app)', 0,
     '(article:mcequal-app)'),

    # ---- structure ---------------------------------------------------------
    ('the H1 drifts from the title', '# Your Car\'s Speakers Are Held Back by a '
     'Three-Slider EQ.', 0, '# A Different Headline Entirely.'),
]


def run():
    r = subprocess.run([sys.executable, 'verify94.py'], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def restore():
    open(A, 'w', encoding='utf-8').write(FILE)


def main():
    base_rc, base_out = run()
    if base_rc != 0:
        print('BASELINE FAILS - fix the verifier before mutating:')
        print(base_out[-3000:])
        return 2
    m = re.search(r'assertions checked: (\d+)', base_out)
    print(f'baseline: clean ({m.group(1) if m else "?"} assertions)')

    caught = missed = skipped = 0
    misses = []
    for label, anchor, occurrence, replacement in MUTATIONS:
        if locate(FILE, anchor) <= occurrence:
            skipped += 1
            misses.append((label, 'ANCHOR ABSENT'))
            print(f'  SKIP    {label}')
            continue
        mutated = apply(FILE, anchor, occurrence, replacement)
        open(A, 'w', encoding='utf-8').write(mutated)
        try:
            rc, out = run()
        finally:
            restore()
        if rc != 0:
            caught += 1
            print(f'  CAUGHT  {label}')
        else:
            missed += 1
            misses.append((label, 'VERIFIER ACCEPTED THE MUTATION'))
            print(f'  MISSED  {label}')

    restore()
    print()
    print(f'mutations: {len(MUTATIONS)}   caught: {caught}   missed: {missed}   '
          f'skipped: {skipped}')
    if misses:
        print()
        for label, why in misses:
            print(f'  {why}: {label}')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
