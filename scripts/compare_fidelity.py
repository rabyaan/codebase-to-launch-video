#!/usr/bin/env python3
"""Measure how closely a reconstructed UI state matches its reference capture.

Eyeballing two screenshots side by side reliably misses the errors that matter
most on video - a sidebar 6px too narrow, a font weight one step light, a card
radius that is 8px instead of 12px. Those read as "slightly off" to a viewer who
knows the product, which is exactly the failure this pipeline exists to avoid.

So this reports two things: a single similarity number for tracking progress, and
a ranked list of *where* the differences are, in pixel coordinates, so the next
edit is targeted rather than a guess.

Depends only on Pillow + numpy.

Usage
-----
One pair:
    python compare_fidelity.py reference.png reconstruction.png --out-dir validation/diffs

Whole directory (matches files by name, writes validation/report.md):
    python compare_fidelity.py --ref-dir validation/reference \
        --rec-dir validation/rendered --out-dir validation/diffs \
        --report validation/report.md

Similarity metrics are diagnostics, not universal perceptual truth. By default the
script reports scores, diff regions and structural warnings without imposing a
global SSIM pass/fail gate. Pass --threshold only when the project has established
a comparison threshold for its own capture/render environment.
"""

import argparse
import json
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

WINDOW = 7          # SSIM window; small enough to catch single-element shifts
DIFF_TOL = 8        # per-channel 0-255 delta treated as a real difference, not AA noise

BANDS = [
    (0.995, "very high similarity", "Inspect high-salience regions before approving; the score alone is not approval."),
    (0.980, "high similarity", "Check the flagged regions, especially typography, chrome dimensions and primary actions."),
    (0.950, "moderate similarity", "Expect visible structural or rasterization differences; inspect the diff before deciding what matters."),
    (0.000, "low similarity", "Re-check layout, fonts, assets, spacing and capture conditions against the reference."),
]

# A localised structural error - a panel 8px off, a wrong radius, a substituted font
# weight - barely moves whole-image SSIM because product UI is mostly flat surface.
# A localised error can barely move whole-image SSIM because product UI is mostly
# flat surface. These values therefore create inspection flags, not universal
# perceptual failure rules.
REGION_FAIL_DELTA = 40
REGION_FAIL_PCT = 5.0


def _box_mean(a, k):
    """Windowed mean via integral image - keeps SSIM dependency-free and fast."""
    pad = k // 2
    ap = np.pad(a, pad, mode="reflect")
    c = np.cumsum(np.cumsum(ap, axis=0), axis=1)
    c = np.pad(c, ((1, 0), (1, 0)), mode="constant")
    s = c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]
    return s / (k * k)


def ssim_map(x, y, k=WINDOW):
    x, y = x.astype(np.float64), y.astype(np.float64)
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    mx, my = _box_mean(x, k), _box_mean(y, k)
    vx = np.maximum(_box_mean(x * x, k) - mx * mx, 0)
    vy = np.maximum(_box_mean(y * y, k) - my * my, 0)
    vxy = _box_mean(x * y, k) - mx * my
    return (((2 * mx * my + c1) * (2 * vxy + c2)) /
            ((mx * mx + my * my + c1) * (vx + vy + c2)))


def worst_regions(smap, delta, cols=12, rows=8, top=6):
    """Rank tiles by SSIM *and* by peak colour error.

    SSIM over a whole screenshot is dominated by the flat areas, and product UI is
    mostly flat - so a badly wrong button can sit inside a 0.999 overall score and
    never get flagged. Peak channel delta catches exactly that case, which is why
    both criteria are needed to produce a list worth acting on.
    """
    h, w = smap.shape
    th, tw = h // rows, w // cols
    tiles = []
    for r in range(rows):
        for c in range(cols):
            y0, x0 = r * th, c * tw
            y1 = h if r == rows - 1 else y0 + th
            x1 = w if c == cols - 1 else x0 + tw
            dt = delta[y0:y1, x0:x1]
            tiles.append({"x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0,
                          "ssim": round(float(smap[y0:y1, x0:x1].mean()), 4),
                          "max_delta": int(dt.max()),
                          "pct_differing": round(float((dt > DIFF_TOL).mean() * 100), 2)})
    flagged = [t for t in tiles if t["ssim"] < 0.985 or
               (t["max_delta"] > 24 and t["pct_differing"] > 1.0)]
    flagged.sort(key=lambda t: (t["ssim"], -t["max_delta"]))
    return flagged[:top]


def label(img, text):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, img.width, 26], fill=(17, 17, 20))
    d.text((8, 7), text, fill=(255, 255, 255))
    return img


