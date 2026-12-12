---
title:
  en: "Your Car's Speakers Are Held Back by a Three-Slider EQ. Android Infotainment Has an Escape Hatch Nobody Uses."
seo_title:
  en: "Android Automotive EQ: How a Third-Party App Reaches the Global Audio Mix"
seo_desc:
  en: "A session-0 audio effect needs one normal permission and reaches every app's sound. Why it works, why it is deprecated-but-alive, and what the driving-restriction rules actually allow."
slug: android-infotainment-global-eq
key_fact:
  en: "**A third-party Android app can equalize sound from Spotify, YouTube and SiriusXM without root, without ADB and without a screen-capture permission.** It attaches an `AudioEffect` to **audio session 0** — the device's global output mix — and the only permission required is `MODIFY_AUDIO_SETTINGS`, a normal permission granted at install. AudioFlinger enforces it, so removing it does not degrade to nothing, it refuses to attach."
fun_fact:
  en: "**The API that makes this possible is marked deprecated in Android's own documentation** — and deprecated is not removed. That word is the entire risk: an OEM build that ignores the global effect still lets the app report `ACTIVE` while producing no audible change. Measured on an API 35 automotive image, `dumpsys media.audio_flinger` reports `1 effects for session 0` with a real effect ID."
category: Electrical
# Declared, not scored. The scorer files this under `luxury` on the strength of the
# word "infotainment" appearing repeatedly -- the same signal that correctly sorts
# the Bentley and Audi screen guides. This one is not about luxury cars: it is about
# a platform-level mechanism that behaves identically in a Silverado and a Polestar,
# and it says so in the body. `general` is the honest filing ("applies whatever you
# drive"), and it stays hidden as a vehicle page until a second guide joins it --
# MIN_PAGES is 2.
vehicle: any
status: published
published: 2026-11-30
last_updated: 2026-11-30
---

# Your Car's Speakers Are Held Back by a Three-Slider EQ. Android Infotainment Has an Escape Hatch Nobody Uses.

## EN

**Modern cars ship with audio hardware that outclasses the software controlling it.** A
current pickup or SUV with a branded speaker package has more drivers, more amplifier
channels and more DSP headroom than the head unit's tone screen exposes, and the reason
is not a technical limit — it is that the equalizer in your car's settings app is a
closed system, and there has been no supported way to put a third-party one in front of
it.

On Android-based infotainment, that is no longer quite true, and the mechanism is
worth understanding because it changes what is possible in a car you already own.

### The thing I got wrong first

*Disclosure: I built the app that put me onto this. Everything below is checkable
against Android's own source and against `dumpsys` output on a live device, and the
limits section at the end is not decoration.*

The obvious answer is that a third-party app cannot touch other apps' audio. That is
correct for **recording** and wrong for **processing**, and the difference is the whole
subject.

Recording another app's output requires `MediaProjection` (with a consent dialog every
session) or `CAPTURE_AUDIO_OUTPUT`, which is signature-level and unavailable to any app
you install. But nothing needs to be recorded. Android's `AudioEffect` attaches to an
**audio session**, and session **0** is a special value meaning the device's global
output mix. Whatever the source — Spotify, a podcast, satellite radio over IP, a
Bluetooth stream — its samples pass through that mix before reaching the amplifier.

So you attach a `DynamicsProcessing` effect to session 0, shape the curve, and every
app is equalized at once. No per-app hooks, no audio routing interception, no capture.

### The permission is one line, and it is actually enforced

This is the part that makes people skeptical, reasonably. A "modify global audio" power
sounds like something that should require root.

It requires `MODIFY_AUDIO_SETTINGS` — a **normal** permission, granted at install time
with no dialog. And this is not permissions theatre: AudioFlinger checks it. A
session-0 effect request goes through the audio-flinger permission path, and a caller
without `MODIFY_AUDIO_SETTINGS` is refused rather than quietly served a no-op. Delete
the declaration from the manifest and the effect does not silently do nothing — it
fails to attach.

That check is also the reason the approach survives Play review: you are asking for a
power Android grants, gated by a check Android performs.

### "Deprecated" is the honest caveat, and it is a real one

Google's own documentation for `AudioEffect` — the parent class of both
`DynamicsProcessing` and `Equalizer` — says:

