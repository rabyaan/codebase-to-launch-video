# Motion

Motion earns its place by directing attention. Anything that does not direct attention is competing with what does.

## Contents
- [Motion hierarchy](#motion-hierarchy)
- [Easing](#easing)
- [Retiming for video](#retiming-for-video)
- [Cursor choreography](#cursor-choreography)
- [Camera choreography](#camera-choreography)
- [Framing for readability](#framing-for-readability)
- [Transitions](#transitions)
- [Anti-patterns](#anti-patterns)
- [Animation QA](#animation-qa)

## Motion hierarchy

Three levels, in priority order. When they compete, the lower level wins.

**Level 1 — interaction.** What the user does: click, hover, tab select, dropdown open, typing, drag, toggle, selection, upload. Establishes agency — someone is driving this.

**Level 2 — product response.** What the software does back: chart updates, report appears, answer streams, status changes, rows populate, workflow completes, content reorganises. This is where the product's value actually lives, and it deserves the most attention.

**Level 3 — cinematic.** Camera push, crop transition, device movement, scene slide, parallax, masked transition. Supports levels 1 and 2 by pointing at them. When level 3 becomes the main event, the video is about the motion design rather than the product — acceptable for a highly stylised brand film, wrong for a demo.

The practical test: if a beat has camera movement but nothing is happening in the interface, either something should be happening or the camera should be still.

## Easing

From `lib/motion.ts`:

- `EASE.out` — decelerate. Default for UI entering; a fast start reads as responsive software.
- `EASE.inOut` — symmetric. Camera moves, where an abrupt start reads as a jump cut.
- `EASE.in` — accelerate. Elements leaving, so they clear frame decisively.
- `enter(frame, fps, delay)` — spring with mild overshoot for physicality.

Prefer opacity and transform over animating layout properties. Animating width or height reflows and re-wraps text, which both looks unstable and breaks the fidelity guarantee — the diff-validated layout is no longer what renders.

Stagger lists at 2–4 frames per item. It reads as a sweep across the list; much more and the last item arrives after the viewer has moved on. For a long list, stagger the first six or so and bring the remainder in together.

Overshoot should be subtle. Springs stiff enough to be noticed make software feel like a toy.

## Retiming for video

Real interface timings are tuned for someone waiting on their own action. On video the viewer already knows what will happen and is waiting for the software, so the same timing feels sluggish.

| Interaction | Real | On video |
|---|---|---|
| Typing | 4–8 chars/sec | 22–35 chars/sec |
| Dropdown open | 150–250ms | 100–150ms |
| Page/route transition | 300–500ms | 150–250ms |
| Loading spinner | however long | 300–600ms, or skip |
| AI streaming | 20–60s | 1.5–3s of real streaming, then accelerate |
| Table population | instant or paged | staggered over 400–700ms |
| Scroll | user-driven | smooth, deliberate, 600–1000ms |

The principle: the viewer should never be waiting for software. But do not compress to the point of dishonesty — if generation genuinely takes 30 seconds, showing enough streaming to communicate that it is generating and then accelerating is fair; cutting straight to a finished answer implies an instant response the product does not deliver.

Skeleton and loading states are worth two or three beats when they are visually characteristic. They also make the response that follows feel earned.

## Cursor choreography

The cursor is narration. It tells the viewer that a person caused what just happened.

Use it when attribution matters — before a click that triggers the product's response — and remove it otherwise. A cursor parked on screen through the whole video stops carrying meaning and becomes one more moving thing.

Choreography that reads well: enter from a believable position rather than materialising over the target; travel on a smooth path with eased in-out; pause 4–8 frames on the target before clicking, so the eye lands there first and the viewer sees the cause before the effect; click once, decisively; leave once the product's response is underway, so nothing competes with it.

`lib/Cursor.tsx` takes frame keyframes with optional click ripples and fades in and out around the first and last keyframe automatically.

```tsx
<Cursor keys={[
  { frame: 6,  x: 980,  y: 620 },   // enters from lower right
  { frame: 20, x: 1268, y: 116 },   // arrives on the filter control
  { frame: 26, x: 1268, y: 116, click: true },  // pauses, then clicks
]} />
```

Mobile scenes get a touch indicator only when the interaction would otherwise be ambiguous. A tap ripple at the point of contact is usually enough; a floating hand is not.

## Camera choreography

Not every scene is a static full-screen capture. Framing options: whole application, focused crop, slow push, single panel, device frame, detail zoom, split composition, UI floating over a brand background.

`lib/Camera.tsx` scales and translates a fixed-size interior, so a push never reflows the layout or resizes type — the validated reconstruction stays intact through the move.

```tsx
<Camera interior={REFERENCE} keys={[
  { frame: 0,  scale: 1 },
  { frame: 90, x: 860, y: 430, scale: 1.08 },   // 8% push toward the result
]}>
  <Interior />
</Camera>
```

Restraint pays. A 5–10% push over two to three seconds is enough to create movement and focus; beyond about 20% the interface starts to feel unstable and the pixels start to soften. Never crop away something the viewer needs to understand the interaction — if the result appears outside the crop, the beat fails no matter how good the move is.

Hold still during the moment that matters. Movement during the product's response splits attention between the camera and the thing the video exists to show.

## Framing for readability

A real interface usually carries more information than a viewer can process in a few seconds. The instinct is to simplify the interface; the better move is to direct the eye and leave the interface alone.

In rough order of preference: crop or push toward the relevant region; time the reveal so the important element arrives last and therefore reads first; use the cursor to point; dim the surrounding UI briefly (a scrim at 30–50% opacity, not a redesign); compose so the important element sits where the eye already is.

Only after those are exhausted is it worth reducing what the interface displays — trimming a table to five rows, hiding a secondary panel. That is a legitimate video-specific simplification. Restyling components is not.

## Transitions

Transitions should come from the product, not from a transition library's defaults.

Options that tend to work: a shared element persists across the cut; a panel expands into the next scene; a card becomes full screen; the camera pans to another region of the same interface; browser transforms into a phone; a mask built from the logo geometry; a wipe in the brand colour; a data visualisation becomes the next scene.

The template's `SceneSlot` handles `cut`, `fade`, `slide` and `scale` within each scene's own frame budget, which keeps timeline arithmetic predictable. Shared-element transitions need authoring across the boundary — render the outgoing element in the incoming scene and interpolate its position.

Vary them. The same crossfade between every scene is a stronger signal that the video was assembled rather than directed than any individual weak choice.

## Anti-patterns

Motion that does not survive contact with a real product demo:

- Everything animating at once, so nothing is emphasised
- Perpetual floating or breathing on cards
- Glow pulses and generic "AI" gradient sweeps the product does not have
- Rotation on UI elements, which are not physical objects
- Particle effects
- Zoom on every scene, which reads as nervousness
- Bouncy springs on business software
- Endless cursor drift with no purpose
- Slow form filling shown in real time
- Arbitrary parallax between UI layers that are coplanar in the product

The test for each: does the product itself do this? If the brand includes a gradient sweep, use it. If not, adding one changes the design language the video is supposed to be documenting.

## Animation QA

Watch the render, not the studio preview, and check for:

- Easing that starts or stops abruptly
- Elements arriving before the thing they belong to
- Single-frame flickers, usually a value crossing a boundary at one frame
- Layout shifting mid-animation — the sign that a layout property is being animated
- Cursor teleporting, or clicking before arriving
- Camera drifting while nothing happens
- Text arriving before its container
- Staggers so long the last item is late
- Seams on a loop where the last frame does not match the first
- Anything the viewer waits for

Render two or three candidate timings for the hero moment and compare. Pacing is hard to judge from a single version, and the hero beat is worth the extra renders.