def compare(ref_path, rec_path, out_dir, allow_resize=False, name=None):
    ref = Image.open(ref_path).convert("RGB")
    rec = Image.open(rec_path).convert("RGB")
    name = name or pathlib.Path(ref_path).stem
    size_note = None

    if ref.size != rec.size:
        size_note = f"size mismatch: reference {ref.size} vs reconstruction {rec.size}"
        if not allow_resize:
            # Almost always a viewport or device-pixel-ratio mismatch rather than a
            # layout bug, and resizing would hide the real cause.
            return {"name": name, "ssim": 0.0, "band": "size mismatch", "note": size_note,
                    "advice": "Render the reconstruction at the reference's viewport and dpr "
                              "(see capture-manifest.json), then re-run.",
                    "regions": [], "diff_pct": 100.0}
        rec = rec.resize(ref.size, Image.LANCZOS)

    a, b = np.asarray(ref), np.asarray(rec)
    gray_a = a @ np.array([0.299, 0.587, 0.114])
    gray_b = b @ np.array([0.299, 0.587, 0.114])
    smap = ssim_map(gray_a, gray_b)
    score = float(smap.mean())

    delta = np.abs(a.astype(np.int16) - b.astype(np.int16)).max(axis=2)
    diff_pct = float((delta > DIFF_TOL).mean() * 100)
    changed = int((delta > 0).sum())
    max_delta = int(delta.max())

    band, advice = next((n, adv) for t, n, adv in BANDS if score >= t)
    regions = worst_regions(smap, delta)

    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Heat panel: red where structurally different, so it reads at a glance.
    heat = (np.clip(1 - smap, 0, 1) ** 0.6 * 255).astype(np.uint8)
    heat_rgb = np.stack([np.full_like(heat, 255), 255 - heat, 255 - heat], axis=2)
    over = (a * 0.35 + heat_rgb * 0.65).astype(np.uint8)
    heat_img = Image.fromarray(over)
    for t in regions:
        ImageDraw.Draw(heat_img).rectangle(
            [t["x"], t["y"], t["x"] + t["w"] - 1, t["y"] + t["h"] - 1], outline=(0, 0, 255), width=3)

    panels = [label(ref.copy(), "REFERENCE"), label(rec.copy(), "RECONSTRUCTION"),
              label(heat_img, f"DIFF  ssim={score:.4f}  {band}")]
    gap, w, h = 12, ref.width, ref.height
    sheet = Image.new("RGB", (w * 3 + gap * 2, h), (24, 24, 28))
    for i, p in enumerate(panels):
        sheet.paste(p, (i * (w + gap), 0))
    diff_path = out_dir / f"{name}-diff.png"
    sheet.save(diff_path)

    return {"name": name, "ssim": round(score, 4), "diff_pct": round(diff_pct, 2),
            "changed_pixels": changed, "max_channel_delta": max_delta,
            "band": band, "advice": advice, "regions": regions,
            "diff_image": str(diff_path), "note": size_note}


def structural_failures(r):
    return [t for t in r.get("regions", [])
            if t["max_delta"] > REGION_FAIL_DELTA and t["pct_differing"] > REGION_FAIL_PCT]


def passed(r, threshold):
    if r.get("band") == "size mismatch":
        return False
    if threshold is None:
        return True
    return r["ssim"] >= threshold


def print_result(r):
    print(f"\n{r['name']}: ssim {r['ssim']}  ({r['band']})  {r.get('diff_pct', '?')}% of pixels differ"
          f"  (max channel delta {r.get('max_channel_delta', '?')})")
    if r.get("note"):
        print(f"  ! {r['note']}")
    print(f"  {r['advice']}")
    if r["regions"]:
        print("  regions to inspect (x, y, w, h):")
        for t in r["regions"]:
            print(f"    ({t['x']:>4}, {t['y']:>4}, {t['w']:>4}, {t['h']:>4})  "
                  f"ssim {t['ssim']}  peak delta {t['max_delta']}  {t['pct_differing']}% differing")
    sf = structural_failures(r)
    if sf:
        print(f"  {len(sf)} high-difference region(s) need visual inspection - localised errors")
        print("  like a shifted panel, wrong radius or substituted font can barely move the overall score.")
    if r.get("diff_image"):
        print(f"  view: {r['diff_image']}")


def determinism_verdict(r):
    """Two renders of the same frame: is the difference real, or rasteriser noise?

    Chromium does not rasterise antialiased text and SVG bit-identically across
    process launches, so `cmp` on two PNGs reports drift that isn't there. What
    matters is the shape of the difference: a handful of pixels a few levels apart
    along glyph edges is the renderer; anything broader means the scene itself is
    reading a clock, an unseeded random, or a network response.
    """
    changed, mx = r.get("changed_pixels", 0), r.get("max_channel_delta", 0)
    print(f"\n{r['name']}: {changed} pixel(s) differ, max channel delta {mx}")
    if changed == 0:
        print("  Bit-identical. Deterministic.")
        return True
    if changed <= 400 and mx <= 6:
        print("  Antialiasing-level noise only - deterministic for practical video purposes.")
        print("  The difference is visually negligible, but the PNG bytes are not identical.")
        return True
    print("  Real nondeterminism. Something in the scene is not a pure function of frame:")
    print("    check for Date.now(), unseeded Math.random(), CSS transitions,")
    print("    network calls, or unresolved async. See references/pipeline-setup.md.")
    if r.get("regions"):
        print("  drifting regions (x, y, w, h):")
        for t_ in r["regions"][:4]:
            print(f"    ({t_['x']}, {t_['y']}, {t_['w']}, {t_['h']})")
    return False


