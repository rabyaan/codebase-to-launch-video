#!/usr/bin/env python3
"""Reverse-engineer a running app's design system from its computed styles.

Reading a codebase tells you what the theme file *declares*. Reading the rendered
DOM tells you what actually reaches the screen after cascade, framework defaults,
utility classes and overrides - and that is what a reconstruction has to match.
Doing both is how you catch the case where the Tailwind config says the radius is
8px but every card in production renders at 12px.

Output is a starting point, not a finished token set: the frequency ranking finds
the values in use, but naming them (which grey is `--border` and which is
`--surface-2`) needs the judgement of someone who has looked at the product.

Usage
-----
    python extract_tokens.py http://localhost:3000/dashboard \
        --out-dir product-video/design-system

    python extract_tokens.py http://localhost:3000/dashboard \
        http://localhost:3000/settings --out-dir product-video/design-system
"""

import argparse
import collections
import json
import pathlib
import sys

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sys.exit("playwright is required: pip install playwright && playwright install chromium")

SCRAPE = r"""
() => {
  const out = {
    cssVars: {}, fontFamilies: [], fontSizes: [], fontWeights: [], lineHeights: [],
    letterSpacings: [], colors: [], backgrounds: [], borderColors: [], borderWidths: [],
    radii: [], shadows: [], gaps: [], paddings: [], zIndexes: [], transitions: [],
    landmarks: {},
  };

  // Author-declared custom properties are the highest-signal source when present.
  for (const sheet of Array.from(document.styleSheets)) {
    let rules;
    try { rules = sheet.cssRules; } catch { continue; }   // cross-origin
    for (const rule of Array.from(rules || [])) {
      if (!rule.style) continue;
      for (const prop of Array.from(rule.style)) {
        if (prop.startsWith('--')) {
          out.cssVars[prop] = rule.style.getPropertyValue(prop).trim();
        }
      }
    }
  }

  const px = (v) => v && v !== '0px' && v !== 'normal' && v !== 'auto';
  const visible = (el, s) =>
    s.display !== 'none' && s.visibility !== 'hidden' &&
    el.getBoundingClientRect().width > 0;

  for (const el of Array.from(document.querySelectorAll('*')).slice(0, 4000)) {
    const s = getComputedStyle(el);
    if (!visible(el, s)) continue;
    const hasText = Array.from(el.childNodes).some(
      (n) => n.nodeType === 3 && n.textContent.trim().length > 0
    );

    if (hasText) {
      out.fontFamilies.push(s.fontFamily);
      out.fontSizes.push(s.fontSize);
      out.fontWeights.push(s.fontWeight);
      out.lineHeights.push(s.lineHeight);
      if (px(s.letterSpacing)) out.letterSpacings.push(s.letterSpacing);
      out.colors.push(s.color);
    }
    if (s.backgroundColor !== 'rgba(0, 0, 0, 0)') out.backgrounds.push(s.backgroundColor);
    if (px(s.borderTopWidth)) {
      out.borderWidths.push(s.borderTopWidth);
      out.borderColors.push(s.borderTopColor);
    }
    if (px(s.borderTopLeftRadius)) out.radii.push(s.borderTopLeftRadius);
    if (s.boxShadow !== 'none') out.shadows.push(s.boxShadow);
    if (px(s.gap)) out.gaps.push(s.gap);
    if (px(s.paddingTop)) out.paddings.push(s.paddingTop);
    if (px(s.paddingLeft)) out.paddings.push(s.paddingLeft);
    if (s.transitionDuration && s.transitionDuration !== '0s') {
      out.transitions.push(s.transitionDuration + ' ' + s.transitionTimingFunction);
    }
  }

  // Chrome dimensions get eyeballed wrong more often than anything else, and a
  // sidebar 8px off is immediately recognisable to anyone who uses the product.
  const measure = (sel) => {
    const el = document.querySelector(sel);
    if (!el) return null;
    const r = el.getBoundingClientRect();
    return { selector: sel, width: Math.round(r.width), height: Math.round(r.height) };
  };
  for (const sel of ['aside', 'nav', 'header', 'footer', '[role=navigation]', 'main',
                     '[class*=sidebar]', '[class*=Sidebar]', '[class*=topbar]']) {
    const m = measure(sel);
    if (m) out.landmarks[sel] = m;
  }

  // Font files actually fetched, so the reconstruction can load the same ones.
  out.fontFaces = Array.from(document.fonts).map((f) => ({
    family: f.family, weight: f.weight, style: f.style, status: f.status,
  }));

  out.images = Array.from(document.querySelectorAll('img, svg use, [style*="background-image"]'))
    .slice(0, 80)
    .map((el) => el.getAttribute('src') || el.getAttribute('href') ||
                 getComputedStyle(el).backgroundImage)
    .filter(Boolean);

  return out;
}
"""


def rank(values, top=14):
    return [{"value": v, "count": n} for v, n in collections.Counter(values).most_common(top)]


