# Narrative

Deciding what the video shows, in what order, and what it says.

## Contents
- [Features versus outcomes](#features-versus-outcomes)
- [Scoring candidate moments](#scoring-candidate-moments)
- [Three tiers](#three-tiers)
- [Narrative structures](#narrative-structures)
- [Openings](#openings)
- [Endings](#endings)
- [Storyboard](#storyboard)
- [On-screen copy](#on-screen-copy)
- [Voiceover](#voiceover)
- [Captions](#captions)
- [Audio](#audio)

## Features versus outcomes

The question is never "what does this product have" but "what does it let someone do that they could not do before".

| Feature framing | Outcome framing |
|---|---|
| There is an analytics dashboard | You can see which campaigns actually made money |
| There is an AI assistant | One question, answered from knowledge scattered across the company |
| Supports bulk import | A 12,000-row spreadsheet becomes a working database in one step |
| Real-time collaboration | Two people edit the same doc without a merge conflict |

Score and storyboard the right column. The left column is what the interface contains; the right is why anyone would open it.

## Scoring candidate moments

List every candidate in `analysis/demo-ranking.md` and rate each 0–10:

- **Product importance** — how central to what the product is for
- **Value clarity** — how quickly a viewer grasps why it matters
- **Visual impact** — whether something visually meaningful happens
- **Differentiation** — whether it distinguishes this from competitors
- **Motion potential** — whether interaction or transformation can carry it
- **Narrative fit** — whether it belongs in this story
- **Comprehension speed** — understandable within a few seconds
- **Credibility** — whether showing it makes the product feel more complete
- **Complexity cost** — reconstruction and communication difficulty (subtract this)

Sum the first eight, subtract complexity. Then override the arithmetic where judgement says to, and write down why. The score is a way to think, not a decision procedure — it systematically undervalues the moment that is technically dull but is the actual reason people buy the product, and overvalues anything with a satisfying animation.

Two failure modes worth naming. A moment that scores well on visual impact and poorly on value clarity is decoration; it will look good and teach nothing. A moment that scores well on product importance and poorly on comprehension speed usually needs to be split into two simpler beats rather than dropped.

## Three tiers

**Hero moments** (1–3) — the strongest things the product does. Most screen time, strongest motion, best framing. If a viewer remembers one thing, it is these.

**Supporting moments** (2–5) — reinforce the value proposition and establish that the product is real and complete rather than a single trick.

**Context moments** — navigation, workflow setup, transitions, breadth. Necessary for orientation, and they earn a second or two at most. Time spent on a settings page is time taken from a hero moment.

A 45-second film is roughly: 3–5s opening, 8–12s per hero moment, 3–5s per supporting moment, 1–2s per context beat, 3–5s ending.

## Narrative structures

**Problem → Product → Transformation.** Establish the pain, show the product meeting it, show the outcome. Works when the problem is visually expressible — a chaotic spreadsheet, an overflowing inbox, six open tabs.

**Workflow.** Follow one input through the product to a finished outcome. Strong for tools with a clear throughline, and it inherently demonstrates that the parts connect.

**Capability montage.** Hero feature, supporting features in sequence, hero finish. For visually rich products with many strong moments and no single dominant one. The risk is feeling like a feature list; a consistent visual thread is what prevents that.

**Before → Action → Result.** Excellent for automation and AI: the state of things, the single action, the transformed state. The contrast does the persuading.

**Progressive reveal.** Start tightly cropped on one detail and gradually widen to the whole product. Good when the product is broad and its scope is itself the selling point.

What to avoid: homepage → dashboard → feature 1 → feature 2 → feature 3 → logo. It is not that this order is forbidden, it is that it derives from the app's navigation rather than from an argument, and it reliably produces something that feels like a screen recording with transitions.

Pick one structure, note the alternatives you rejected in `storyboard/storyboard.md`, and say why. Whoever revisits this will want to know whether a different shape was considered.

## Openings

The first three seconds decide whether the rest is watched.

**Immediate product** — open inside the interface with something already happening. Best default for developer tools and SaaS.

**Outcome first** — show the finished result, then reveal how. Strong when the result is visually impressive.

**Problem first** — establish the pain in one shot. Only when the problem reads instantly.

**Brand first** — for major launches where brand context is the point.

A logo animation before the product has appeared spends the most valuable seconds in the video on something the viewer did not come for. If brand needs to open, keep it under a second.

## Endings

The ending should feel composed rather than appended. Options: the product resolves into the logo; the hero result stays on screen behind the CTA; the interface zooms out into product identity; a device stack; the hero feature freezes under a headline; logo plus domain; an availability message.

Keep it short — two to four seconds. A long outro is where attention goes to die, and the CTA is the one thing that should not be watched at half attention.

## Storyboard

Write both `storyboard/storyboard.md` (readable, with reasoning) and `storyboard/storyboard.json` (machine-readable). Do this before writing scene code: it is far cheaper to discover a pacing problem in a table than in rendered frames.

Treat `storyboard.json` as the executable scene contract rather than a second copy of values that are manually maintained elsewhere. The video project should import validated storyboard metadata directly or generate/validate its registry from it.

Per scene include identity, objective, verified product state, capability confidence, duration/still metadata, interaction direction, target formats and an attention map:

```json
{
  "fps": 30,
  "referenceViewport": { "width": 1440, "height": 900 },
  "narrative": "Before → Action → Result",
  "scenes": [
    {
      "id": "ai-query",
      "component": "AiQueryScene",
      "objective": "Show one question replacing an afternoon of searching",
      "feature": "Assistant",
      "state": "assistant-empty → assistant-answer",
      "capabilityConfidence": "VERIFIED",
      "role": "hero",
      "durationFrames": 126,
      "stillFrame": 118,
      "startFrame": "Empty assistant panel, cursor absent",
      "endFrame": "Answer complete, three sources cited",
      "interaction": "Prompt types rapidly, submit, answer streams then accelerates",
      "camera": "Static, then 8% push toward the answer",
      "cursor": "Enters, pauses on input, clicks once, leaves",
      "textOverlay": null,
      "audioCue": "keystroke bed, soft completion cue",
      "transition": "fade",
      "narrativePurpose": "Primary aha moment",
      "formats": ["16:9", "9:16", "1:1"],
      "focus": {
        "primary": ["generated answer", "cited sources"],
        "secondary": ["prompt input"],
        "suppress": ["profile avatar", "secondary navigation"]
      }
    }
  ]
}
```

### Attention map

The focus map states what the viewer should look at, not what the reconstruction is allowed to redesign.

- **primary** — the value-bearing element; gets the cleanest reveal, strongest hold and clearest framing
- **secondary** — supports comprehension without competing with the primary focus
- **suppress** — real UI that should remain visually quiet; do not give it decorative motion or unnecessary cursor attention

Use camera movement, timing, cursor choreography, selective dimming and crop decisions to reinforce the focus hierarchy while preserving the actual product styling.

Every scene needs an objective that is not "show the X screen". If the objective cannot be stated as something the viewer should now understand, the scene is probably a context beat that wants to be shorter, or it should be cut.

Before rendering, validate at minimum: unique scene IDs, valid referenced components/states, positive durations, still frames inside bounds, known formats, non-empty objectives and a primary focus for hero scenes. If the bundle does not contain a schema/helper, perform equivalent validation in the available runtime.

## On-screen copy

Derive copy from what the product actually says: repository strings, landing page, README, docs, feature names, real behaviour. Copy invented from scratch tends to describe a generic product rather than this one.

Specificity beats aspiration:

| Weak | Stronger |
|---|---|
| AI-powered insights | Turn 40 pages of feedback into three priorities |
| Work smarter | Close the books in an afternoon |
| Unlock your potential | Every dependency, mapped, in nine seconds |
| Revolutionise your workflow | One import. No schema to write. |

Keep overlays to a handful of words — a viewer cannot read a sentence and watch an interaction at once. If copy and UI compete, one of them is redundant.

Record everything in `script/on-screen-copy.md` with the frame ranges, so timing can be adjusted without hunting through scene code.

## Voiceover

Write `script/voiceover.md` when narration is wanted. The division of labour: the UI shows *how*, narration explains *why it matters*. Narrating clicks wastes the channel on something the viewer can already see.

| Weak | Stronger |
|---|---|
| Then click the Analytics button | See exactly where growth is coming from |
| Here you can add a new project | Set up a workspace in the time it takes to name it |
| The dashboard shows your metrics | Every number here updates as your data lands |

Write to the visual timing rather than writing a script and squeezing the visuals to fit. Roughly 2.5 words per second read at a natural pace; leave silence around the hero moment so the product gets a beat on its own.

## Captions

Most social video is watched muted, so captions are the primary channel there rather than an accessibility afterthought.

Produce `exports/captions.srt` and `exports/captions.vtt` for players that support them, and burn in for social. Respect safe margins: 9:16 needs roughly 12% clear at the bottom for platform UI, and 1:1 needs bottom clearance too. Keep to two lines, around 32 characters each, and break at clause boundaries — a caption split mid-phrase costs the viewer a beat of comprehension.

## Audio

Write `script/audio-plan.md` if audio is in scope. Layers: music bed, UI interaction sounds, transition whooshes, notification sounds, keyboard, success feedback, voiceover.

Restraint is the whole discipline. Sound on every animation becomes noise and makes the product feel busy; sound on the three moments that matter makes those moments land. Reserve the strongest cue for the hero beat — a single soft confirmation on completion does more than a full effects bed.

Mux with `python scripts/encode_variants.py master.mp4 --audio mix.wav --out final.mp4`.
