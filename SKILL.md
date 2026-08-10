---
name: product-launch-video
description: Turn an existing software product or codebase into a polished launch or demo video — establish the video brief, analyse the product, verify product capabilities, extract its design system, select the strongest demo moments, reconstruct key UI states as pixel-accurate deterministic browser scenes, animate them in Remotion, validate fidelity with Playwright and image comparison, and render multi-format outputs with ffmpeg. Use whenever someone wants a demo video, launch video, promo, product film, feature clip, animated walkthrough, website hero loop, app GIF, Product Hunt video, App Store preview, social cut, sales demo, or investor-facing product film — including casual asks like "make a video of my app", "I need a demo for our launch", or "build a promo for this repo". Also use for a storyboard, demo script, motion plan, or fidelity-checked UI recreation, or when someone wants their interface shown in motion without screen-recording it. Works from any stack, web or native — React, Vue, Svelte, plain HTML, Electron, SwiftUI, Jetpack Compose, Flutter, React Native, dashboards, browser extensions.
---

# Product launch & demo video builder

Take a real product and turn it into a directed short film about why it matters.

The objective is not "show the software." It is "communicate why this product matters, through its strongest moments." Those are different videos, and the difference shows.

## Contents

- [The stance](#the-stance)
- [Quick start](#quick-start)
- [Workspace safety](#workspace-safety)
- [Stage 0 — Establish the video brief](#stage-0--establish-the-video-brief)
- [Stage 1 — Understand and verify the product](#stage-1--understand-and-verify-the-product)
- [Stage 2 — Extract the design system](#stage-2--extract-the-design-system)
- [Stage 3 — Inventory states](#stage-3--inventory-states)
- [Stage 4 — Select the moments](#stage-4--select-the-moments)
- [Stage 5 — Storyboard](#stage-5--storyboard)
- [Stage 6 — Reconstruct and validate](#stage-6--reconstruct-and-validate)
- [Stage 7 — Animate and compose](#stage-7--animate-and-compose)
- [Stage 8 — Critique, render, document](#stage-8--critique-render-document)
- [Non-negotiables](#non-negotiables)
- [Decision hierarchy](#decision-hierarchy)
- [Scripts](#scripts)
- [Deliverables](#deliverables)

## The stance

**Do not start by recording the app.** A screen recording with transitions is the thing this skill exists to replace. It shows features in navigation order, moves at the software's pace, and leaves the viewer to work out why they should care.

**Do not convert the whole application into video code.** A 45-second film uses six to ten UI states. Reconstruct those. Converting the rest is work that never reaches the screen.

**Do not pick screens because they look good.** Pick the moments where the product's value becomes visible.

**Reconstruct with fidelity, not improvement.** Someone who uses this product daily should recognise it instantly. Fixing the design while you are in there breaks the one claim the video makes.

**Treat browser scenes as a film set, not as a replacement app.** For native products especially, reproduce only the selected states needed for the video. Preserve the product's look and behavior that reaches the screen; do not port application architecture for its own sake.

**Judge for yourself.** Analyse the product and propose the strongest narrative rather than asking which screens to use. Deciding that is the job. Ask only when product intent genuinely cannot be determined from the repository or surrounding request — and even then, come with a proposal to react to rather than an open question.

**Build it.** When the tools are there, do not stop at a plan.

## Quick start

Orient first, then work the stages in order. Skipping from repository inspection straight to scene code reliably produces a video of the wrong six screens.

```bash
node --version && ffmpeg -version | head -1     # what is available
python3 -c "import playwright; print('playwright ok')"

mkdir -p product-video/analysis product-video/design-system product-video/storyboard \
         product-video/validation product-video/exports product-video/assets \
         product-video/script
cp -r <skill-dir>/assets/remotion-template product-video/video
cd product-video/video && npm install
npx remotion browser ensure
npx remotion compositions
```

Read `references/pipeline-setup.md` now — it defines the tool boundaries, the workspace layout, the scene contract and the determinism rules that everything downstream depends on.

The preferred rendering stack is:

1. **Playwright** for running/capturing browser states and fidelity references.
2. **Remotion** for frame-driven composition, motion, audio, captions and primary rendering.
3. **ffmpeg** for encoding, transcoding, muxing, compression and output variants.
4. **Playwright/frame-sequence + ffmpeg** as the rendering fallback when Remotion is unavailable or unsuitable.

The architecture remains portable, but the skill should not invent a different rendering pipeline on every run when this one is available.

## Workspace safety

Everything video-related lives in `product-video/`. The product must still build and run when you are finished — video work does not justify touching application architecture, and a demo video is never worth a regression in the thing being demoed.

Never let production secrets, API keys, customer data, internal metrics or private user information reach a frame or a fixture file. Replace them with realistic fiction. Screenshots outlive the conversation they were made in.

## Stage 0 — Establish the video brief

Before deciding what to show, decide what the video is trying to accomplish.

Infer the brief from the user's request, repository, product site, launch context and available assets before asking for information. Do not interrupt the workflow for fields that can be inferred safely.

Write `analysis/video-brief.md` with:

- **goal** — launch, conversion, sales enablement, feature announcement, investor/product overview, homepage hero, app-store preview, onboarding, social, or another concrete purpose
- **audience** — who should understand or act after watching
- **primary CTA** — what the viewer should do or believe next
- **distribution context** — website, Product Hunt, App Store, YouTube, paid social, organic social, outreach, presentation, etc.
- **target duration** — or a justified default
- **required aspect ratios**
- **narration mode** — voiceover, captions, music-only, silent loop, or combinations
- **brand tone** — inferred from the product rather than invented independently
- **product maturity** — shipping, beta, prototype, or conceptual
- **constraints** — launch date, unavailable backend, native-only states, restricted network, missing assets, etc.

If no useful brief can be inferred, use a default public-facing brief:

> A 30–45 second product launch/demo film for a prospective user. Make the product understandable quickly, reveal its strongest value early, maintain product truth, and end with a clear product-level CTA.

The brief influences moment selection. A homepage hero loop, Product Hunt launch and investor demo should not automatically use the same six scenes.

## Stage 1 — Understand and verify the product

Inspect the repository: structure, package manifests, build system, framework, router, UI libraries, styling system, assets, fonts, icons, design tokens, component libraries, Storybook, tests, fixtures, seed data, product copy, landing pages, README, docs and any screenshots in them, mobile resources, routes, navigation.

Then answer, in `analysis/project-profile.md`: what problem does this solve, who for, what actions represent its core value, and what outcome would make a viewer say "I understand why I would want this." Also record product category, source stack, platforms, major features, primary workflows, main UI areas, visual character, available assets, and anything that will make demoing hard.

Separate features from outcomes — this is the distinction the whole video rests on, and `references/narrative.md` has the table for it. "There is an analytics dashboard" is a feature. "You can see which campaigns actually made money" is why someone opens it.

Run the app if you can. Reading code tells you what exists; using it tells you what the product feels like, which is what you are trying to convey.

### Capability confidence

Every capability considered for the video must receive one confidence class:

- **VERIFIED** — exercised successfully in the running product or an authoritative preview/test environment.
- **IMPLEMENTED** — strongly evidenced by source code, tests, or product configuration but not exercised end-to-end during this run.
- **MOCKED** — the real product UI/capability exists, but a dependency is unavailable and the demonstration requires deterministic replacement data or services.
- **CONCEPTUAL** — not a currently shipping/implemented capability; exists only as a proposed, designed, or intentionally conceptual state.

Record this in `analysis/feature-inventory.md` alongside the evidence used.

For normal launch/demo videos, prefer **VERIFIED** and **IMPLEMENTED** capabilities. **MOCKED** may be shown only when it represents a real capability whose unavailable dependency is being replaced for deterministic filming; document that substitution. **CONCEPTUAL** content changes the deliverable into a concept video and must be labeled as such in the completion report.

Do not silently upgrade confidence because a UI looks complete.

## Stage 2 — Extract the design system

Read `references/design-system.md`.

Design extraction is a two-pass process.

### Pass A — Static source extraction

Inspect what the product declares:

- CSS custom properties
- Tailwind/theme configuration
- token JSON
- Sass/Less variables
- component variants
- design-system packages
- font declarations
- icon libraries
- image assets
- SVGs
- Storybook/theme configuration
- native theme resources
- Compose themes
- SwiftUI style primitives
- Flutter `ThemeData`
- React Native theme objects

This establishes the product's intended visual vocabulary and points to original assets.

### Pass B — Runtime/rendered extraction

Inspect what actually reaches the screen:

- computed styles
- resolved colors
- actual font family and weight
- line-height and letter spacing
- bounding boxes
- page padding
- sidebar/header dimensions
- card/input/button geometry
- border widths and radii
- shadows
- responsive behavior
- z-index/layering
- theme-specific differences

For web products, the code says what the design system declares; the DOM says what survives cascade, inheritance, runtime overrides and responsive layout. They disagree often enough that assuming otherwise costs a fidelity round.

When the helper is available:

```bash
python <skill-dir>/scripts/extract_tokens.py http://localhost:3000/dashboard \
    http://localhost:3000/settings --out-dir product-video/design-system
```

Treat automated extraction as raw evidence, not the final design system. Curate and normalize it.

Produce:

- `design-system/tokens.json`
- `design-system/tokens.css`
- `design-system/design-system.md`

Copy real assets — logos, icons, fonts, imagery — into `product-video/assets/`. Never approximate an asset that exists in the repository.

## Stage 3 — Inventory states

A demo is made of states, not routes. One dashboard route contains initial load, hover, filter open, date changed, chart updated, notification arriving, empty state, loading skeleton.

Record in `analysis/screen-inventory.md`:

- route or native screen
- screen/state name
- capability demonstrated
- capability confidence
- visual importance
- narrative importance
- interaction required
- dependencies
- reconstruction difficulty
- available reference source
- whether the state is deterministic as-is
- whether sensitive data must be replaced

Details live in `references/reconstruction.md`.

## Stage 4 — Select the moments

Read the scoring section of `references/narrative.md`.

Score candidates 0–10 on:

- product importance
- value clarity
- visual impact
- differentiation
- motion potential
- narrative fit
- comprehension speed
- credibility

Subtract complexity cost.

Write it up in `analysis/demo-ranking.md`.

The video brief modifies the ranking. A visually impressive feature that does not help the requested audience or CTA should lose to a clearer moment that does.

Then override the arithmetic where judgement says to, and record why. The score systematically undervalues the moment that is visually dull but is the actual reason people buy, and overvalues anything with a satisfying animation.

Sort into:

- **1–3 hero moments** — most time, strongest product response, strongest narrative value
- **2–5 supporting moments** — reinforce the argument
- **context beats** — establish where the viewer is, then get out of the way

Not every feature belongs in the video. A complete feature list is a documentation page, not a film.

## Stage 5 — Storyboard

Choose a narrative structure deliberately — problem/product/transformation, workflow, capability montage, before/action/result, progressive reveal. Note the alternatives you rejected and why. See `references/narrative.md`.

Avoid homepage → dashboard → feature 1 → feature 2 → logo. The problem is not the order, it is that the order comes from the app's navigation rather than from an argument, and it reliably produces something that feels like a screen recording.

Write:

- `storyboard/storyboard.md` — readable reasoning and pacing
- `storyboard/storyboard.json` — machine-readable source of truth for scene metadata and composition

Per scene, include:

- `id`
- `component`
- `objective`
- `feature`
- `state`
- `capabilityConfidence`
- `role`
- `durationFrames`
- `stillFrame`
- `startFrame`
- `endFrame`
- `interaction`
- `camera`
- `cursor`
- `textOverlay`
- `audioCue`
- `transition`
- `narrativePurpose`
- `formats`
- `focus`

`focus` is the scene's attention map:

```json
{
  "primary": ["revenue total", "attribution chart"],
  "secondary": ["date range control"],
  "suppress": ["profile avatar", "secondary filters", "timestamps"]
}
```

The focus map is not permission to redesign the interface. It tells camera, timing, cursor, dimming, cropping and staging what deserves attention.

Every scene needs an objective that is not "show the X screen." If you cannot state what the viewer should now understand, the scene wants to be shorter or cut.

### Storyboard as executable contract

`storyboard.json` is the single source of truth for scene identity, durations, still frames, role and target formats.

Do not manually maintain duplicate timing values in multiple files when they can be derived from the storyboard.

The video project should either:

1. import validated storyboard data directly; or
2. generate its scene registry/manifest from the storyboard.

Validate the storyboard structure before rendering. If a JSON Schema or validation helper is bundled, use it. Otherwise perform equivalent structural validation in the available runtime.

At minimum reject:

- duplicate scene IDs
- missing component/state references
- non-positive durations
- still frames outside scene bounds
- start/end frame contradictions
- unknown output formats
- missing objectives
- missing primary focus for hero scenes

Do this before writing or rendering significant scene code. Discovering a pacing problem in a table costs minutes; discovering it in rendered frames costs a rebuild.

## Stage 6 — Reconstruct and validate

Read `references/reconstruction.md`.

Choose a strategy per state, not once for the project:

- **Reuse components** when the product is web-based and components can be imported without dragging in data fetching, auth or routing. Fidelity is free — it is the same code. Storybook stories are often already the isolated states you want.
- **Rebuild in HTML/CSS** when components are fused to backend logic, the state is unreachable, the app is native, or the real component fights frame-driven animation.
- **Hybrid** is usually right: keep the visual layer, replace API calls, databases, auth, websockets and live state with fixtures. It looks like the product because most of it is the product.

### Native products

For SwiftUI, UIKit, Jetpack Compose, Android Views, Flutter, React Native and other native products, do not attempt to port the full application to the web.

Treat the browser reconstruction as a deterministic film set for selected states.

When available, inspect and capture from:

- iOS Simulator or device screenshots
- Android Emulator or device screenshots
- SwiftUI previews
- Compose previews
- Flutter/widget previews
- React Native preview/test states

Preserve platform-specific details that materially affect recognition:

- safe areas
- status bars/navigation areas
- device pixel ratio and screen density
- native font rendering and font metrics
- keyboard-visible states
- gesture indicators
- sheets/modals
- platform controls
- scrolling behavior
- system bars when they belong in the shot

Extract original native assets and theme values from source rather than approximating them.

Do not recreate device chrome merely because the source is mobile. Include device/system context only when it helps the viewer understand the platform or interaction.

### Reference capture and visual comparison

Capture references from the running app or authoritative native preview, reconstruct, then measure:

```bash
# 1. ground truth from the real app (write validation/states.json first)
python <skill-dir>/scripts/capture_reference.py --spec product-video/validation/states.json \
    --out-dir product-video/validation/reference

# 2. the reconstruction, at the same viewport, at its settled frame
cd product-video/video
npx remotion still Scene-dashboard ../validation/rendered/dashboard-initial.png --frame=90

# 3. measure, and read the diff images
cd ../..
python <skill-dir>/scripts/compare_fidelity.py \
    --ref-dir product-video/validation/reference \
    --rec-dir product-video/validation/rendered \
    --out-dir product-video/validation/diffs \
    --report product-video/validation/report.md
```

Get fidelity right before animating. Fixing a wrong sidebar width on a static scene is cheap; fixing it after motion is layered on it is not.

Similarity metrics are diagnostics, not the final authority. Do not treat one SSIM, pixel-diff, or color threshold as a universal definition of "pixel perfect." Browser version, OS font rasterization, antialiasing, GPU behavior, charts and image decoding can change scores without changing perceived fidelity.

Use metrics to:

- detect large regressions
- rank suspicious regions
- catch geometry shifts
- compare iterations under the same environment

Then read the diff images and inspect the rendered result. Weight errors in high-salience regions — logo, primary action, headline typography, main chart, navigation dimensions and hero content — more heavily than low-value pixel noise.

For repeatable comparisons, pin as much of the environment as practical:

- viewport
- device scale factor
- browser build
- theme
- fonts
- locale
- timezone
- reduced-motion preference
- animation state
- fixture data

Write fixtures that are short, plausible, and chosen to make the product's point — a flat chart demonstrates nothing. Keep them in `video/src/fixtures/`.

### Determinism check

For representative settled frames, render the same frame twice under the same inputs and compare outputs. A difference is evidence of nondeterminism until explained.

Common causes include:

- wall-clock time
- unseeded randomness
- live network calls
- asynchronous font/image loading
- CSS transitions
- animated SVGs
- unstable chart libraries
- layout depending on measurement timing

Resolve these before final rendering.

## Stage 7 — Animate and compose

Read `references/motion.md`.

Motion earns its place by directing attention. Three levels, and when they compete the lower one wins:

1. **interaction motion** — the user acts
2. **product response** — the software answers; this is where the value lives
3. **cinematic motion** — camera and transitions support the other two and never become the main event

The scene focus map decides what motion is allowed to compete for attention. Primary focus gets the cleanest reveal and longest hold. Secondary focus may support it. Suppressed elements should not receive decorative motion.

Retime for video. Real interface timings feel sluggish on screen because the viewer already knows what will happen and is waiting on the software. Type around 22–35 chars/sec when a typed action needs to be legible, compress dead loading time, and show enough AI streaming or progressive work to communicate what is happening before accelerating.

The viewer should never be waiting for software — but do not compress to the point of implying performance the product does not have.

Use the cursor only when the viewer needs to attribute an action to a person: enter from a believable position, pause on the target so the eye lands before the click, click once, leave. A cursor parked on screen all video stops meaning anything.

Keep camera moves restrained by default — often 5–10% over two to three seconds is enough. Hold still during the moment that matters, because movement there splits attention with the thing the video exists to show. These are defaults, not laws; use stronger movement only when the narrative or brand genuinely calls for it.

Compose in the Remotion template: scenes in `video/src/scenes/`, with composition metadata derived from or validated against `storyboard/storyboard.json`. Do not hand-copy durations and IDs into multiple sources if the template can consume the storyboard directly.

### Multi-format composition

Recompose for each format rather than cropping after the fact.

For vertical and square outputs, preserve the product's interface but adapt cinematic framing:

- enlarge the important region
- change camera path
- move captions/overlays
- use intentional crops
- stack surrounding marketing copy differently
- shorten or reorder context beats when necessary

Do not shrink an entire 16:9 desktop interface into a 9:16 frame until it becomes unreadable.

## Stage 8 — Critique, render, document

Read `references/delivery.md`.

Render a draft, then critique it in three roles before changing anything:

- **product marketer** — is the benefit obvious, does the strongest value arrive early enough, is the CTA right for the brief?
- **motion designer** — is motion directing or decorating, are transitions repetitive, does pacing feel intentional?
- **UI designer** — does this still look like the real product, have video effects altered the design language?

The fixes can conflict, so state which problem a change is solving. Then fix and re-render.

Also perform a **product-truth pass**: check every shown capability against its confidence class and confirm that the edit does not imply functionality, speed, automation or completeness beyond what the product actually supports.

Produce the variants, posters and captions, and write `product-video/README.md` so a different developer or agent can retime, recopy, reorder or reformat the video without reverse-engineering it.

The README must include:

- video brief
- selected moments and why
- rejected moments and why
- capability-confidence notes
- reconstruction strategy per important scene
- fixture substitutions
- known visual/fidelity limitations
- render commands
- output formats
- browser/rendering fallback used, if any
- any conceptual or mocked content disclosure

## Non-negotiables

**Demo data may be invented. Product capabilities may not.** Never show functionality the product does not have. A realistic fixture is allowed; an invented feature is not.

**Capability confidence must remain visible to the production process.** VERIFIED, IMPLEMENTED, MOCKED and CONCEPTUAL are not marketing labels to put on every frame; they are production truth labels that prevent the video from overstating what ships.

**CONCEPTUAL content makes the result a concept video.** Do not quietly mix conceptual behavior into a shipping-product launch film.

**Renders must be deterministic.** Same frame and inputs should produce the same pixels. No wall-clock time, unseeded randomness, live APIs, database reads, unresolved async, CSS transitions or hidden network dependencies in a scene.

**Fidelity metrics are evidence, not verdicts.** Use visual diffs and repeatable metrics, but make final fidelity decisions by inspecting the regions that matter to product recognition and viewer attention.

**Fidelity over convenience.** Do not settle for approximate because exact was harder. Do not redesign, restyle, or "improve" the interface. Reframing, cropping, dimming and trimming data are direction; changing radii, colours or component styling is a different product.

**The original product stays untouched.** Video infrastructure stays in `product-video/` unless integration was explicitly requested.

**Nothing sensitive reaches a frame.** No secrets, keys, customer data or internal metrics, in scenes or fixtures.

**Storyboard metadata has one source of truth.** Avoid duplicated scene IDs, frame counts and durations that can drift independently.

## Decision hierarchy

When choices conflict:

1. Product truth
2. Story clarity
3. UI fidelity
4. Visual readability
5. Motion quality
6. Production reliability
7. Implementation elegance

Fidelity is not sacrificed because a shortcut was easier. Narrative clarity is not sacrificed to fit more features. A visually impressive animation never outranks product truth.

## Scripts

All bundled helpers should take `--help`. Playwright, Remotion and ffmpeg may be used directly where a wrapper would only add indirection.

Keep the existing helper contract stable unless the actual bundle is changed at the same time:

| Script | Use |
|---|---|
| `scripts/extract_tokens.py` | Scrape computed/runtime styles from the running app into `tokens.json` + draft `tokens.css`, with measured layout dimensions; combine this with static-source extraction |
| `scripts/capture_reference.py` | Deterministic reference screenshots of real app states from a `states.json` spec |
| `scripts/compare_fidelity.py` | Similarity diagnostics, ranked worst-region coordinates, visual diff panels and `report.md`; thresholds are project diagnostics, not universal perceptual truth |
| `scripts/render_frames.py` | Frame-step a plain HTML scene and encode — the Remotion fallback, and single-frame stills for validation |
| `scripts/encode_variants.py` | Format cuts, loops, GIF, posters, caption burn-in, audio mux |

`assets/remotion-template/` is the video project: motion helpers, `Camera`, `Cursor`, `Typewriter`, per-scene compositions for still-based fidelity checks, cut definitions and a format context. Prefer consuming or generating composition metadata from `storyboard/storyboard.json` rather than duplicating it by hand.

### Helper implementation guidance

For new cross-platform orchestration helpers, prefer Node/TypeScript when practical because the core rendering project already depends on the Node ecosystem. Keep Python where it provides a clear advantage for image analysis or where a working bundled helper already exists.

Do not rename or rewrite a working helper merely for language consistency.

If Python helpers require third-party packages, the skill bundle should declare them in a dependency file rather than assuming a globally prepared environment. Likewise, Node helpers belong under an explicit package manifest.

### Remotion browser resolution

Prefer Remotion's own supported browser management:

```bash
npx remotion browser ensure
```

Browser resolution order:

1. let Remotion manage its pinned compatible browser;
2. explicitly run `npx remotion browser ensure` before rendering when provisioning needs to happen up front;
3. in restricted environments, configure a known compatible Chromium-based executable only when necessary;
4. if compatible browser provisioning remains impossible, use the Playwright/frame-sequence + ffmpeg fallback.

Do not casually point Remotion at whatever desktop Chrome happens to be installed. Browser differences can reduce determinism.

## Deliverables

Produce as much of this as the environment supports:

```text
product-video/
├── analysis/         video-brief.md, project-profile.md, feature-inventory.md,
│                     screen-inventory.md, demo-ranking.md
├── design-system/    tokens.json, tokens.css, design-system.md
├── storyboard/       storyboard.md, storyboard.json
├── script/           voiceover.md, on-screen-copy.md, audio-plan.md
├── assets/           real logos, icons, fonts, imagery
├── validation/       states.json, reference/, rendered/, diffs/, report.md
├── video/            editable Remotion project — scenes, components,
│                     animation helpers, fixtures
├── exports/          launch-16x9.mp4, launch-vertical-9x16.mp4,
│                     launch-square-1x1.mp4, demo-short.mp4,
│                     feature-clip.mp4, hero-loop.webm,
│                     poster.png, thumbnail.png, social-preview.png,
│                     captions.srt, captions.vtt
└── README.md         completion report
```

When the bundle supports schemas, include schemas for storyboard and capture-state contracts. When it does not, enforce equivalent validation in code before rendering rather than letting malformed metadata fail late.

The work is done when a stranger understands the product from the video, the strongest value appears early, someone familiar with the app recognises it immediately, motion guides the eye rather than competing for it, the film does not overstate what ships, the project is editable by someone who did not build it, repeated renders are identical under the same inputs, and the product itself is untouched.
