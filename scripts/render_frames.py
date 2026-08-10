#!/usr/bin/env python3
"""Render a browser scene to video by stepping it one frame at a time.

Remotion is the preferred renderer; use this when Remotion is unavailable, when a
scene is plain HTML rather than React, or when you want a fast single-scene
preview without booting the whole composition.

The scene must expose a seek contract so rendering is driven by frame number
rather than by the wall clock:

    window.SCENE = {
      durationInFrames: 120,
      fps: 30,
      seek(frame) { ...position everything for this frame... }   // may return a Promise
    };

Frame N must always look identical no matter when or in what order it is
requested. That is the whole point - a scene that reads `Date.now()`, uses CSS
transitions, or fires unseeded `Math.random()` will tear or flicker in the render
even though it looks fine in a live browser. CSS animation and transitions are
force-disabled here so that class of bug surfaces immediately rather than in the
final export.

Usage
-----
    python render_frames.py scenes/ai-query/index.html --out video/ai-query.mp4
    python render_frames.py scenes/ai-query/index.html --still 0 \
        --out validation/rendered/ai-query.png        # for fidelity diffing
    python render_frames.py scenes/hero/index.html --out exports/hero-loop.webm --transparent
"""

import argparse
import pathlib
import shutil
import subprocess
import sys
import tempfile

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sys.exit("playwright is required: pip install playwright && playwright install chromium")

# Reference capture and scene rendering must rasterise identically or every glyph
# registers as a difference and the fidelity score becomes meaningless. Grayscale
# antialiasing (--disable-lcd-text) is also the correct choice for video: subpixel
# AA assumes an RGB-stripe display and produces colour fringing once the frame is
# scaled and chroma-subsampled by the encoder.
BROWSER_FLAGS = [
    "--force-color-profile=srgb",
    "--font-render-hinting=none",
    "--disable-lcd-text",
]

KILL_CSS_TIME = """
*, *::before, *::after {
  animation: none !important;
  transition: none !important;
  caret-color: transparent !important;
}
"""

DETECT_CSS_ANIM = """
() => {
  const hits = [];
  for (const el of document.querySelectorAll('*')) {
    const s = getComputedStyle(el);
    if (s.animationName !== 'none' || (s.transitionDuration && s.transitionDuration !== '0s')) {
      hits.push(el.tagName.toLowerCase() + (el.className ? '.' + String(el.className).split(' ')[0] : ''));
    }
    if (hits.length > 6) break;
  }
  return hits;
}
"""


def to_url(target):
    if target.startswith(("http://", "https://", "file://")):
        return target
    p = pathlib.Path(target).resolve()
    if not p.exists():
        sys.exit(f"scene not found: {p}")
    return p.as_uri()


def encode(frames_dir, out, fps, transparent, crf, extra):
    out = pathlib.Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    pattern = str(frames_dir / "%06d.png")
    if out.suffix == ".webm":
        codec = ["-c:v", "libvpx-vp9", "-crf", str(crf), "-b:v", "0",
                 "-pix_fmt", "yuva420p" if transparent else "yuv420p"]
    elif out.suffix == ".gif":
        # Two-pass palette keeps UI text legible; a single pass smears thin type.
        pal = frames_dir / "palette.png"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps),
                        "-i", pattern, "-vf", "palettegen=stats_mode=diff", str(pal)], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", pattern,
                        "-i", str(pal), "-lavfi", "paletteuse=dither=bayer:bayer_scale=3", str(out)],
                       check=True)
        return out
    else:
        codec = ["-c:v", "libx264", "-crf", str(crf), "-pix_fmt", "yuv420p",
                 "-preset", "slow", "-movflags", "+faststart"]
    cmd = (["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", pattern]
           + codec + (extra or []) + [str(out)])
    subprocess.run(cmd, check=True)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scene", help="path or URL to the scene HTML")
    ap.add_argument("--out", required=True, help=".mp4 / .webm / .gif, or .png with --still")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--dpr", type=float, default=1, help="use 2 when diffing against a 2x reference")
    ap.add_argument("--fps", type=int, help="overrides window.SCENE.fps")
    ap.add_argument("--frames", type=int, help="overrides window.SCENE.durationInFrames")
    ap.add_argument("--range", nargs=2, type=int, metavar=("START", "END"))
    ap.add_argument("--still", type=int, help="render only this frame, as PNG")
    ap.add_argument("--transparent", action="store_true", help="alpha channel (webm only)")
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--keep-frames", action="store_true")
    ap.add_argument("--ffmpeg-args", nargs="*", dest="extra")
    a = ap.parse_args()

    if not a.still and not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found on PATH")

    url = to_url(a.scene)
    work = pathlib.Path(tempfile.mkdtemp(prefix="pv-frames-"))

    with sync_playwright() as p:
        browser = p.chromium.launch(args=BROWSER_FLAGS)
        ctx = browser.new_context(viewport={"width": a.width, "height": a.height},
                                  device_scale_factor=a.dpr, reduced_motion="reduce",
                                  timezone_id="UTC", locale="en-US")
        page = ctx.new_page()
        page.goto(url, wait_until="load")
        page.add_style_tag(content=KILL_CSS_TIME)
        page.evaluate("() => document.fonts && document.fonts.ready")

        leftovers = page.evaluate(DETECT_CSS_ANIM)
        if leftovers:
            print("note: CSS animation/transition declared on: " + ", ".join(leftovers))
            print("      disabled for rendering - drive these from seek(frame) instead.")

        has_scene = page.evaluate("() => !!(window.SCENE && typeof window.SCENE.seek === 'function')")
        if a.still is not None and not has_scene:
            # A static reconstruction with no animation yet is a legitimate case
            # during the fidelity loop, so don't fail on it.
            print("note: no window.SCENE.seek found - capturing the page as-is.")
        elif not has_scene:
            sys.exit("scene must define window.SCENE = { durationInFrames, fps, seek(frame) }\n"
                     "See references/pipeline-setup.md for the contract.")

        fps = a.fps or (page.evaluate("() => window.SCENE && window.SCENE.fps") or 30)
        total = a.frames or (page.evaluate("() => window.SCENE && window.SCENE.durationInFrames") or 1)

        if a.still is not None:
            if has_scene:
                page.evaluate("f => window.SCENE.seek(f)", a.still)
                page.wait_for_timeout(60)
            out = pathlib.Path(a.out)
            out.parent.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(out))
            print(f"still frame {a.still} -> {out}  ({a.width}x{a.height} @{a.dpr}x)")
            browser.close()
            return

        start, end = (a.range if a.range else (0, total - 1))
        print(f"rendering frames {start}-{end} at {fps}fps, {a.width}x{a.height} @{a.dpr}x")
        for i, f in enumerate(range(start, end + 1)):
            page.evaluate("f => window.SCENE.seek(f)", f)
            page.wait_for_timeout(0)
            page.screenshot(path=str(work / f"{i:06d}.png"),
                            omit_background=a.transparent)
            if f % 30 == 0 or f == end:
                print(f"  frame {f}/{end}")
        browser.close()

    out = encode(work, a.out, fps, a.transparent, a.crf, a.extra)
    dur = (end - start + 1) / fps
    print(f"\n{out}  ({dur:.2f}s, {end - start + 1} frames)")
    if a.keep_frames:
        print(f"frames kept in {work}")
    else:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
