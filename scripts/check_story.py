#!/usr/bin/env python3
"""Validate a Devanagari multi-character story script JSON for mc-animation-sleto.

Checks:
  - valid speaker names (optionally checked against voices.json)
  - valid scene numbering (ascending, starts at 1)
  - Devanagari text coverage (warns if written in Romanized Hinglish instead of Devanagari)
  - emotion tags present and known
  - estimated natural storytelling runtime (2.5 words/sec)

Made by sleto (mc-animation-sleto).

Usage:
  python scripts/check_story.py story.json [--voices voice/voices.json]
"""
import argparse
import json
import sys
from pathlib import Path

KNOWN_EMOTIONS = {"neutral", "calm", "excited", "shocked", "sad", "angry", "suspense", "funny", "scared", "curious"}


def dev_ratio(text: str) -> float:
    letters = [c for c in text if c.isalpha() or ("\u0900" <= c <= "\u097f")]
    if not letters:
        return 0.0
    dev = sum(1 for c in letters if "\u0900" <= c <= "\u097f")
    return dev / len(letters)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--voices", default="")
    args = ap.parse_args()

    raw = json.loads(Path(args.story).read_text(encoding="utf-8"))
    lines = raw["lines"] if isinstance(raw, dict) else raw
    known_speakers = set()
    if args.voices and Path(args.voices).exists():
        known_speakers = set(json.loads(Path(args.voices).read_text(encoding="utf-8")).get("characters", {}).keys())

    fails, warns = [], []
    total_words = 0
    total_pause = 0.0
    scenes = set()
    prev_scene = 0

    for i, ln in enumerate(lines, start=1):
        sc = int(ln.get("scene", 0))
        sp = ln.get("speaker", "").strip()
        em = ln.get("emotion", "neutral").strip().lower()
        tx = ln.get("text", "").strip()
        if sc < 1:
            fails.append(f"Line {i}: missing/invalid scene number")
        if sc < prev_scene:
            warns.append(f"Line {i}: scene {sc} appears after scene {prev_scene}")
        prev_scene = max(prev_scene, sc)
        scenes.add(sc)
        if not sp:
            fails.append(f"Line {i}: missing speaker")
        elif known_speakers and sp not in known_speakers:
            fails.append(f"Line {i}: speaker '{sp}' not found in {args.voices}")
        if em not in KNOWN_EMOTIONS:
            warns.append(f"Line {i}: uncommon emotion '{em}'")
        if not tx:
            fails.append(f"Line {i}: empty text")
        else:
            r = dev_ratio(tx)
            if r < 0.55:
                warns.append(f"Line {i} ({sp}): low Devanagari ratio ({r:.0%}) — TTS works best in pure Devanagari")
            total_words += len(tx.split())
        total_pause += float(ln.get("pause_after", 0.28))

    est_sec = total_words / 2.55 + total_pause + max(0, len(scenes) - 1) * 0.8
    print(f"Story check: {len(lines)} lines, {len(scenes)} scene(s), {total_words} words, est. ~{est_sec:.1f}s")
    for w in warns:
        print(f"  WARN: {w}")
    for f in fails:
        print(f"  FAIL: {f}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
