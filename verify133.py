#!/usr/bin/env python3
"""Re-derive every figure in 133-raptor-grille-lights-video-review.md from the captures.

The article's argument is a set of *absences* -- what the video does not say --
and an absence is the easiest kind of claim to get wrong, because a bad regex
returns zero and zero reads as a finding. So the pattern sets live in
grilllights2026.py, this file exercises them against strings that must match
before trusting the strings that do not, and the two absence claims that carry
the article are checked both ways:

  * "no specification is stated in the video" is only meaningful if the same
    patterns DO fire on the product page, which publishes all of them.
  * "zero DOT/SAE/FMVSS/certification" is only meaningful if the page is the
    real page, so its distinctive strings are asserted too.

The arithmetic (30 W per kit vs 15 chips x 2 W per pod) is recomputed rather
than quoted, so a change to either figure breaks a check.

Run: python3 verify133.py
"""
import re
import sys

import grilllights2026 as G

MD = 'content/articles/133-raptor-grille-lights-video-review.md'
CHECKS = [0]
FAILS = []


def check(ok, label, detail=None):
    CHECKS[0] += 1
    if not ok:
        FAILS.append('%s  %r' % (label, detail))


def main():
    sp = G.spoken()
    li = G.listing()
    meta = G.meta()
    desc = meta['description']
    v = G.variants()
    md = re.sub(r'\s+', ' ', open(MD, encoding='utf-8').read())

    # --- the regexes must fire where they are supposed to ----------------
    # Before any absence is trusted, prove each pattern finds its target in
    # text that definitely contains it.
    for spec, pats in G.SPECS.items():
        check(G.found(pats, li), 'pattern for %r matches the product page' % spec)
    check(G.word('the 15 amp fuse', 'amp') == 1, 'word() finds amp in a sentence')
    check(G.word('an example', 'amp') == 0, 'word() does not find amp inside "example"')

    # --- the video -------------------------------------------------------
    words = len(sp.split())
    check(words == 3455, 'the transcript reduces to 3,455 spoken words', words)
    check(len(G.segments()) == 531,
          '531 of the 532 cues carry new text', len(G.segments()))

    u = G.units(sp)
    check(len(u) == 3, 'three numbers carry a unit in the video', len(u))
    check(sorted(k for k, _ in u) == ['amp', 'second', 'second'],
          'they are one amp figure and two second figures', u)
    check('15 amp' in sp, 'the amp figure is the 15 amp fuse')
    check(sp.lower().count('60 seconds') == 2,
          '60 seconds appears twice', sp.lower().count('60 seconds'))
    check(not any(k in ('watt', 'lumen', 'volt', 'dollar', 'inch') for k, _ in u),
          'no watt, lumen, volt, dollar or inch figure is spoken', u)

    check(sum(G.word(sp, t) for t in G.LEGAL) == 0,
          'the video says none of the legal vocabulary',
          {t: G.word(sp, t) for t in G.LEGAL if G.word(sp, t)})

    stated = [k for k, pats in G.SPECS.items() if G.found(pats, sp)]
    check(stated == ['Pod count'], 'of nine specs only pod count is spoken', stated)
    check(len(G.SPECS) - len(stated) == 8, 'eight specifications are absent from speech',
          len(G.SPECS) - len(stated))

    # Pod count is spoken because he says "four lights"; nothing else is.
    check('four lights' in sp.lower(), 'he says "four lights"', None)
    check(len(re.findall(r'\bfour lights\b', sp, re.I)) == 2,
          '"four lights" is said twice', len(re.findall(r'\bfour lights\b', sp, re.I)))

    # --- the page --------------------------------------------------------
    # 17,290 chars is the COMPLETE page, to the footer. An earlier capture
    # stopped at 15,857 mid-review and was used for absence claims before that
    # was caught; the length check is what would have caught it. Two facts
    # confirm the tail is present: the footer's copyright line and the review
    # histogram, neither of which exists above the truncation point.
    check(len(li.strip()) == 17290, 'the listing capture is 17,290 chars', len(li.strip()))
    check('View cart' in li and 'Underground Lighting' in li[-400:],
          'the capture runs to the cart footer', li[-80:])
    check(G.histogram() == {5: (15, 88), 4: (2, 12), 3: (0, 0), 2: (0, 0), 1: (0, 0)},
          'the rating summary is 15/2/0/0/0', G.histogram())
    for q in ['30 W per kit', '300 lm per pod', '15 high-output LED chips',
              '2.25 x 0.5 x 0.25 inches', '12V', 'IP67', '1 Year Warranty', '$99.99',
              'Are grille lights legal', 'Yes, white and amber grille lights are legal',
              'Legality depends on your state or local laws',
              'Add an inline fuse if your power source is not already fused',
              'An inline fuse is not included', 'a flat mounting surface at least 2.25 inches wide',
              'Function', 'Accent Lighting']:
        check(q in li, 'the page publishes %r' % q)

    # The illegal-marking absence: five words, zero hits, on the real page.
    for q in ('DOT', 'SAE', 'FMVSS', 'certif', 'approv'):
        check(re.search(q, li, re.I) is None,
              'the page never says %r' % q, re.findall(q, li, re.I)[:3])
    check(li.count('legal') == 3, 'the page says "legal" three times', li.count('legal'))
    check(li.count('Legality') == 1, 'and "Legality" once, capitalised', li.count('Legality'))
    check(li.lower().count('warranty') == 6,
          'warranty appears six times on the full page', li.lower().count('warranty'))
    check(li.count('1 Year Warranty') == 2,
          '"1 Year Warranty" appears twice', li.count('1 Year Warranty'))
    check(li.count('lumens') == 1 and li.count('lumen') == 1,
          'lumen/lumens each appear once', (li.count('lumen'), li.count('lumens')))
    # No thermal information anywhere: the article's argument for the lower
    # wattage figure rests on this absence, so it is asserted, not assumed.
    for q in ('heatsink', 'heat sink', 'thermal', 'housing', 'aluminum'):
        check(re.search(q, li, re.I) is None, 'the page never says %r' % q,
              re.findall(q, li, re.I)[:3])

    # --- the taps question, which is three-way ---------------------------
    # The article's claim is that the page contradicts itself about whether
    # connectors ship in the box. Each of the three sentences is asserted, so
    # the contradiction cannot quietly resolve into one voice.
    check('All wires and tape included for easy installation' in li,
          'the page headline says all wires are included', None)
    check('A fuse tap is the recommended connection' in li,
          'the guide calls a fuse tap the recommended connection', None)
    check('fuse tap or wire connectors' in li,
          'the tool list asks you to supply a fuse tap or wire connectors', None)
    check('An inline fuse is not included' in li,
          'the guide says an inline fuse is not included', None)
    check(re.search(r'\bwire taps\b', li, re.I) is None,
          'the page never uses the phrase "wire taps"', re.findall(r'wire taps', li, re.I))
    # But it does say "wire tap" once, in a review -- which is why the article
    # attributes that phrase to the reviewer and not to the page.
    check(len(re.findall(r'\bwire tap\b', li, re.I)) == 1,
          'and says "wire tap" exactly once, in the Frontier review',
          re.findall(r'\bwire taps?\b', li, re.I))
    check('3, 4 or 5 LED grill light pods (by kit)' in li
          and 'and 3M adhesive tape' in li,
          'What\'s Included names pods, harness, extension wire and tape only', None)
    # "adhesive tape" contains "tap": a substring test here returns a confident
    # wrong answer in the direction that matters, so require a whole word and
    # prove the whole-word test can see one when it exists.
    check(G.word("a fuse tap and a wire tap", 'tap') == 2,
          'word() finds tap as its own word', G.word("a fuse tap and a wire tap", 'tap'))
    check(G.word("3M adhesive tape", 'tap') == 0,
          'word() does not find tap inside "tape"', G.word("3M adhesive tape", 'tap'))
    check(G.word(li[li.index("What's Included"):li.index("What's Included") + 260], 'tap') == 0,
          'What\'s Included names no tap of any kind', None)
    # The host's own words, which differ from his kit description one minute
    # earlier -- and his "they've included these wire taps" is in the speech,
    # which is what makes the article's "confusing bit" framing honest.
    check('some zip ties, some taps, and then' in sp,
          'he names "some taps" in the box at 2:07', None)
    check("they've included these wire taps" in sp,
          'and calls them included wire taps at 2:36', None)
    check('just separately' in sp, 'while buying the fuse tap separately', None)

    # --- the customer reviews --------------------------------------------
    rev = G.reviews()
    rev1 = re.sub(r'\s+', ' ', rev)
    check(len(rev) > 4000, 'the review block was captured, not truncated', len(rev))
    check(rev.strip().startswith('5 stars: 15'), 'it starts at the rating summary', rev[:20])
    # Seven quotes, five reviewers (Jason hott's one review is quoted twice).
    check(all(t in rev1 for _, t in G.REVIEWS.values()),
          'all seven quoted reviews are in the capture',
          [k for k, (_, t) in G.REVIEWS.items() if t not in rev1])
    check(len(G.REVIEWS) == 7, 'seven quotes', len(G.REVIEWS))
    check(len(G.REVIEWERS) == 5, 'from five reviewers', sorted(G.REVIEWERS))
    check(all(w in rev for w in G.REVIEWERS), 'each reviewer name is on the page',
          [w for w in G.REVIEWERS if w not in rev])
    # The reviewer's misspelling is preserved, not corrected.
    check('alchole' in rev and 'alchole' in md,
          'the article keeps the reviewer spelling "alchole"', None)
    check('alcohol' not in rev.lower().replace('alchole', ''),
          'and "alcohol" is the host\'s word, not the reviewer\'s', None)
    check('number 28 in the fuse box' in rev, 'the Sierra owner names fuse 28', None)
    check('2026 Sierra 3.0L SLT' in rev, 'on a 2026 Sierra 3.0L SLT', None)
    check('2025 Ranger Raptor' in rev, 'and the upfitter owner a 2025 Ranger Raptor', None)
    check(rev.count('★') == 5, 'one five-glyph star run sits with the (17)', rev.count('★'))
    check('(17)' in li, 'the widget prints (17)', None)
    # The article says step 1 checks the grille by eye, so step 1 must exist
    # and must be about the mounting surface rather than about lighting it up.
    check('1. Hold the pods against the grille and check that each spot has a flat surface '
          'at least 2.25 in. wide.' in re.sub(r'\s+', ' ', li),
          'page step 1 checks the mounting surface, by eye', None)
    check('about 30 seconds' in li and sp.lower().count('60 seconds') == 2,
          'page says 30 s, host says 60 s twice', None)

    # --- the rendered page -----------------------------------------------
    # build.py converts straight quotes to typographic ones, so a rendered
    # check must normalise BOTH sides. Doing it on one side only is how a
    # string that renders correctly reads as missing.
    try:
        page = open('docs/electrical/raptor-grille-lights-video-review.html',
                    encoding='utf-8').read()
    except FileNotFoundError:
        page = ''
    if page:
        ptext = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', page))
        ptext = ptext.replace(chr(0x201c), '"').replace(chr(0x201d), '"')
        ptext = ptext.replace(chr(0x2019), "'").replace(chr(0x2018), "'")
        for q in ['3,455', '17,290', '15 (88%)', 'alchole', 'number 28',
                  'I believe uh is 29', 'Seventeen reviews', 'like 60 seconds',
                  'identification lamps', '2032 mm', '120 W', '$15 per extra pod',
                  'the only fuse number any of them commits to']:
            check(q in ptext, 'the built page prints %r' % q)
        for q in ('An inline fuse is not included', 'fuse tap or wire connectors',
                  'all wires and tape included'):
            check(q.lower() in ptext.lower(), 'the built page prints %r' % q)
        for stale in ('15,857', 'twenty photographs', 'worth the $10',
                      'a step the printed', 'nine minutes'):
            check(stale not in ptext, 'the built page does not print %r' % stale)
    check('2W each' in desc, 'the description states 2W per chip', None)
    check('15-watt halogen' in desc, 'the description claims 15-watt halogen equivalence', None)
    check('Power: 2W per LED' in desc, 'the description repeats 2W per LED as a spec line', None)
    check('30 W' not in desc, 'the description does not state 30 W', None)

    chips, w_chip = 15, 2
    per_pod = chips * w_chip
    check(per_pod == 30, '15 chips x 2 W is 30 W per pod', per_pod)
    for n, ratio in ((3, 3), (4, 4), (5, 5)):
        check(per_pod / (30 / n) == ratio,
              'a %d-pod kit disagrees by %dx' % (n, ratio), per_pod / (30 / n))

    check(abs(G.amps(30) - 2.5) < 1e-9, '30 W at 12 V is 2.5 A', G.amps(30))
    check(abs(G.amps(per_pod * 4) - 10.0) < 1e-9,
          'four pods at 30 W each is 10.0 A', G.amps(per_pod * 4))
    check(G.amps(per_pod * 4) < 15 and G.amps(30) < 15,
          'both readings sit inside the 15 A fuse', None)

    # --- the variants ----------------------------------------------------
    check(len(v) == 6, 'six SKUs', len(v))
    check(all(x['available'] for x in v), 'all six are in stock', None)
    by = {}
    for x in v:
        colour, style = [s.strip() for s in x['title'].split('/')]
        by[(colour, int(style.split(' ')[0]))] = x['price']
    check(set(by) == {(c, n) for c in ('Amber', 'White') for n in (3, 4, 5)},
          'three pod counts in two colours', sorted(by))
    for n in (3, 4, 5):
        check(by[('Amber', n)] == by[('White', n)],
              'colour is free at %d pods' % n, (by[('Amber', n)], by[('White', n)]))
    check(by[('Amber', 3)] == 99.99 and by[('Amber', 5)] == 129.99,
          'prices run $99.99 to $129.99', (by[('Amber', 3)], by[('Amber', 5)]))
    check(abs((by[('Amber', 5)] - by[('Amber', 3)]) - 30) < 1e-6,
          'three to five pods is $30, i.e. $15 a pod',
          by[('Amber', 5)] - by[('Amber', 3)])
    check(len({x['sku'].lower() for x in v}) == 6, 'all six SKUs are distinct', None)

    # --- the video's own metadata ---------------------------------------
    check(meta['length_seconds'] == 1101, 'the video is 1,101 s (18:21)',
          meta['length_seconds'])
    check(G.timestamp(meta['length_seconds']) == '18:21', 'formatted as 18:21',
          G.timestamp(meta['length_seconds']))
    check(meta['view_count'] == 13132, '13,132 views', meta['view_count'])
    check(meta['like_count'] == 140, '140 likes', meta['like_count'])
    check(meta['upload_date'] == '20260227', 'published 27 Feb 2026', meta['upload_date'])
    check('Silverado' in meta['title'] and 'Silverado' in desc,
          'the title and description name the Silverado', None)
    check('silverado' not in sp.lower(),
          'the spoken track never names the Silverado', None)
    check(G.word(sp, 'Trail Boss') == 1, 'the spoken track names Trail Boss once',
          G.word(sp, 'Trail Boss'))

    # --- the standard ----------------------------------------------------
    fmvss = G.__dict__.get('_fmvss')
    check(round(2032 / 25.4, 1) == 80.0, '2032 mm is 80.0 inches', round(2032 / 25.4, 1))
    # The 6-12 inch window and the 2.25 in pod: the pod cannot set the spacing.
    check(2.25 < 6, 'the pod is narrower than the standard minimum spacing', 2.25)

    # --- copy -----------------------------------------------------------
    for phrase in ['18-minute', '18:21', '3,455', '531', '15 amp', '60 seconds',
                   '30 W per kit', '300 lm per pod', 'Fifteen chips at 2 W', '120 W',
                   '2.5 A', '10 A', '4×', '3×', '5×', '$99.99', '$119.99', '$129.99',
                   '$15 per extra pod', 'IP67', '12V', '2.25', 'identification lamps',
                   '6 to 12 inches', '2032 mm', '80 inches', 'DOT', 'SAE', 'FMVSS',
                   'active grille shutter', 'fuse tap', '17,290', 'Alien Tape',
                   'Ryobi', 'Trail Boss', '15 (88%)', '2 (12%)', 'Seventeen reviews',
                   'alchole', 'adhesive promoter', 'number 28', 'uplifter switch',
                   'you may want to use a', 'wire taps',
                   'All wires and tape included', 'upfitter']:
        check(phrase in md, 'article prints %r' % phrase)

    # The article must not claim the host's figment 29 is correct, nor that he
    # stated the reviewer's number: 29 is his guess and he hedges on it.
    check('I believe uh is 29' in md, 'article quotes the host hedging on 29', None)
    check(md.count('number 28') >= 1, 'and the reviewer names 28', None)

    for stale in ['Eight specifications are', 'nothing is stated', '30 W per pod on the page',
                  '4,000', 'legal in all 50', 'no fuse tap', '15,857',
                  'twenty photographs', 'more than a dozen times',
                  'The kit includes wire taps', 'nineteen', 'nine minutes',
                  'four-star-shaped', 'the only number any of them',
                  # Two claims withdrawn after the full page was captured:
                  # a fuse-tap price nothing sources, and the assertion that
                  # the printed steps skip the placement trial. Step 1 asks the
                  # reader to hold the pods against the grille; the article now
                  # says what actually differs rather than that nothing does.
                  'a step the printed', 'worth the $10']:
        check(stale not in md, 'article does not print %r' % stale)

    if FAILS:
        print('FAIL %d of %d checks' % (len(FAILS), CHECKS[0]))
        for f in FAILS:
            print('  -', f)
        sys.exit(1)
    print('PASS -- %d checks, all figures re-derived from the captures' % CHECKS[0])


if __name__ == '__main__':
    main()
