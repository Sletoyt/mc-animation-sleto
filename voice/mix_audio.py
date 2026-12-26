#!/usr/bin/env python3
"""Mix multi-character voice lines + emotion polish + SFX + copyright-free BGM (auto-ducking).

Produces:
  - <out>/full_mix.wav              (Gate 1: play this to the user BEFORE animating!)
  - <out>/scenes/scene_XX_mix.wav   (Scene-by-scene audio tracks for edit.py)
  - <out>/timeline.json             (Exact start/end timestamps of every dialogue line)

Made by sleto (mc-animation-sleto).

Usage:
  python voice/mix_audio.py --manifest audio_build/manifest.json --out audio_build/mix/ [--bgm assets/bgm/story.mp3] [--sfx-dir assets/sfx] [--bgm-db -18]
"""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

# Subtle emotion dynamics applied via FFmpeg (keeps cloned voice natural)
EMOTION_FILTERS = {
    "excited":  "atempo=1.05,equalizer=f=3000:t=q:w=1:g=2",
    "shocked":  "atempo=1.06,equalizer=f=3500:t=q:w=1:g=2.5",
    "angry":    "atempo=1.04,equalizer=f=250:t=q:w=1:g=2",
    "sad":      "atempo=0.93,lowpass=f=7000",
    "suspense": "atempo=0.94,equalizer=f=180:t=q:w=1:g=2",
    "calm":     "atempo=0.97",
    "scared":   "atempo=1.07",
}


def run(cmd):
    subprocess.run(cmd, check=True)


def probe_dur(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        text=True,
    ).strip()
    return float(out)


def make_silence(path: Path, seconds: float):
    run([
        "ffmpeg", "-v", "error", "-y",
        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
        "-t", f"{max(0.01, seconds):.3f}",
        "-c:a", "pcm_s16le", str(path),
    ])


def polish_line(src: Path, dst: Path, emotion: str):
    af = EMOTION_FILTERS.get(emotion.lower(), "anull")
    chain = f"highpass=f=70,{af},aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", chain, str(dst)])