> "attaching insert effects (equalizer, bass boost, virtualizer) to the global audio
> output mix by use of session 0 is deprecated"

Deprecated is not removed. The API works, it is still in the platform, and it still
behaves on an API 35 automotive image — `dumpsys media.audio_flinger` shows
`1 effects for session 0` against a live effect ID, with the state row reading `y` for
enabled.

But the word is doing real work, and anyone evaluating this should read it as a warning
about a specific failure mode: **a vendor build can ignore the global effect while
letting the app believe it succeeded.** In the app's own diagnostics that shows up as
"connected and applying" over a global mix the HAL is not running. This is the single
most likely cause of a one-star review that says "did nothing in my car," and it is
indistinguishable from a bug unless the app tells you which one happened.

Which is why a competent implementation of this has to show its own state rather than
assume it: read the effect's actual attachment, state and enabled flag from the
framework and put that on screen. If the car's audio HAL is ignoring the request, the
user should learn that from the app in the first minute, not from a month of thinking
their hearing is failing.

### Why a graphic EQ alone would not have been enough

Here is the part that separates a useful car equalizer from a slider panel, and it is
audio engineering rather than Android.

A dull factory stereo is usually dull for two reasons at once. The door speakers roll
off below roughly 60 Hz, so the low end is thin and the amplifier has no headroom to fix
it. And the mids are masked, so vocals sit back and the whole mix reads as muddy.
Dragging the bass and treble sliders up makes it louder and harsher, not richer — and on
a factory amplifier with a fixed gain structure, it clips.

A curve that actually fixes this is four stages, not one:

| stage | what it does | why it is there |
|---|---|---|
| **pre-EQ gain** | a broad tonal shape | sets the character before anything dynamic happens |
| **multiband compression** | lifts quiet bands *toward* the loud ones | fills in a thin low end by raising level only where there is signal to raise — this is what makes the change sound *fuller* rather than *louder* |
| **post-EQ trim** | corrects the tonal shift the compression introduced | keeps the result balanced instead of just denser |
| **limiter** | catches the peaks the first three created | so the improvement does not arrive as clipping |

`DynamicsProcessing` in Android does all four in one effect, per band, which is why it is
the right primitive here and a plain `Equalizer` is not.

The compressor also solves a practical problem: it is the only stage whose effect is
audible within about a second. That matters if you want to demonstrate the difference
immediately, and it is why a short preview is convincing at all — the difference is
tone, not volume, so it does not read as someone quietly turning the volume up.

### The rule that makes most car EQ apps frustrating, and how to actually satisfy it

Anyone who has used a car equalizer app knows the complaint: "most of the presets
disappear while you are moving." That is not the developer being lazy. Google's driver
distraction rules restrict what a moving vehicle may display.

The rule is Google's; the number is readable at runtime. `CarUxRestrictionsManager` is in
`platforms/android-35/optional/android.car.jar` and is **not** `@SystemApi` — the
`CarDrivingStateManager` next to it is, and that one you cannot use. The public one
exposes:

- `isRequiresDistractionOptimization()` — are restrictions in force right now
- `getMaxCumulativeContentItems()` — how many list items may be shown
- `getMaxContentDepth()` — how many levels deep

Three design consequences follow, and they are the difference between an app that feels
broken in motion and one that does not:

1. **Flat, never nested.** A `Sub-bass` group under `Bass` under `Music` spends the depth
   budget and then the entire branch goes blank. One screen, no hierarchy.
2. **Draw exactly the number the car reports.** Do not hardcode four, do not hardcode
   six. Ask, and fill that count — the experience becomes "the allowed number of presets,
   always full" instead of "some presets are missing."
3. **Keep the active setting outside the list.** This is the part people miss. The
   restriction governs *UI items*. The currently applied curve is not a list item — it
   can live in a fixed header that is always visible. And the audio effect itself has no
   restriction whatsoever.

That last point answers the question every driver asks first: **the setting you chose
never disappears while you are driving.** What is limited is how much of the *menu* you
can browse, nothing else.

### What this changes about cars you already own

The interesting part is not that one app exists. It is that the gate everyone assumes is
there — "you cannot improve your car's sound without replacing hardware" — is mostly an
absence of effort, not a technical wall.

Three things are true on Android-based infotainment:

