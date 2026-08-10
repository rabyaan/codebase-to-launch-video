#!/usr/bin/env python3
"""Capture deterministic reference screenshots of a running application.

These screenshots are the ground truth the reconstruction gets measured against,
so the capture conditions have to be pinned down: same viewport, same pixel
ratio, fonts fully loaded, animations frozen mid-flight rather than caught at a
random point. Two runs of this script on an unchanged app should produce
byte-identical PNGs. If they don't, something in the page is time- or
network-dependent and needs a fixture before it is worth reconstructing.

Usage
-----
Single state:
    python capture_reference.py --url http://localhost:3000/dashboard \
        --out validation/reference/dashboard.png

Many states from a spec file (preferred - keeps captures reproducible):
    python capture_reference.py --spec product-video/validation/states.json \
        --out-dir product-video/validation/reference

Spec format:
    {
      "base_url": "http://localhost:3000",
      "viewport": {"width": 1440, "height": 900, "dpr": 2},
      "color_scheme": "light",
      "hide": [".cookie-banner", "[data-live-clock]"],
      "states": [
        {"id": "dashboard-initial", "path": "/dashboard", "wait_for": ".revenue-chart"},
        {"id": "dashboard-filter-open", "path": "/dashboard", "steps": [
           {"click": "[data-testid='filter-trigger']"},
           {"wait": 400}
        ]},
        {"id": "sidebar-detail", "path": "/dashboard", "clip": {"x":0,"y":0,"width":260,"height":900}}
      ]
    }

Step verbs: click, hover, type ({"type": "sel", "text": "..."}), press,
scroll ({"scroll": 400} or {"scroll": "sel"}), wait (ms), wait_for (selector),
eval (JS string).
"""

import argparse
import json
import pathlib
import sys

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

# Injected before any page script runs. Freezing animation rather than disabling
# it matters: `display: none` on an animated element changes layout, while
# pausing keeps the element in its final resting position, which is the state a
# viewer actually sees in a still frame.
FREEZE_CSS = """
*, *::before, *::after {
  animation-play-state: paused !important;
  animation-delay: -1s !important;
  transition: none !important;
  caret-color: transparent !important;
}
html { scroll-behavior: auto !important; }
"""

FREEZE_JS = """
// Pin randomness and the clock so charts, ids and relative timestamps are stable.
(() => {
  let seed = 42;
  Math.random = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
  const FIXED = new Date('2025-01-15T10:30:00Z').getTime();
  const _Date = Date;
  window.Date = class extends _Date {
    constructor(...a) { return a.length ? new _Date(...a) : new _Date(FIXED); }
    static now() { return FIXED; }
  };
  window.Date.prototype = _Date.prototype;
})();
"""


def run_steps(page, steps):
    for step in steps or []:
        if "click" in step:
            page.click(step["click"])
        elif "hover" in step:
            page.hover(step["hover"])
        elif "type" in step:
            page.fill(step["type"], step.get("text", ""))
        elif "press" in step:
            page.keyboard.press(step["press"])
        elif "scroll" in step:
            target = step["scroll"]
            if isinstance(target, str):
                page.eval_on_selector(target, "el => el.scrollIntoView({block:'start'})")
            else:
                page.evaluate("y => window.scrollTo(0, y)", target)
        elif "wait_for" in step:
            page.wait_for_selector(step["wait_for"])
        elif "wait" in step:
            page.wait_for_timeout(step["wait"])
        elif "eval" in step:
            page.evaluate(step["eval"])
        else:
            print(f"  ! unknown step, skipped: {step}")


def settle(page, hide_selectors):
    """Get the page into a repeatable resting state before the shutter fires."""
    for sel in hide_selectors or []:
        page.evaluate(
            "sel => document.querySelectorAll(sel).forEach(e => e.style.visibility='hidden')", sel
        )
    try:
        page.wait_for_load_state("networkidle", timeout=10_000)
    except Exception:
        pass  # long-polling / websocket apps never go idle; not fatal
    page.evaluate("() => document.fonts && document.fonts.ready")
    page.wait_for_timeout(250)


def capture(spec, out_dir, only=None):
    vp = spec.get("viewport", {})
    width, height, dpr = vp.get("width", 1440), vp.get("height", 900), vp.get("dpr", 2)
    base = spec.get("base_url", "").rstrip("/")
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []

    with sync_playwright() as p:
        browser = p.chromium.launch(args=BROWSER_FLAGS)
        ctx = browser.new_context(
            viewport={"width": width, "height": height},
            device_scale_factor=dpr,
            color_scheme=spec.get("color_scheme", "light"),
            reduced_motion="reduce",
            locale=spec.get("locale", "en-US"),
            timezone_id=spec.get("timezone", "UTC"),
        )
        ctx.add_init_script(FREEZE_JS)

        for state in spec["states"]:
            sid = state["id"]
            if only and sid not in only:
                continue
            url = state.get("url") or base + state.get("path", "/")
            page = ctx.new_page()
            print(f"-> {sid}  {url}")
            page.goto(url, wait_until="domcontentloaded")
            page.add_style_tag(content=FREEZE_CSS)
            if state.get("wait_for"):
                page.wait_for_selector(state["wait_for"])
            settle(page, spec.get("hide", []))
            run_steps(page, state.get("steps"))
            page.add_style_tag(content=FREEZE_CSS)  # re-apply: steps may inject nodes
            page.wait_for_timeout(state.get("settle_ms", 200))

            path = out_dir / f"{sid}.png"
            shot = {"path": str(path)}
            if state.get("clip"):
                shot["clip"] = state["clip"]
            elif state.get("full_page"):
                shot["full_page"] = True
            page.screenshot(**shot)
            page.close()
            written.append(sid)
            print(f"   saved {path}")

        browser.close()

    manifest = out_dir / "capture-manifest.json"
    manifest.write_text(json.dumps(
        {"viewport": {"width": width, "height": height, "dpr": dpr},
         "color_scheme": spec.get("color_scheme", "light"),
         "captured": written}, indent=2))
    print(f"\n{len(written)} state(s) captured. Conditions recorded in {manifest}")
    print("Reconstructions must be rendered at this same viewport and dpr to be comparable.")
    return written


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--spec", help="JSON state spec file")
    ap.add_argument("--url", help="single URL to capture instead of a spec")
    ap.add_argument("--out", help="output PNG path (with --url)")
    ap.add_argument("--out-dir", default="validation/reference")
    ap.add_argument("--width", type=int, default=1440)
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--dpr", type=float, default=2)
    ap.add_argument("--only", nargs="*", help="capture only these state ids")
    a = ap.parse_args()

    if a.url:
        out = pathlib.Path(a.out or "reference.png")
        spec = {"base_url": "", "viewport": {"width": a.width, "height": a.height, "dpr": a.dpr},
                "states": [{"id": out.stem, "url": a.url}]}
        capture(spec, out.parent if out.parent.name else ".")
    elif a.spec:
        capture(json.loads(pathlib.Path(a.spec).read_text()), a.out_dir, a.only)
    else:
        ap.error("pass --spec or --url")


if __name__ == "__main__":
    main()
