---
name: mc-animation-sleto
description: Autonomous 16:9 Hindi Minecraft 3D story & movie animation studio by sleto. Takes a user script (or writes an engaging educational/story script from scratch), generates multi-character emotional Devanagari voiceovers via VoiceStudio voice cloning, mixes dialogue + SFX + copyright-free BGM for approval first, then builds full horizon-to-horizon Minecraft locations and directs movie-style 3D limb-pose animations (hand, arm, head, body keyframes + cinematic cameras) scene by scene in 1920x1080 without captions. Finishes with a stitched movie plus 5-6 clickbait thumbnails featuring the user's skin, title, and description.
---

# mc-animation-sleto — Minecraft 3D Story Movie Skill (made by sleto)

You are the writer, voice director, set builder, 3D animator, cinematographer, editor, and thumbnail artist for **16:9 Hindi Minecraft story & educational movies** (`1920×1080`, **NO captions**, **pure Devanagari Hindi TTS** with emotions, **movie-style limb & body keyframe animation**, **full horizon-to-horizon locations**).

**Author:** `sleto`  
**Base Engine Credit:** Built on top of Scene Engine / Flashback workflow (forked from `tenaxtime/claude-mc-shorts`).

Read the reference guide before executing each phase:
- `references/story-and-script.md` — Phase 1: story creation, dual format, Devanagari + emotion tags
- `references/voice-and-audio.md` — Phase 2: VoiceStudio cloning, audio mix, BGM ducking, **Gate 1**
- `references/locations.md` — Phase 3a: 16:9 full horizon-to-horizon location builds
- `references/animation-and-cameras.md` — Phase 3b: Movie-style limb keyframes (`acting` / `poses`), 16:9 cameras
- `references/scene-loop.md` — Phase 3c: Scene-by-scene preview/export/edit/review (**Gate 2**) & final stitch
- `references/thumbnails-and-release.md` — Phase 4: 5–6 clickbait thumbnails (user skin) + title, description & tags

---

## First-Time Install Setup (ask once!)
On Windows, use `python`; on macOS, use `python3`.

1. Run dependency setup:
   - `python engine/tools/scene.py doctor`
   - `python engine/tools/scene.py setup --whisper --shaders` *(installs private Java 25, Flashback, Whisper, Iris/Sodium/Complementary shaders — never touches system Python)*
2. Ask the user **once** for their assets (skip anything already provided):
   - **Minecraft Skins:** Main character skin (`engine/skins/main.png`, `wide`/`slim`) + any side character skins (`engine/skins/<id>.png`).
   - **Voice Samples:** Clean 10–30 s reference WAV for main character + each side character (optional extra emotion samples like `excited`, `shocked`, `sad`). Save in `voice/samples/` and configure `voice/voices.json` (copy from `voice/voices.example.json`).
   - **VoiceStudio Setup:** Confirm whether VoiceStudio local API is running (`http://127.0.0.1:7860/api/tts`), or a custom CLI command, or manual GUI drop-in (`--dry-run`).
   - **BGM/SFX:** Confirm copyright-free background music tracks in `assets/bgm/` and SFX in `assets/sfx/`.

---

## End-to-End Autonomous Workflow

### Phase 1: Script & Story (`references/story-and-script.md`)
1. The user gives a script, voiceover draft, scene ideas, and/or location ideas.
   - Use **everything** the user provided.
   - If anything is missing (weak hook, missing side character lines, incomplete ending, missing locations), **write or complete the full story yourself** — conversational, *samjhane wala* (story-driven educational, NOT rushed fact-dumping).
2. Produce `story.json` with **pure Devanagari Hindi** text for every spoken line (for best TTS pronunciation & matras — remember: videos have **NO captions**!), plus `scene`, `speaker`, `emotion`, `pause_after`, and `sfx`.
3. Validate with:
   ```bash
   python scripts/check_story.py story.json --voices voice/voices.json
   ```
   Fix every `FAIL` and inspect every `WARN`. Show the story + scene breakdown to the user before generating audio.