- **The hardware is usually already good.** Branded speaker packages in current trucks and
  SUVs are genuinely capable. The bottleneck is the curve, and the curve is software —
  which is why the money in this category goes to screens instead. Bentley will retrofit a
  larger, faster display into a second-generation Continental GT at a price it has not
  published, and [that upgrade deletes most of the climate buttons below
  it](article:bentley-infotainment-upgrade). A curve costs nothing and takes nothing away.
- **The audio path is reachable from a normal app.** One normal permission, checked by the
  framework, no root and no ADB.
- **The driving-restriction rules do not forbid this.** They restrict a menu's size, not
  whether an effect may run.

Which means the ceiling on your car's sound is currently set by which apps exist, not by
what the platform allows. That is a much better problem to have.

### What to check before installing anything that claims this

Because the mechanism is legitimate, it also attracts apps that claim it and do not
deliver. Four checks that separate them:

**Does it tell you the effect is actually active?** An app that cannot show you the
framework's own state cannot distinguish "working" from "this car ignores the global
mix." Ask for the diagnostic, not a promise.

**Does it need a PC?** Some apps in this space attach per-app instead of to the global
mix, by enumerating individual audio sessions. That is more reliable across vendor builds
— but it requires `pm grant ... android.permission.DUMP` over a USB cable, because
`DUMP` is a signature-level permission. That is a defensible engineering choice and a
terrible consumer product. Know which one you are buying.

**Does the listing name what it cannot do?** The one shipped example in this category,
[MCEqual for Google built-in vehicles](article:mcequal-equalizer-app), states outright
that AM/FM and satellite SiriusXM do not pass through the session it attaches to. It was
listed at $3.99 one-time when we read it on 16 November 2026 — store figures move, and
that is why the date is here. A developer who publishes the list of sources their app
cannot reach has told you they understand the audio path. One who claims everything is a
warning.

**Does it respect the moving-vehicle rules, or just ignore them?** An app that draws all
of its presets while you are driving is either not using `CarUxRestrictionsManager` or
not shipping to cars that enforce it. Either way, it will behave unpredictably on yours.

### The honest limits

This is not a replacement for proper DSP, and it will not fix a blown speaker. Explicitly:

- **It cannot help if your head unit's HAL ignores the global mix.** That is a vendor
  build property, not something an app can work around. The only defence is a
  diagnostic that says so plainly.
- **It has no access to per-channel control** through the global mix — no individual
  time alignment for each door, no per-seat tuning. That requires either a factory DSP or
  a hardware DSP.
- **It cannot repair a source that is already damaged.** Lossy Bluetooth codecs at low
  bitrate stay lossy. A curve changes the balance, not the information.
- **A deprecated API is a risk term, not a guarantee.** An Android release could remove
  session-0 effect attachment. It has not, across the versions in service today, but
  "deprecated" is the platform telling you the direction of travel.
- **Measured on emulators, not on every car.** The behaviour that varies most between
  vehicles — whether the global mix is honoured — is exactly the behaviour an emulator
  cannot test. The framework state can be verified there; the sound cannot.

The reasonable expectation is that a car with good speakers and a mediocre factory curve
sounds noticeably better, immediately, through apps the driver already uses. Not that the
speaker package you already paid for has been replaced with a better one.

That is still a large return for a software setting — and it is one that has been sitting
behind a locked menu in your dashboard for years.

## Sources

This one is a technical claim about Android's audio framework, and it is checkable
against two things that are not us.

- **Android's own source and documentation**, for the effect API and its deprecation
  status. Deprecated is not removed, which is the whole basis of the "this works but is
  not guaranteed" section above — the word is the platform telling you the direction of
  travel, not announcing a removal.
- **`dumpsys media.audio_flinger` on a live API 35 automotive image**, which is where
  the session-0 finding comes from: it reports `1 effects for session 0` with a real
  effect ID when the global mix is attached. That output is the framework confirming an
  effect exists and is bound to the output mix; it is not a measurement of sound.

**The gap, stated plainly.** The behaviour that varies most between vehicles — whether a
given OEM build honours the global mix — is exactly the behaviour an emulator cannot
test. An emulator can show the effect attached; it cannot show you whether your car's
head unit will route audio through it. Every claim here is about framework state, and
the article says so at the point each one is made rather than only here.

Nothing in this guide quotes the app's marketing copy as evidence for how it behaves.
