# Delivery

Formats, variants, quality passes and the handover document.

## Contents
- [Formats are recomposed, not cropped](#formats-are-recomposed-not-cropped)
- [Render variants](#render-variants)
- [Render commands](#render-commands)
- [Posters and thumbnails](#posters-and-thumbnails)
- [Device presentation](#device-presentation)
- [Quality assurance](#quality-assurance)
- [The critique pass](#the-critique-pass)
- [Completion report](#completion-report)

## Formats are recomposed, not cropped

A 9:16 cut derived mechanically from a 16:9 master either crops away the interface or shrinks it until UI text is unreadable on a phone. Both defeat the purpose.

The template handles this with a format context: `Film` passes `format` down, `useFormat()` reads it, and scenes choose their camera framing from it.

```tsx
const vertical = useFormat() === "9x16";
const cameraKeys = vertical
  ? [{ frame: 0, x: 834, y: 400, scale: 1.6 }]   // content column as a band
  : [{ frame: 0, scale: 0.94 }];                  // whole interface, inset
```

Camera reads the composition size itself, so nothing needs passing in. `fit="contain"` keeps the whole interface visible and fills the surrounding area with `--stage`; `fit="cover"` bleeds to the edges and crops the overflow. Be careful combining `cover` with a push: fitting a 16:10 interface into 16:9 already crops ~60px vertically, and a push on top of that starts eating the sidebar and header — which is cropping away information the viewer needs.

Worth being honest about the limit: a wide dashboard cannot become a good vertical video by camera alone. Framing a region as a band is the cheap answer, and it works. When vertical is a primary channel rather than an afterthought, author a stacked interior for it — a `9x16` branch that reflows the layout — and validate that separately.

For vertical: enlarge the important UI, crop deliberately to the region that carries the beat, stack elements that sat side by side, adjust camera paths for a tall frame, reposition captions above the platform UI. The interface itself stays as it is — the composition changes, not the product.

`encode_variants.py --vertical` exists for throwaway cuts and prints a caution when used. Reach for it when a proper vertical composition genuinely is not warranted, not as the default path.

Safe areas: 9:16 needs roughly 12% clear at the bottom and 8% at the top for platform UI; 1:1 needs bottom clearance. Keep captions and CTAs inside those bounds.

## Render variants

| Variant | Length | Purpose |
|---|---|---|
| Main launch video | 30–60s | Launch, homepage, social announcement |
| Short demo | 15–30s | Sales, outreach, ads, landing pages |
| Feature clip | 5–15s | Single-feature announcement |
| Silent loop | 4–12s | Website hero — must loop seamlessly |
| Vertical cut | matches source | TikTok, Shorts, Reels |
| Square cut | matches source | Feed placements, ads |
| GIF / WebM | 4–10s | Docs, README, embeds |

A short demo is not the main video trimmed. It opens on the hero moment, because a 15-second viewer never reaches a slow build. The template's `cutScenes()` in `Video.tsx` resolves each cut to its own scene sequence for this reason.

The silent loop needs its last frame to match its first, or the seam reads as a stutter every few seconds on a homepage. Either return the scene to its opening state, or pick a beat where the motion is continuous.

## Render commands

```bash
cd product-video/video

npx remotion render Launch16x9     ../exports/launch-16x9.mp4
npx remotion render LaunchVertical ../exports/launch-vertical-9x16.mp4
npx remotion render LaunchSquare   ../exports/launch-square-1x1.mp4
npx remotion render DemoShort      ../exports/demo-short.mp4
npx remotion render HeroLoop       ../exports/hero-loop.webm --codec=vp9

# single scene as a feature clip
npx remotion render Scene-ai-query ../exports/feature-clip.mp4

# fast preview while iterating
npx remotion render Launch16x9 /tmp/preview.mp4 --scale=0.5 --frames=0-90
```

Then the derived assets:

```bash
cd ..
python ../scripts/encode_variants.py exports/launch-16x9.mp4 --out-dir exports \
    --gif --poster 12.5
python ../scripts/encode_variants.py exports/launch-16x9.mp4 --audio script/mix.wav \
    --out exports/launch-16x9-audio.mp4
python ../scripts/encode_variants.py exports/launch-vertical-9x16.mp4 \
    --subs exports/captions.srt --out exports/launch-vertical-captioned.mp4
```

Encoding defaults that matter: H.264 with `-crf 18` and `yuv420p` for compatibility, `+faststart` so web playback begins before the file finishes downloading, even pixel dimensions (odd widths force chroma resampling that softens 1px borders), VP9 for alpha or smaller web loops.

## Posters and thumbnails

Pick a frame that shows product value, not an arbitrary one. The frame after a chart finishes populating or an answer completes is worth more than a mid-transition frame, however pretty.

```bash
python scripts/encode_variants.py exports/launch-16x9.mp4 --poster 12.5 --out-dir exports
```

Or render exactly the frame you want, which is usually better:

```bash
cd product-video/video
npx remotion still Launch16x9 ../exports/poster.png --frame=375
```

Produce `poster.png` for the video element, `thumbnail.png` for launch use, and `social-preview.png` at 1200×630 for Open Graph. Check the thumbnail at small size — text that reads at full width often disappears in a feed.

## Device presentation

Use a device frame when platform context is part of the message: a mobile app, a desktop application, a cross-device workflow. Otherwise full-bleed UI communicates software more clearly and spends every pixel on the interface.

Mixed-device transitions — browser morphing into phone — are effective for products that span both, and expensive to build. Worth it only if cross-platform is a genuine selling point.

Do not put every UI in a laptop mockup by reflex. It adds a frame, shrinks the product and signals stock template.

## Quality assurance

**Visual.** Fidelity against references (re-run `compare_fidelity.py` after any token change), correct fonts and icons, spacing, no clipped or wrapped text, colours, borders, framing in every format, safe areas.

**Animation.** See the QA list in `motion.md`.

**Narrative.** Watch it as a stranger. Can they say what the product does? Does the strongest feature get enough time? Is any scene not contributing something new? Does the opening earn the next five seconds?

**Video.** Resolution and framerate, encoding, audio sync, cut timing, caption timing and safe areas, first and last frames, loop seam. Check playback in a browser and on a phone — a laptop preview hides how small UI text becomes on a 6-inch screen.

**Determinism.** Render one frame twice and compare bytes. Drift here means something time- or randomness-dependent survived, and it will produce a different film on the next render.

## The critique pass

After the first full render, review it in three roles before touching anything. Separating the roles catches different problems — the fixes conflict, and knowing which one you are serving makes the tradeoff explicit.

**As a product marketer.** Is the benefit obvious without narration? Does the strongest value proposition arrive early enough? Are these the features prospects actually care about, or the ones that were easy to animate? Is the CTA right for where this will be seen?

**As a motion designer.** Is motion directing attention or decorating? Are transitions repetitive? Is anything too busy? Does the pacing feel intentional, or like each scene got the same duration by default? Where does the eye go on each cut, and is that where it should be?

**As a UI designer.** Does this still look like the real product? Have video effects altered the design language? Are the crops and zoom levels well composed? Would someone who uses this product daily recognise it immediately?

Write the findings down, fix, re-render. The second render is usually the one worth showing.

## Completion report

`product-video/README.md` has to let a different developer or agent modify the video without reverse-engineering the project. Cover:

- What the product is and who it is for, briefly
- Source stack and reconstruction strategy, per state where they differ
- Which demo moments were selected **and why** — including what was rejected
- The narrative structure chosen, and the alternatives considered
- Animation approach and the motion decisions worth preserving
- Durations and output formats
- Exact render commands
- How to customise: change copy here, change data there, retime by editing these values
- Known limitations — states reconstructed without a live reference, features not shown, anything approximated
- Whether this is a real product video or a concept video, stated plainly

That last point is not optional. If any scene shows something incomplete, mocked or aspirational, the report says so, and so does the delivery message. A video that overstates what ships is a problem for the user long after the render is forgotten.