def rgb_to_hex(v):
    if not v.startswith("rgb"):
        return v
    nums = v[v.index("(") + 1: v.index(")")].replace("/", ",").split(",")
    try:
        parts = [float(x.strip().rstrip("%")) for x in nums if x.strip()]
    except ValueError:
        return v
    r, g, b = (int(round(x)) for x in parts[:3])
    hexs = f"#{r:02x}{g:02x}{b:02x}"
    if len(parts) > 3 and parts[3] < 1:
        return f"{hexs} (alpha {parts[3]:g})"
    return hexs


def merge(all_data):
    merged = collections.defaultdict(list)
    css_vars, landmarks, faces, images = {}, {}, [], []
    for d in all_data:
        for k, v in d.items():
            if k == "cssVars":
                css_vars.update(v)
            elif k == "landmarks":
                landmarks.update(v)
            elif k == "fontFaces":
                faces += v
            elif k == "images":
                images += v
            else:
                merged[k] += v
    return merged, css_vars, landmarks, faces, images


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="+")
    ap.add_argument("--out-dir", default="design-system")
    ap.add_argument("--width", type=int, default=1440)
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--color-scheme", default="light", choices=["light", "dark"])
    a = ap.parse_args()

    collected = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": a.width, "height": a.height},
                                  color_scheme=a.color_scheme)
        for url in a.urls:
            page = ctx.new_page()
            print(f"-> {url}")
            page.goto(url, wait_until="domcontentloaded")
            try:
                page.wait_for_load_state("networkidle", timeout=8000)
            except Exception:
                pass
            page.evaluate("() => document.fonts && document.fonts.ready")
            collected.append(page.evaluate(SCRAPE))
            page.close()
        browser.close()

    merged, css_vars, landmarks, faces, images = merge(collected)
    out = pathlib.Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    tokens = {
        "source_urls": a.urls,
        "viewport": {"width": a.width, "height": a.height},
        "color_scheme": a.color_scheme,
        "declared_css_variables": css_vars,
        "typography": {
            "families": rank(merged["fontFamilies"], 6),
            "sizes": rank(merged["fontSizes"]),
            "weights": rank(merged["fontWeights"], 8),
            "line_heights": rank(merged["lineHeights"], 10),
            "letter_spacings": rank(merged["letterSpacings"], 8),
            "loaded_font_faces": faces[:24],
        },
        "color": {
            "text": [{**c, "hex": rgb_to_hex(c["value"])} for c in rank(merged["colors"])],
            "backgrounds": [{**c, "hex": rgb_to_hex(c["value"])} for c in rank(merged["backgrounds"])],
            "borders": [{**c, "hex": rgb_to_hex(c["value"])} for c in rank(merged["borderColors"], 8)],
        },
        "shape": {
            "radii": rank(merged["radii"], 8),
            "border_widths": rank(merged["borderWidths"], 5),
        },
        "spacing": {"gaps": rank(merged["gaps"]), "paddings": rank(merged["paddings"])},
        "effects": {"shadows": rank(merged["shadows"], 8),
                    "transitions": rank(merged["transitions"], 8)},
        "layout_landmarks": landmarks,
        "asset_references": sorted(set(images))[:60],
    }
    (out / "tokens.json").write_text(json.dumps(tokens, indent=2))

    # Draft CSS: most-frequent value wins, which is right often enough to be a
    # useful starting point and wrong often enough that it needs a human pass.
    def first(seq, fallback):
        return seq[0]["value"] if seq else fallback

    lines = ["/* Draft tokens extracted from the running app.",
             "   Rename semantically and delete what the video does not use before",
             "   copying into video/src/tokens.css. */", ":root {"]
    for label, seq in [("text", tokens["color"]["text"]), ("surface", tokens["color"]["backgrounds"]),
                       ("border", tokens["color"]["borders"])]:
        for i, c in enumerate(seq[:4]):
            suffix = "" if i == 0 else f"-{i + 1}"
            lines.append(f"  --{label}{suffix}: {rgb_to_hex(c['value'])};   /* {c['count']} uses */")
    lines.append(f"  --font-sans: {first(tokens['typography']['families'], 'system-ui')};")
    for i, r in enumerate(tokens["shape"]["radii"][:3]):
        lines.append(f"  --radius{'' if i == 0 else f'-{i + 1}'}: {r['value']};")
    for i, sh in enumerate(tokens["effects"]["shadows"][:3]):
        lines.append(f"  --shadow-{i + 1}: {sh['value']};")
    lines += ["}", ""]
    (out / "tokens.css").write_text("\n".join(lines))

    print(f"\ntokens.json -> {out / 'tokens.json'}")
    print(f"tokens.css  -> {out / 'tokens.css'}  (draft: rename semantically, then prune)")
    if landmarks:
        print("\nmeasured chrome - match these exactly, they are the most noticeable errors:")
        for sel, m in landmarks.items():
            print(f"  {sel:<28} {m['width']}x{m['height']}")
    if not css_vars:
        print("\nno CSS custom properties found - the app likely themes via a build step "
              "(Tailwind, CSS modules). Cross-check the frequency ranking against the config file.")


if __name__ == "__main__":
    main()