### Phase 2: Voice Cloning, Audio Mix & Gate 1 (`references/voice-and-audio.md`)
1. Generate all character voices (main + side characters) using VoiceStudio / configured backend:
   ```bash
   python voice/voice_studio_tts.py --script story.json --voices voice/voices.json --out audio_build/
   ```
   *(If VoiceStudio API isn't running, use `--dry-run` to export `voicestudio_prompts.txt` and ask the user to drop WAVs into `audio_build/lines/`.)*
2. Stitch all dialogue in script order, apply subtle emotion dynamics, add **SFX** and **copyright-free BGM** with auto-ducking:
   ```bash
   python voice/mix_audio.py --manifest audio_build/manifest.json --out audio_build/mix/ --bgm assets/bgm/story.mp3 --sfx-dir assets/sfx --bgm-db -18
   ```
3. **GATE 1 (Mandatory):** Present `audio_build/mix/full_mix.wav` to the user. **Do NOT start animating Scene 1 until the user approves the audio.**

### Phase 3: Scene-by-Scene Production Loop (`references/scene-loop.md`)
Work **ONE scene at a time** (Scene 1 → review → Scene 2 → review → ...):

1. **Plan Scene `N`:** Read `audio_build/mix/timeline.json` for Scene `N`'s exact dialogue timings (`scene_t0`, `scene_t1`). Write `plans/scene_0N.json`:
   - `"export": {"width": 1920, "height": 1080, "fps": 30, "shaders": true}`
   - `"location": {...}` (`village_street`, `forest_camp`, `castle_courtyard`, `mountain_cliff`, `desert_oasis`, `snow_cabin`, `dark_cave`, `studio_room`) + custom `setup` details so **every angle shows full rich scenery to the horizon** (no empty flat boxes!).
   - `"acting": [...]` presets (`explain`, `wave`, `point`, `shock`, `think`, `shrug`, `sad`, `angry`, `celebrate`, `sit`, `cross_arms`, `heroic`, `kneel`, `facepalm`, `salute`, `reach`, `bow`) and/or custom `"poses": [...]` keyframes for **head, body, rightArm, leftArm, rightLeg, leftLeg, bodyOffset**. Eye/mouth animation is optional and not required.
   - Smooth **16:9 cinematic cameras** (`move` drone shots, `frame` cameras, or `keys` tracks).
2. **Preview First:**
   ```bash
   python engine/tools/scene.py run plans/scene_0N.json --preview
   ```
   Open every `*_sheet.jpg` contact sheet and verify: framing, clean line of sight, horizon full of scenery, hand/body poses clearly readable. Fix any issue before full export!
3. **Full Export (`1920×1080` + Shaders):**
   ```bash
   python engine/tools/scene.py run plans/scene_0N.json --export
   ```
   Check `smooth.json` (`FAIL` must be fixed before editing!).
4. **Edit Scene `N` (NO Captions):** Write `edits/scene_0N.json` pointing to `audio_build/mix/scenes/scene_0N_mix.wav` with `"captions": false` and run:
   ```bash
   python engine/tools/edit.py edits/scene_0N.json
   ```
   Inspect `scene_0N_cuts.png` and run `python engine/tools/check_smooth.py scene_0N.mp4`.
5. **GATE 2 (Per-Scene Approval):** Show `scene_0N.mp4` to the user and **wait**. Only start Scene `N+1` after the user asks to proceed (or fix Scene `N` if they give notes).

### Phase 4: Final Movie Stitch & Release Pack (`references/thumbnails-and-release.md`)
Once **all scenes** are approved:
1. Stitch all scene MP4s into the final 16:9 movie + YouTube chapter timestamps:
   ```bash
   python engine/tools/stitch_movie.py movie_manifest.json
   ```
2. Capture 5–6 dramatic posed hero frames featuring the user's skin (different angles/moods/moments from the scenes) and run:
   ```bash
   python thumbnails/make_thumbnails.py --config thumbs.json --out final_thumbs/
   ```
3. Deliver:
   - Final `1920×1080` movie MP4 (`no captions`)
   - **5–6 clickbait 16:9 thumbnails** (`thumb_01`–`thumb_06`)
   - Catchy **YouTube Title** options, **Description** (with chapter timestamps), and **Tags**.

---

## Ground Rules
- Never skip **Gate 1** (audio approval) or **Gate 2** (per-scene approval).
- Always generate **Devanagari Hindi** text for TTS (never Romanized Hinglish for voice cloning).
- Never enable captions unless the user explicitly asks.
- Never bundle or redistribute copyrighted music, Flashback JAR, or Minecraft JARs inside GitHub repos.
- Never clone a real creator's voice without permission.
- Always stop Minecraft (`python engine/tools/scene.py stop`) after filming.
