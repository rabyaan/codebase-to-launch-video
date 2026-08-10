# Design-system extraction

The goal is a token set precise enough that a reconstruction built from it lands within tolerance on the first attempt, instead of being nudged pixel by pixel against a diff.

## Contents
- [Read both sources](#read-both-sources)
- [What to extract](#what-to-extract)
- [Deliverables](#deliverables)
- [Asset harvesting](#asset-harvesting)
- [Dark mode and themes](#dark-mode-and-themes)
- [Native apps](#native-apps)

## Read both sources

Use a two-pass extraction. Neither source alone is enough.

### Pass A — static/source extraction

Read what the product declares before touching the reconstruction. Look for `tailwind.config.*`, theme files, token JSON, CSS custom properties, Sass variables, styled-components themes, component variants, Storybook stories, font declarations and source assets. For native products inspect resources such as Compose theme files, `colors.xml`/`dimens.xml`, Swift/SwiftUI theme code, asset catalogs and Flutter `ThemeData`.

This pass tells you the product's intended system and gives semantic names to values that runtime scraping would otherwise reduce to anonymous colors and dimensions.

### Pass B — runtime/computed extraction

When the app can run, inspect what actually reaches the screen after cascade, utility classes, framework defaults, responsive rules and overrides. Runtime values win when the declared design system and rendered result disagree, because the frame must match what users actually see.

For web products:

```bash
python scripts/extract_tokens.py http://localhost:3000/dashboard \
    http://localhost:3000/settings --out-dir product-video/design-system
```

That writes `tokens.json` (frequency-ranked values, declared custom properties, loaded font faces, measured layout landmarks, asset references) and a draft `tokens.css`. Treat that output as evidence, not a finished design system.

### Normalize the two passes

Reconcile source semantics with runtime measurements into the curated `tokens.css` and `design-system.md`. Frequency is a hint, not an answer. The most-used border colour is often `--border`, but an accent used only three times may be the product's most recognizable color. Preserve semantic intent from the source and visual truth from the rendered interface.

## What to extract

**Typography** — families and the actual font files, fallback stack, size scale, weights (a 550 that you round to 600 is visible in a headline), line heights, letter spacing (negative tracking on large headings is common and its absence reads as generic), text transforms.

**Colour** — page background, surfaces, elevated surfaces, borders, primary, secondary, accent, semantic success/warning/error, muted text, overlay scrims. Record alpha separately: `rgba(0,0,0,0.06)` over white is not the same as its flattened hex once something sits behind it.

**Spacing** — base unit, common gaps, page padding, section rhythm, card padding.

**Shape** — radii per component class (buttons, cards, inputs, avatars, pills often differ), border widths.

**Effects** — shadows verbatim including spread and colour, gradients with stops and angles, blur radii, glass effects, textures.

**Layout dimensions** — sidebar width, header height, max content width, table row height, control heights. `extract_tokens.py` measures these because they are the errors a viewer notices fastest: a sidebar 8px narrow is instantly recognisable to anyone who uses the product, while a slightly-off grey is not.

**Components** — catalogue what the video needs, not everything that exists. Buttons, inputs, tabs, sidebar, navbar, cards, dialogs, dropdowns, tables, charts, search, command menus, notifications, avatars, badges, breadcrumbs, mobile nav.

## Deliverables

`design-system/tokens.json` — machine-readable, from the extraction script.

`design-system/tokens.css` — the curated set. Rename semantically, prune anything the video does not use, then copy to `video/src/tokens.css`. Scenes reference tokens rather than literals so a wrong value corrects everywhere at once.

`design-system/design-system.md` — the human-readable summary: the type scale with real examples, the colour roles, spacing rhythm, component inventory, and specifically anything characteristic. Note the details that make the product recognisable — a particular shadow softness, tight heading tracking, an unusual radius on one component. Those are what a viewer registers as "that's the product" without being able to say why.

## Asset harvesting

Never approximate an asset that exists in the repository. A redrawn logo or substituted icon set is the fastest way to make a reconstruction look like a knockoff.

Copy the real files into `product-video/assets/`: logos (prefer SVG), icon sets, illustrations, product imagery, avatars, background graphics, font files. Check `public/`, `static/`, `assets/`, `src/assets/`, `res/drawable/`, `Assets.xcassets/`.

Icons usually come from a library (Lucide, Heroicons, Material, SF Symbols, Phosphor). Identify which and install the same one rather than drawing lookalikes — stroke weight and corner treatment differ between libraries and mismatches read as sloppiness.

`tokens.json` includes an `asset_references` list of everything the page actually loaded, which is useful for finding assets that are generated or resolved at runtime.

## Dark mode and themes

Pick the theme the product leads with — its marketing site and screenshots usually tell you. Extract only that one; a video does not need both, and maintaining two token sets doubles the fidelity work.

If the product's identity genuinely depends on a theme switch, that can be a demo moment in its own right, in which case extract both with `--color-scheme dark` and `--color-scheme light` and capture references for each.

## Native apps

Computed styles are unavailable, so the sources are the code, the running app, and design artefacts.

Read values directly out of the source: `Color(0xFF1A1A1E)` in Compose, `.font(.system(size: 17, weight: .semibold))` in SwiftUI, `TextStyle(fontSize: 15)` in Flutter, `dimens.xml`, `Colors.xml`.

For reference captures, use a simulator or emulator screenshot at a known device size, Compose `@Preview` renders, or SwiftUI previews. Record the device, scale factor and OS version alongside them — capture conditions matter as much here as for web.

Watch for platform defaults that the code never states: iOS system font is SF Pro with specific optical sizing, Android is Roboto, Material components carry their own elevation and ripple behaviour. Reproducing an iOS screen in Inter instead of SF Pro will read as wrong even though every value in the source was copied correctly.

The browser scene is a film set for the app, not a port of it. Match what the screen looks like; ignore the architecture behind it.
