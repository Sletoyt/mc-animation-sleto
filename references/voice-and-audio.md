# Phase 2: VoiceStudio Cloning, Audio Mix & Gate 1

## 1. Voice Cloning Setup
- Copy `voice/voices.example.json` → `voice/voices.json`.
- Map every character (`NARRATOR`, `MAIN`, `DOST`, etc.) to their clean 10–30 s reference WAV sample in `voice/samples/`.
- Adding **emotion reference WAVs** (e.g., `main_excited.wav`, `main_shocked.wav`, `main_sad.wav`) gives much stronger emotions than pitch/speed filters alone.

## 2. Generate All Character Dialogue Lines
```bash
python voice/voice_studio_tts.py --script story.json --voices voice/voices.json --out audio_build/
```
If VoiceStudio is running in GUI-only mode without an HTTP API, run with `--dry-run`, open `audio_build/voicestudio_prompts.txt`, generate each line into `audio_build/lines/`, then continue.

## 3. Mix Dialogue + SFX + Copyright-Free BGM
```bash
python voice/mix_audio.py \
  --manifest audio_build/manifest.json \
  --out audio_build/mix/ \
  --bgm assets/bgm/story.mp3 \
  --sfx-dir assets/sfx \
  --bgm-db -18 \
  --scene-gap 0.8
```
What `mix_audio.py` does automatically:
- Applies gentle emotion EQ/tempo polish per line
- Places SFX cues at exact script timestamps
- Loops copyright-free BGM and **auto-ducks** it under speech (`sidechaincompress`)
- Loudness-normalizes to YouTube standard **-14 LUFS**
- Exports `full_mix.wav` + per-scene tracks (`scenes/scene_01_mix.wav`, ...) + `timeline.json`

## Gate 1 (Mandatory Approval)
Present `audio_build/mix/full_mix.wav` to the user. **Never start Scene 1 animation until the user approves the audio.**
