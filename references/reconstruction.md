# Reconstruction

Reconstructing UI states, validating them against the real thing, and building the data they display.

## Contents
- [Choosing a strategy](#choosing-a-strategy)
- [State discovery](#state-discovery)
- [Capturing references](#capturing-references)
- [The fidelity loop](#the-fidelity-loop)
- [What to check when a diff fails](#what-to-check-when-a-diff-fails)
- [States you cannot capture](#states-you-cannot-capture)
- [Native apps](#native-apps)
- [Demo data](#demo-data)
- [Video-specific preparation](#video-specific-preparation)

## Choosing a strategy

Reconstruct only the states the storyboard needs. Converting a whole application into video-ready code is almost always wasted work — a 45-second film typically uses six to ten states.

**Reuse existing components** when the product is web-based and components can be imported without dragging in data fetching, auth or routing. Fidelity is free because it is the same code. Import the component into a scene, pass fixture props, and stub the providers it expects. Best for well-isolated component libraries and anything with Storybook stories, which are already the isolated states you want.

**Rebuild in HTML/CSS** when components are fused to backend logic, the state is hard to reach, the app is native, the source framework will not run inside the renderer, or the real component carries behaviour that fights frame-driven animation. Slower to reach fidelity, but fully controllable — and controllability is what a video needs.

**Hybrid** is usually right for real products: keep the visual layer — components, icons, CSS, fonts, SVGs, chart configs — and replace API calls, databases, auth, websockets, real-time updates and unpredictable state with fixtures. It looks like the product because most of it is the product, and it renders identically every time because nothing inside it is live.

Decide per state, not once for the whole project. A complex chart is worth importing; a login screen is faster to rebuild.

## State discovery

A product demo is made of states, not routes. One dashboard route holds many: initial load, a row hovered, filter panel open, date range changed, chart re-rendered, notification arriving, empty state, loading skeleton, error.

Record them in `analysis/screen-inventory.md`: route, screen, state, feature demonstrated, visual importance, narrative importance, interaction required, dependencies, reconstruction difficulty.

Run the app and click through it if you can. Reading routes alone misses the states that make a good demo, because the interesting ones are usually transient.

## Capturing references

References are ground truth. Capture conditions have to be pinned or the diff measures the wrong thing.

Write `validation/states.json`:

```json
{
  "base_url": "http://localhost:3000",
  "viewport": { "width": 1440, "height": 900, "dpr": 1 },
  "color_scheme": "light",
  "hide": [".cookie-banner", "[data-live-clock]"],
  "states": [
    { "id": "dashboard-initial", "path": "/dashboard", "wait_for": ".revenue-chart" },
    { "id": "dashboard-filter-open", "path": "/dashboard",
      "steps": [{ "click": "[data-testid='filter-trigger']" }, { "wait": 400 }] },
    { "id": "ai-answer", "path": "/assistant",
      "steps": [{ "type": "#prompt", "text": "Which campaigns drove revenue?" },
                { "press": "Enter" }, { "wait_for": ".answer-complete" }] }
  ]
}
```

```bash
python scripts/capture_reference.py --spec product-video/validation/states.json \
    --out-dir product-video/validation/reference
```

The script pins viewport, device pixel ratio, colour scheme, locale, timezone, seeds `Math.random`, freezes the clock, pauses animations at their resting position and waits for fonts. Run it twice: identical PNGs mean the state is stable enough to reconstruct. Different PNGs mean something is live, and finding out what will save time later.

Use `dpr: 1` unless you specifically want 2x detail, since it matches `remotion still` output without a `--scale` flag.

## The fidelity loop

Reconstruct → render → compare → correct → repeat. Do this before animating: it is much cheaper to fix a wrong sidebar width on a static scene than after motion is layered on it.

```bash
cd product-video/video
npx remotion still Scene-dashboard ../validation/rendered/dashboard-initial.png --frame=90
cd ../..
python scripts/compare_fidelity.py \
    --ref-dir product-video/validation/reference \
    --rec-dir product-video/validation/rendered \
    --out-dir product-video/validation/diffs \
    --report product-video/validation/report.md
```

Filenames must match between the two directories. The still frame should be a settled state, not mid-animation.

The tool reports an SSIM score and — more useful — the worst regions in pixel coordinates, so the next edit is targeted. It exits non-zero below the threshold, so it works as a gate.

| SSIM | Reading |
|---|---|
| ≥ 0.995 | Indistinguishable at video scale. Proceed. |
| 0.98–0.995 | Close. Check the flagged regions before animating. |
| 0.95–0.98 | Expect a structural error — a shifted panel or wrong radius sits here. |
| < 0.95 | Layout, spacing or font stack is wrong. |

These bands are tighter than they look reasonable, for a measured reason. Product UI is mostly flat surface, so whole-image SSIM is dominated by the areas that are trivially correct and a localised structural error barely registers. On a real reconstruction, shifting the sidebar 8px — about the most noticeable error available — scored **0.964**. Under a naive 0.95 gate that passes.

So the region list matters more than the average. `compare_fidelity.py` flags tiles by peak colour delta as well as SSIM, and fails the run when any region exceeds 40 levels of peak error across more than 5% of its pixels, whatever the overall score says. When the summary and the region list disagree, the region list is the one describing what a viewer will see.

Weight errors in the logo, primary button, headline type and chrome dimensions above everything else. Those are what a regular user of the product recognises as wrong.

Also open the diff image. `<state>-diff.png` is a three-panel sheet — reference, reconstruction, heat map with the worst regions boxed — and problems like a wrong font weight are obvious there while being unremarkable in a metric.

## What to check when a diff fails

In rough order of how often it is the cause:

1. **Font stack** — a fallback font silently substituting. Verify the real font file loads in the scene.
2. **Chrome dimensions** — sidebar width, header height, content max-width. `tokens.json` measured these; use the measurements.
3. **Font weight and letter spacing** — 550 rendered as 600, missing negative tracking on headings.
4. **Spacing** — card padding and gaps, usually off by one step in the scale.
5. **Radius** — per-component, and often different between cards, buttons and inputs.
6. **Shadow** — copy the computed value verbatim rather than approximating.
7. **Border colour** — low-contrast greys are easy to get wrong and read as a different surface treatment.
8. **Icon set** — a lookalike from a different library, with different stroke weight.

## States you cannot capture

If an important state is unreachable — it needs production data, a paid tier, an external integration, a specific account — but the implementation clearly exists in source, reconstruct it from the components, styles, route structure, fixtures and documentation, and record in `validation/report.md` that it is unverified against a live capture.

The line that matters: demo **data** may be invented, product **capabilities** may not. Do not show a feature the product does not have, and do not present something incomplete, disabled, mocked or experimental as shipping. If the user wants a video of what the product will become, that is a legitimate thing to make — label it a concept video in the README and on delivery, and say which parts are aspirational.

## Native apps

Do not port the application. Reconstruct the specific screens as browser scenes.

Read the UI implementation for exact values, get reference captures from a simulator/emulator or from Compose/SwiftUI previews, copy the real assets, rebuild those states as HTML/CSS or React, compare, then animate.

Record device, scale factor and OS version with the references. Reproduce platform defaults the source never mentions — SF Pro on iOS, Roboto on Android, Material elevation and ripple behaviour — since these are usually what makes a careful reconstruction still read as wrong.

For a phone UI, decide whether the scene sits in a device frame or renders full-bleed. A device frame communicates platform, and costs a lot of pixels that could have gone to the interface. Full-bleed with a device frame only at the moment platform context matters is often the stronger choice.

## Demo data

Real data is usually wrong for video: too long, too dull, too sensitive.

Write fixtures that are short enough to read in about a second, plausible rather than obviously fake, and chosen to make the product's point — a flat chart demonstrates nothing, and neither does an empty inbox. Names should be short and pronounceable. Dates should be consistent with the frozen clock. Charts should vary visibly.

Avoid lorem ipsum, `test test`, `asdf`, `User 1 / User 2`, `$1,234.56` everywhere, tables with more rows than a viewer can scan, and — without exception — real customer records, internal metrics, production secrets, API keys or anything scraped from a live database. Replace anything sensitive with realistic fiction before it reaches a frame.

Keep fixtures in `video/src/fixtures/` so data is edited in one place rather than hunted through scene markup.

## Video-specific preparation

Adjustments that improve legibility without redesigning anything: hide browser chrome or irrelevant UI, remove live timestamps, trim oversized datasets to a readable subset, set scroll position deliberately, freeze real-time elements, make charts deterministic, replace sensitive content, tighten framing.

The distinction to hold: reframing, dimming and cropping are direction. Changing radii, restyling buttons, adding gradients the product does not have, or "cleaning up" the layout is redesign — and it breaks the one thing the video is supposed to prove, which is that this is what the product looks like.
