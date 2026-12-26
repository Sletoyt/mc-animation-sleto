# VoiceStudio & Devanagari Voice Cloning Guide

This folder handles **multi-character Devanagari Hindi voice cloning** with emotions, SFX, and copyright-free BGM auto-ducking.

## Option 1: VoiceStudio (Local Open-Source App)
1. Install [VoiceStudio](https://github.com/debpalash/VoiceStudio) (`https://voicestudio.sh`) on your PC (GPU strongly recommended for fast generation).
2. Download a Hindi/Devanagari-capable multilingual voice cloning model inside VoiceStudio.
3. Put clean 10–30 second WAV samples of your characters into `voice/samples/`:
   - `main_neutral.wav` (your main character / user skin voice)
   - `main_excited.wav`, `main_shocked.wav`, `main_sad.wav` *(optional emotion refs)*
   - `dost_neutral.wav` (side character voices)
4. Copy `voices.example.json` to `voices.json` and update paths + `voicestudio_url` (or `cli_template` if you invoke a Python CLI script).

## Option 2: Manual VoiceStudio GUI Workflow
If your VoiceStudio build doesn't expose a local HTTP API yet:
1. Run `python voice/voice_studio_tts.py --script story.json --voices voice/voices.json --out audio_build/ --dry-run`
2. Open `audio_build/voicestudio_prompts.txt` — it lists exact Devanagari lines, speaker name, emotion, reference sample, and target WAV filename.
3. Generate each clip in VoiceStudio GUI and save into `audio_build/lines/`.
4. Run `python voice/mix_audio.py --manifest audio_build/manifest.json --out audio_build/mix/ --bgm assets/bgm/story.mp3 --sfx-dir assets/sfx`

## Golden Rule: Devanagari Only for TTS
Because **mc-animation-sleto** outputs videos **without captions**, always write spoken TTS text in **pure Devanagari Hindi** (not Romanized Hinglish). Matras, halants, punctuation (`।`, `?`, `!`, `...`) dramatically improve pronunciation and emotion.
