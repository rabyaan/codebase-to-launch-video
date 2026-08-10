# Product Launch Video

A codebase-first Agent Skill for turning an existing software product into a directed, fidelity-checked launch or demo video.

Instead of screen-recording an app and adding transitions, this skill analyzes the actual product, identifies the strongest demo moments, extracts the product's real design system, reuses or reconstructs only the UI states required for the story, validates those scenes against the real interface, and composes deterministic video outputs.

## What it does

The default workflow is:

```text
Video brief
→ Product and capability analysis
→ Design-system extraction
→ Screen/state inventory
→ Demo-moment selection
→ Storyboard
→ UI reuse / reconstruction
→ Fidelity validation
→ Motion direction
→ Remotion composition
→ ffmpeg delivery
```

The skill is designed for web and native products, including React, Next.js, Vue, Svelte, plain HTML, Electron, React Native, Flutter, SwiftUI, Jetpack Compose, dashboards, browser extensions, and similar application UIs.

## Rendering pipeline

Preferred pipeline:

```text
Product UI / codebase
       ↓
Playwright
(reference capture, state reproduction, validation)
       ↓
Remotion
(scene composition, animation, timeline, final render)
       ↓
ffmpeg
(encoding, variants, loops, captions, audio)
```

Fallback when Remotion cannot be provisioned:

```text
HTML/browser scenes
       ↓
Playwright frame sequence
       ↓
ffmpeg
```

## Repository contents

```text
product-launch-video/
├── SKILL.md
├── README.md
├── LICENSE.md
├── requirements.txt
├── .gitignore
├── references/
│   ├── pipeline-setup.md
│   ├── reconstruction.md
│   ├── design-system.md
│   ├── motion.md
│   ├── delivery.md
│   └── narrative.md
├── scripts/
│   ├── extract_tokens.py
│   ├── capture_reference.py
│   ├── compare_fidelity.py
│   ├── render_frames.py
│   └── encode_variants.py
└── assets/
    └── remotion-template/
```

`SKILL.md` is the agent-facing orchestrator. `references/` contains deeper operating guidance. `scripts/` contains reusable helpers. `assets/remotion-template/` is copied into the target project's isolated `product-video/` workspace when Remotion is used.

## Requirements

The full pipeline can use:

- Node.js
- npm
- Python 3
- Playwright + Chromium
- Pillow
- NumPy
- ffmpeg
- Remotion (installed inside the bundled video template when copied)

Install Python dependencies with:

```bash
python -m pip install -r requirements.txt
python -m playwright install chromium
```

`ffmpeg` is a system dependency and is not bundled.

For the Remotion path, the skill copies `assets/remotion-template/` into the target project, then runs `npm install` there. That generates the target workspace's lockfile. Keep that lockfile with the generated video project to reduce render drift.

## Installation

This repository is already a complete skill folder. Install or clone the `product-launch-video/` directory into the skills location used by your agent.

Generic Git installation:

```bash
git clone <YOUR-REPOSITORY-URL> product-launch-video
```

Then place or clone that folder into the agent's supported skills directory. Agent-specific locations differ, so use the installation path supported by the agent you are running.

## Usage

Once installed, give the agent access to the product repository and ask for the desired output, for example:

```text
Create a 30–45 second launch video for this product.
```

or:

```text
Turn this app into a launch video and a 9:16 social cut.
```

The skill should establish or infer the brief, inspect the product, select the most valuable states, create an isolated `product-video/` workspace, build and validate the selected scenes, and render the requested outputs.

## Output workspace

The skill creates video-specific work inside the target product repository rather than modifying the application architecture:

```text
product-video/
├── analysis/
├── design-system/
├── storyboard/
├── script/
├── assets/
├── validation/
├── video/
├── exports/
└── README.md
```

## Core rules

- Do not start with a screen recording.
- Do not convert the whole application when only a handful of states reach the film.
- Demo data may be fictional; product capabilities may not be invented.
- Preserve the real product's visual identity instead of redesigning it.
- Treat fidelity metrics as diagnostics, not universal truth.
- Keep scene renders deterministic.
- Keep video infrastructure isolated from the production application.
- Prefer Remotion for composition; fall back to Playwright frame rendering + ffmpeg when necessary.

## License

MIT. See `LICENSE.md`.