def write_report(results, path, threshold):
    lines = ["# Visual fidelity report", ""]
    if threshold is None:
        lines += ["No universal SSIM pass threshold applied. Scores and region flags are diagnostics; approve fidelity by inspecting high-salience regions.", "",
                  "| State | SSIM | Pixels differing | Review |", "|---|---|---|---|"]
        for r in results:
            review = "FIX CAPTURE SIZE" if r.get("band") == "size mismatch" else "INSPECT DIFF"
            lines.append(f"| {r['name']} | {r['ssim']} | {r.get('diff_pct','-')}% | {review} - {r['band']} |")
        flagged = [r for r in results if r.get("regions") or r.get("band") == "size mismatch"]
    else:
        lines += [f"Project-specific SSIM gate: >= {threshold}",
                  "This threshold is a project diagnostic, not a universal definition of pixel-perfect fidelity.", "",
                  "| State | SSIM | Pixels differing | Gate |", "|---|---|---|---|"]
        for r in results:
            mark = "PASS" if passed(r, threshold) else "FAIL"
            lines.append(f"| {r['name']} | {r['ssim']} | {r.get('diff_pct','-')}% | {mark} - {r['band']} |")
        flagged = [r for r in results if not passed(r, threshold) or r.get("regions")]

    if flagged:
        lines += ["", "## Regions to inspect", ""]
        for r in flagged:
            lines += [f"### {r['name']}", "", r["advice"], ""]
            if r.get("note"):
                lines += [f"- {r['note']}", ""]
            for t in r.get("regions", []):
                lines.append(f"- region x={t['x']} y={t['y']} w={t['w']} h={t['h']} — "
                             f"ssim {t['ssim']}, peak delta {t['max_delta']}, "
                             f"{t['pct_differing']}% of pixels differing")
            lines.append("")
    else:
        lines += ["", "No automatically flagged regions. Still inspect the primary focus and other high-salience UI before animation.", ""]
    p = pathlib.Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(lines))
    print(f"\nreport -> {p}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reference", nargs="?")
    ap.add_argument("reconstruction", nargs="?")
    ap.add_argument("--ref-dir")
    ap.add_argument("--rec-dir")
    ap.add_argument("--out-dir", default="validation/diffs")
    ap.add_argument("--report")
    ap.add_argument("--threshold", type=float, default=None,
                    help="optional project-specific SSIM gate; omitted by default because fidelity thresholds are environment-dependent")
    ap.add_argument("--allow-resize", action="store_true",
                    help="scale reconstruction to reference size instead of failing")
    ap.add_argument("--json", help="write raw metrics here")
    ap.add_argument("--determinism", action="store_true",
                    help="treat the two inputs as two renders of the SAME frame and report "
                         "whether the difference is real drift or rasteriser noise")
    a = ap.parse_args()

    results = []
    if a.ref_dir and a.rec_dir:
        refs = sorted(pathlib.Path(a.ref_dir).glob("*.png"))
        for ref in refs:
            rec = pathlib.Path(a.rec_dir) / ref.name
            if not rec.exists():
                print(f"- {ref.stem}: no reconstruction at {rec}, skipped")
                continue
            r = compare(ref, rec, a.out_dir, a.allow_resize)
            if not a.determinism:
                print_result(r)
            results.append(r)
    elif a.reference and a.reconstruction:
        r = compare(a.reference, a.reconstruction, a.out_dir, a.allow_resize)
        if not a.determinism:
            print_result(r)
        results.append(r)
    else:
        ap.error("pass two image paths, or --ref-dir and --rec-dir")

    if a.determinism:
        ok = all(determinism_verdict(r) for r in results)
        sys.exit(0 if ok else 1)

    if a.report:
        write_report(results, a.report, a.threshold)
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(results, indent=2))

    if a.threshold is not None:
        bad = [r for r in results if not passed(r, a.threshold)]
        if bad:
            worst = min(r["ssim"] for r in bad)
            print(f"\n{len(bad)} state(s) failed the project-specific gate (worst ssim {worst}, "
                  f"threshold {a.threshold}). Inspect the diffs and correct meaningful fidelity errors.")
            sys.exit(1)
    elif any(r.get("band") == "size mismatch" for r in results):
        sys.exit(1)


if __name__ == "__main__":
    main()
