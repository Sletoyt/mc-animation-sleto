#!/usr/bin/env python3
"""Stitch approved 16:9 scene MP4s into one final movie MP4 with optional crossfades and YouTube chapters.

Made by sleto (mc-animation-sleto).

Usage:
  python stitch_movie.py movie_manifest.json
  python stitch_movie.py --scenes scene1.mp4 scene2.mp4 --out final_movie.mp4 [--fade 0.5]

movie_manifest.json:
{
  "out": "final_movie.mp4",
  "fade": 0.4,
  "scenes": [
    {"file": "scene1/scene1.mp4", "title": "Intro - Jungle Ka Raaz"},
    {"file": "scene2/scene2.mp4", "title": "Pehla Encounter"}
  ]
}
"""
import argparse
import json
import subprocess
from pathlib import Path


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        text=True,
    ).strip()
    return float(out)


def fmt_ts(sec: float) -> str:
    s = max(0, int(round(sec)))
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def stitch(scenes, out_path: Path, fade: float = 0.0):
    if not scenes:
        raise SystemExit("No scenes provided.")
    files = [Path(s["file"]).resolve() for s in scenes]
    for f in files:
        if not f.exists():
            raise SystemExit(f"Missing scene file: {f}")

    durs = [probe_duration(f) for f in files]
    chapters = []
    cur = 0.0
    for i, (s, d) in enumerate(zip(scenes, durs)):
        chapters.append(f"{fmt_ts(cur)} {s.get('title') or f'Scene {i + 1}'}")
        cur += d - (fade if i < len(files) - 1 and fade > 0 else 0.0)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    if len(files) == 1 or fade <= 0.01:
        # Clean lossless-safe re-encode with uniform 1920x1080 30fps & -14 LUFS loudness
        ins = []
        fc = []
        for i, f in enumerate(files):
            ins += ["-i", str(f)]
            fc.append(f"[{i}:v]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30,setsar=1[v{i}]")
            fc.append(f"[{i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[a{i}]")
        cat_in = "".join(f"[v{i}][a{i}]" for i in range(len(files)))
        fc.append(f"{cat_in}concat=n={len(files)}:v=1:a=1[vo][ao]")
        fc.append("[ao]loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
        cmd = [
            "ffmpeg", "-v", "error", "-y", *ins,
            "-filter_complex", ";".join(fc),
            "-map", "[vo]", "-map", "[aout]",
            "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            str(out_path),
        ]
    else:
        ins = []
        fc = []
        for i, f in enumerate(files):
            ins += ["-i", str(f)]
            fc.append(f"[{i}:v]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30,setsar=1,settb=AVTB[v{i}]")
            fc.append(f"[{i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[a{i}]")
        vlast, alast = "v0", "a0"
        offset = durs[0] - fade
        for i in range(1, len(files)):
            vn, an = f"vx{i}", f"ax{i}"
            fc.append(f"[{vlast}][v{i}]xfade=transition=fade:duration={fade:.3f}:offset={max(0.0, offset):.3f}[{vn}]")
            fc.append(f"[{alast}][a{i}]acrossfade=d={fade:.3f}:c1=tri:c2=tri[{an}]")
            vlast, alast = vn, an
            offset += durs[i] - fade
        fc.append(f"[{alast}]loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
        cmd = [
            "ffmpeg", "-v", "error", "-y", *ins,
            "-filter_complex", ";".join(fc),
            "-map", f"[{vlast}]", "-map", "[aout]",
            "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            str(out_path),
        ]

    subprocess.run(cmd, check=True)
    chap_path = out_path.with_name(out_path.stem + "_chapters.txt")
    chap_path.write_text("\n".join(chapters) + "\n", encoding="utf-8")
    print(f"Stitched movie: {out_path} ({cur:.1f}s)")
    print(f"Chapters saved: {chap_path}")
    print("\n".join(chapters))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest", nargs="?", help="JSON manifest file")
    ap.add_argument("--scenes", nargs="+", help="List of MP4 scene files")
    ap.add_argument("--out", default="final_movie.mp4")
    ap.add_argument("--fade", type=float, default=0.0)
    args = ap.parse_args()

    if args.manifest:
        mp = Path(args.manifest).resolve()
        cfg = json.loads(mp.read_text(encoding="utf-8"))
        base = mp.parent
        scenes = [{**s, "file": str((base / s["file"]).resolve()) if not Path(s["file"]).is_absolute() else s["file"]} for s in cfg["scenes"]]
        out_path = (base / cfg.get("out", "final_movie.mp4")).resolve()
        stitch(scenes, out_path, float(cfg.get("fade", args.fade)))
    elif args.scenes:
        scenes = [{"file": p, "title": Path(p).stem} for p in args.scenes]
        stitch(scenes, Path(args.out).resolve(), args.fade)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