def mix_track(dialogue_wav: Path, out_wav: Path, bgm: Path | None, bgm_db: float, sfx_events: list):
    total = probe_dur(dialogue_wav)
    ins = ["-i", str(dialogue_wav)]
    fc = []
    # Voice bus
    fc.append("[0:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,asplit=2[vox][vox_sc]")
    mix_inputs = ["[vox]"]
    idx = 1

    # Copyright-free BGM with automatic sidechain ducking under dialogue
    if bgm and bgm.exists():
        ins += ["-stream_loop", "-1", "-i", str(bgm)]
        fc.append(
            f"[{idx}:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,"
            f"aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"volume={bgm_db}dB,afade=t=in:st=0:d=1.2,afade=t=out:st={max(0, total - 1.5):.3f}:d=1.5[bgm_raw]"
        )
        fc.append("[bgm_raw][vox_sc]sidechaincompress=threshold=0.03:ratio=4:attack=80:release=350[bgm_duck]")
        mix_inputs.append("[bgm_duck]")
        idx += 1
    else:
        fc.append("[vox_sc]anullsink")

    # SFX cues positioned at exact milliseconds
    for k, ev in enumerate(sfx_events):
        sf = Path(ev["file"])
        if not sf.exists():
            print(f"[WARN] Missing SFX file: {sf}")
            continue
        delay_ms = max(0, int(round(ev["at"] * 1000)))
        vol = float(ev.get("vol", 0.7))
        ins += ["-i", str(sf)]
        fc.append(
            f"[{idx}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"volume={vol:.2f},adelay={delay_ms}|{delay_ms}[sfx{k}]"
        )
        mix_inputs.append(f"[sfx{k}]")
        idx += 1

    if len(mix_inputs) == 1:
        fc.append("[vox]loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
    else:
        fc.append(f"{''.join(mix_inputs)}amix=inputs={len(mix_inputs)}:duration=first:normalize=0[m]")
        fc.append("[m]loudnorm=I=-14:TP=-1.5:LRA=11[aout]")

    run([
        "ffmpeg", "-v", "error", "-y", *ins,
        "-filter_complex", ";".join(fc),
        "-map", "[aout]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
        str(out_wav),
    ])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--bgm", default="", help="Optional copyright-free background music path")
    ap.add_argument("--sfx-dir", default="", help="Folder containing SFX files")
    ap.add_argument("--bgm-db", type=float, default=-18.0)
    ap.add_argument("--scene-gap", type=float, default=0.8, help="Extra pause between scenes (seconds)")
    args = ap.parse_args()

    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    out_dir = Path(args.out).resolve()
    scenes_dir = out_dir / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    bgm_path = Path(args.bgm).resolve() if args.bgm else None
    sfx_dir = Path(args.sfx_dir).resolve() if args.sfx_dir else None

    for item in manifest:
        if not Path(item["wav"]).exists():
            raise SystemExit(f"Missing dialogue WAV: {item['wav']} (generate it with voice_studio_tts.py first)")

    timeline = []
    full_sfx = []
    scene_groups = {}

    with tempfile.TemporaryDirectory() as tmp:
        tmp_p = Path(tmp)
        full_parts = []
        cursor = 0.0
        prev_scene = None

        for item in manifest:
            sc = int(item.get("scene", 1))
            if prev_scene is not None and sc != prev_scene and args.scene_gap > 0:
                gap_w = tmp_p / f"sgap_{prev_scene}_{sc}.wav"
                make_silence(gap_w, args.scene_gap)
                full_parts.append(gap_w)
                cursor += args.scene_gap
            prev_scene = sc

            polished = tmp_p / f"p_{item['index']:03d}.wav"
            polish_line(Path(item["wav"]), polished, item.get("emotion", "neutral"))
            d = probe_dur(polished)

            pause = float(item.get("pause_after", 0.28))
            sil = tmp_p / f"sil_{item['index']:03d}.wav"
            make_silence(sil, pause)

            full_parts.extend([polished, sil])
            sg = scene_groups.setdefault(sc, {"parts": [], "cursor": 0.0, "sfx": []})
            sc_start = sg["cursor"]
            sg["parts"].extend([polished, sil])
            sg["cursor"] += d + pause

            # Collect SFX cues attached to this line
            for sfx_cue in item.get("sfx") or []:
                if isinstance(sfx_cue, str):
                    name, offset, vol = sfx_cue, 0.0, 0.7
                else:
                    name = sfx_cue["name"]
                    offset = float(sfx_cue.get("offset", 0.0))
                    vol = float(sfx_cue.get("vol", 0.7))
                sf = Path(name) if Path(name).is_absolute() else ((sfx_dir / name) if sfx_dir else Path(name))
                full_sfx.append({"file": str(sf), "at": cursor + offset, "vol": vol})
                sg["sfx"].append({"file": str(sf), "at": sc_start + offset, "vol": vol})

            timeline.append({
                "index": item["index"],
                "scene": sc,
                "speaker": item["speaker"],
                "emotion": item.get("emotion", "neutral"),
                "text": item["text"],
                "t0": round(cursor, 3),
                "t1": round(cursor + d, 3),
                "scene_t0": round(sc_start, 3),
                "scene_t1": round(sc_start + d, 3),
            })
            cursor += d + pause

        # Concatenate full dialogue
        full_list = tmp_p / "full_concat.txt"
        full_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in full_parts), encoding="utf-8")
        full_vox = tmp_p / "full_vox.wav"
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(full_list), "-c", "copy", str(full_vox)])
        full_mix = out_dir / "full_mix.wav"
        mix_track(full_vox, full_mix, bgm_path, args.bgm_db, full_sfx)

        # Render per-scene audio tracks
        for sc, sg in sorted(scene_groups.items()):
            sc_list = tmp_p / f"s{sc}_concat.txt"
            sc_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in sg["parts"]), encoding="utf-8")
            sc_vox = tmp_p / f"s{sc}_vox.wav"
            run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(sc_list), "-c", "copy", str(sc_vox)])
            sc_mix = scenes_dir / f"scene_{sc:02d}_mix.wav"
            mix_track(sc_vox, sc_mix, bgm_path, args.bgm_db, sg["sfx"])

    (out_dir / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Full mixed audio ready (Gate 1 review): {full_mix} ({cursor:.1f}s)")
    print(f"Per-scene tracks written to: {scenes_dir}")
    print(f"Timeline written to: {out_dir / 'timeline.json'}")


if __name__ == "__main__":
    main()
