#!/usr/bin/env python3
"""Devanagari multi-character voice cloning runner for mc-animation-sleto.

Works with:
  1. VoiceStudio local HTTP API (default: http://127.0.0.1:7860/api/tts)
  2. Any custom local CLI TTS engine via "cli_template" in voices.json
     Placeholders: {text}, {speaker_wav}, {emotion}, {language}, {out}
  3. --dry-run mode to export per-character Devanagari prompt sheets if the user
     wants to generate WAVs manually inside VoiceStudio GUI and drop them into lines/.

Made by sleto (mc-animation-sleto).

Usage:
  python voice/voice_studio_tts.py --script story.json --voices voice/voices.json --out audio_build/
  python voice/voice_studio_tts.py --script story.json --voices voice/voices.json --out audio_build/ --dry-run
"""
import argparse
import base64
import json
import shlex
import subprocess
import urllib.request
from pathlib import Path


def has_devanagari(text: str) -> bool:
    return any("\u0900" <= ch <= "\u097f" for ch in text)


def pick_sample(char_cfg: dict, emotion: str, voices_dir: Path) -> Path:
    ems = char_cfg.get("emotions") or {}
    rel = ems.get(emotion) or char_cfg.get("default_sample")
    if not rel:
        raise SystemExit(f"No voice sample configured for emotion '{emotion}'.")
    p = Path(rel)
    return p if p.is_absolute() else (voices_dir / p).resolve()


def call_voicestudio_api(url: str, text: str, sample_wav: Path, emotion: str, language: str, out_wav: Path):
    if not sample_wav.exists():
        raise FileNotFoundError(f"Reference voice sample missing: {sample_wav}")
    payload = json.dumps({
        "text": text,
        "language": language,
        "emotion": emotion,
        "reference_audio_path": str(sample_wav),
        "reference_audio_base64": base64.b64encode(sample_wav.read_bytes()).decode("ascii"),
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        ctype = resp.headers.get("Content-Type", "")
        data = resp.read()
        if "application/json" in ctype:
            obj = json.loads(data.decode("utf-8"))
            if "audio_base64" in obj:
                out_wav.write_bytes(base64.b64decode(obj["audio_base64"]))
            elif "audio_path" in obj and Path(obj["audio_path"]).exists():
                out_wav.write_bytes(Path(obj["audio_path"]).read_bytes())
            else:
                raise RuntimeError(f"Unexpected JSON response from VoiceStudio API: {obj}")
        else:
            out_wav.write_bytes(data)


def call_cli(template: str, text: str, sample_wav: Path, emotion: str, language: str, out_wav: Path):
    cmd_str = template.format(
        text=text,
        speaker_wav=str(sample_wav),
        emotion=emotion,
        language=language,
        out=str(out_wav),
    )
    subprocess.run(shlex.split(cmd_str, posix=(Path.cwd().anchor == "/")), check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True, help="JSON list of dialogue lines (Devanagari)")
    ap.add_argument("--voices", required=True, help="voices.json registry")
    ap.add_argument("--out", required=True, help="Output folder (creates lines/ and manifest.json)")
    ap.add_argument("--dry-run", action="store_true", help="Only write prompt sheets without calling TTS")
    ap.add_argument("--force", action="store_true", help="Re-generate WAVs even if they already exist")
    args = ap.parse_args()

    story_path = Path(args.script).resolve()
    voices_path = Path(args.voices).resolve()
    out_dir = Path(args.out).resolve()
    lines_dir = out_dir / "lines"
    lines_dir.mkdir(parents=True, exist_ok=True)

    story = json.loads(story_path.read_text(encoding="utf-8"))
    lines = story["lines"] if isinstance(story, dict) else story
    vcfg = json.loads(voices_path.read_text(encoding="utf-8"))
    backend = vcfg.get("backend", "voicestudio_api")
    language = vcfg.get("language", "hi")
    chars = vcfg.get("characters", {})

    manifest = []
    prompt_lines = []

    for idx, line in enumerate(lines, start=1):
        speaker = line["speaker"]
        emotion = line.get("emotion", "neutral")
        text = line["text"].strip()
        scene = int(line.get("scene", 1))
        pause_after = float(line.get("pause_after", 0.28))
        wav_name = f"{idx:03d}_s{scene:02d}_{speaker.lower()}_{emotion}.wav"
        wav_path = lines_dir / wav_name

        if not has_devanagari(text):
            print(f"[WARN] Line {idx} ({speaker}) does not contain Devanagari script: {text[:40]}")

        if speaker not in chars:
            raise SystemExit(f"Speaker '{speaker}' on line {idx} is missing from {voices_path}")
        sample_wav = pick_sample(chars[speaker], emotion, voices_path.parent)

        prompt_lines.append(
            f"[{idx:03d}] Scene {scene} | {speaker} ({emotion}) | sample={sample_wav.name} | file={wav_name}\n    {text}\n"
        )

        if not args.dry_run and (args.force or not wav_path.exists()):
            print(f"TTS [{idx:03d}/{len(lines)}] {speaker} ({emotion}) -> {wav_name}")
            if backend == "voicestudio_api":
                call_voicestudio_api(vcfg["voicestudio_url"], text, sample_wav, emotion, language, wav_path)
            elif backend == "custom_cli":
                call_cli(vcfg["cli_template"], text, sample_wav, emotion, language, wav_path)
            elif backend == "manual_dir":
                print(f"  [MANUAL] Place WAV at {wav_path}")
            else:
                raise SystemExit(f"Unknown backend '{backend}' in {voices_path}")

        manifest.append({
            "index": idx,
            "scene": scene,
            "speaker": speaker,
            "emotion": emotion,
            "text": text,
            "wav": str(wav_path),
            "pause_after": pause_after,
            "sfx": line.get("sfx", []),
            "bgm": line.get("bgm"),
        })

    (out_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "voicestudio_prompts.txt").write_text("\n".join(prompt_lines), encoding="utf-8")
    print(f"Saved manifest ({len(manifest)} lines) -> {out_dir / 'manifest.json'}")
    print(f"Saved prompt sheet -> {out_dir / 'voicestudio_prompts.txt'}")


if __name__ == "__main__":
    main()
