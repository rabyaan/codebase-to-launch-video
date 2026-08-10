#!/usr/bin/env python3
"""Produce the delivery variants from a rendered master.

Reframing beats reformatting. A 9:16 cut derived mechanically from a 16:9 master
either crops away the interface or shrinks it until the UI text is unreadable on a
phone - which defeats the purpose of a product demo. So the honest path is to
render a purpose-composed vertical composition, and use `--vertical` here only for
throwaway cuts or when a separate composition genuinely isn't warranted. The
script says so when you use it.

What it is unambiguously good for: encoding, loops, posters, caption burn-in,
audio muxing and web optimisation.

Usage
-----
    python encode_variants.py exports/launch-16x9.mp4 --all --out-dir exports
    python encode_variants.py exports/launch-16x9.mp4 --poster 4.5 --out-dir exports
    python encode_variants.py video/master.mp4 --loop --out exports/hero-loop.webm
    python encode_variants.py master.mp4 --audio mix.wav --subs captions.srt --out final.mp4
"""

import argparse
import json
import pathlib
import shutil
import subprocess
import sys

H264 = ["-c:v", "libx264", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]


def ff(args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *[str(x) for x in args]], check=True)


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "quiet", "-print_format", "json",
                          "-show_format", "-show_streams", str(path)],
                         capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    return {"w": int(v["width"]), "h": int(v["height"]),
            "dur": float(d["format"].get("duration", 0)),
            "fps": eval(v.get("r_frame_rate", "30/1")),
            "has_audio": any(s["codec_type"] == "audio" for s in d["streams"])}


def derived_path(out_dir, name):
    """Derived cuts get a distinct filename.

    A padded crop of a 16:9 master and a separately composed vertical render are not
    interchangeable, and writing both to launch-vertical-9x16.mp4 means the stopgap
    silently destroys the good one. Whoever renders both wants to compare them, not
    lose one.
    """
    return pathlib.Path(out_dir) / name


def reframe(src, out, tw, th, mode, crf):
    """mode: crop (fill, loses edges) | pad (letterbox on brand colour) | blur (blurred fill)."""
    if mode == "crop":
        vf = f"scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th}"
    elif mode == "blur":
        vf = (f"split[a][b];[a]scale={tw}:{th}:force_original_aspect_ratio=increase,"
              f"crop={tw}:{th},gblur=sigma=40[bg];"
              f"[b]scale={tw}:-2:force_original_aspect_ratio=decrease[fg];"
              f"[bg][fg]overlay=(W-w)/2:(H-h)/2")
    else:
        vf = (f"scale={tw}:{th}:force_original_aspect_ratio=decrease,"
              f"pad={tw}:{th}:(ow-iw)/2:(oh-ih)/2:color=black")
    ff(["-i", src, "-vf", vf, *H264, "-crf", crf, "-c:a", "copy", out])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("master")
    ap.add_argument("--out-dir", default="exports")
    ap.add_argument("--out", help="explicit single output path")
    ap.add_argument("--all", action="store_true", help="vertical + square + loop + gif + poster")
    ap.add_argument("--vertical", nargs="?", const="pad", choices=["crop", "pad", "blur"])
    ap.add_argument("--square", nargs="?", const="pad", choices=["crop", "pad", "blur"])
    ap.add_argument("--loop", action="store_true", help="silent looping webm for a site hero")
    ap.add_argument("--gif", action="store_true")
    ap.add_argument("--gif-width", type=int, default=800)
    ap.add_argument("--poster", type=float, metavar="SECONDS")
    ap.add_argument("--subs", help="burn in an .srt/.vtt")
    ap.add_argument("--audio", help="mux this audio track")
    ap.add_argument("--trim", nargs=2, type=float, metavar=("START", "END"))
    ap.add_argument("--crf", default="18")
    a = ap.parse_args()

    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            sys.exit(f"{tool} not found on PATH")

    src = pathlib.Path(a.master)
    if not src.exists():
        sys.exit(f"master not found: {src}")
    info = probe(src)
    out_dir = pathlib.Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = src.stem
    made = []
    print(f"master: {info['w']}x{info['h']}  {info['dur']:.2f}s  {info['fps']:.0f}fps"
          f"{'  +audio' if info['has_audio'] else ''}")

    if a.trim:
        o = pathlib.Path(a.out or out_dir / f"{stem}-trim.mp4")
        ff(["-ss", a.trim[0], "-to", a.trim[1], "-i", src, *H264, "-crf", a.crf, o])
        made.append(o)
        src, info = o, probe(o)

    if a.audio:
        o = pathlib.Path(a.out or out_dir / f"{stem}-audio.mp4")
        ff(["-i", src, "-i", a.audio, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-shortest", "-map", "0:v:0", "-map", "1:a:0", o])
        made.append(o)
        src = o

    if a.subs:
        o = pathlib.Path(a.out or out_dir / f"{stem}-captioned.mp4")
        style = "FontSize=22,Outline=2,Shadow=0,MarginV=64"
        ff(["-i", src, "-vf", f"subtitles={a.subs}:force_style='{style}'",
            *H264, "-crf", a.crf, "-c:a", "copy", o])
        made.append(o)

    if a.vertical or a.all:
        mode = a.vertical or "pad"
        print(f"\n! deriving 9:16 by '{mode}' from a 16:9 master.")
        print("  A separately composed vertical render - larger UI, reframed camera paths,")
        print("  repositioned captions - will read far better on a phone. Treat this as a stopgap.")
        target = derived_path(out_dir, "launch-vertical-9x16-derived.mp4")
        if (out_dir / "launch-vertical-9x16.mp4").exists():
            print("  a composed launch-vertical-9x16.mp4 already exists and is left alone;")
            print(f"  writing to {target.name} so you can compare them.")
        made.append(reframe(src, target, 1080, 1920, mode, a.crf))

    if a.square or a.all:
        target = derived_path(out_dir, "launch-square-1x1-derived.mp4")
        if (out_dir / "launch-square-1x1.mp4").exists():
            print(f"  composed launch-square-1x1.mp4 left alone; writing {target.name}.")
        made.append(reframe(src, target, 1080, 1080, a.square or "pad", a.crf))

    if a.loop or a.all:
        o = pathlib.Path(a.out if (a.out and a.loop and not a.all) else out_dir / "hero-loop.webm")
        ff(["-i", src, "-an", "-c:v", "libvpx-vp9", "-crf", "32", "-b:v", "0",
            "-row-mt", "1", "-pix_fmt", "yuv420p", o])
        made.append(o)
        print("  loop: check the last frame matches the first, or the seam will read as a jump.")

    if a.gif or a.all:
        o = out_dir / f"{stem}.gif"
        pal = out_dir / ".palette.png"
        vf = f"fps=15,scale={a.gif_width}:-1:flags=lanczos"
        ff(["-i", src, "-vf", f"{vf},palettegen=stats_mode=diff", pal])
        ff(["-i", src, "-i", pal, "-lavfi", f"{vf}[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=3", o])
        pal.unlink(missing_ok=True)
        made.append(o)

    if a.poster is not None or a.all:
        t = a.poster if a.poster is not None else round(info["dur"] * 0.6, 2)
        o = out_dir / "poster.png"
        ff(["-ss", t, "-i", src, "-frames:v", "1", o])
        made.append(o)
        print(f"  poster taken at {t}s - swap this for a frame that shows real product value.")

    print("\nwrote:")
    for m in made:
        print(f"  {m}  ({pathlib.Path(m).stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
