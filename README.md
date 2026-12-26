# mc-animation-sleto

**Autonomous 16:9 Hindi Minecraft 3D Story & Movie Animation Skill — made by `sleto`**

An end-to-end AI agent skill that turns a script (or just a rough story idea) into a complete **16:9 Hindi Minecraft animated movie** (`1920×1080`, **without captions**) using real Minecraft + upgraded **movie-style keyframe limb/body animations**, **full horizon-to-horizon locations**, **multi-character VoiceStudio voice cloning (Devanagari Hindi + emotions)**, **SFX + copyright-free BGM**, **scene-by-scene review**, and **5–6 clickbait thumbnails with your own Minecraft skin**.

---

## What Makes This Different?
Compared to vertical explainer Shorts skills (`claude-mc-shorts` / `mc-explainer`):
- **16:9 Widescreen Movie Export (`1920×1080`)** — zero captions, clean cinematic frame
- **Movie-Style 3D Limb & Body Keyframe Animator (`LimbPose.java` + `AvatarModelPose` Mixin)** — smooth keyframed `head`, `body`, `rightArm`, `leftArm`, `rightLeg`, `leftLeg`, and `bodyOffset` with `easeInOut`/`back` easing, subtle breathing, additive gestures (walk + wave/point!), and 22 built-in acting presets (`explain`, `wave`, `point`, `shock`, `think`, `shrug`, `sad`, `angry`, `celebrate`, `sit`, `heroic`, etc.)
- **Smooth During Flashback Export** — reads exact sub-tick replay time (`getReplayTick() + getPartialReplayTick()`) from Flashback via `poses.json`, so limb animations stay buttery smooth at 30/60 fps and slow-mo
- **Full Horizon-to-Horizon Locations (`world_builder.py`)** — builds foreground stage + midground structures/trees/lighting + distant horizon hills/forests across 8 presets (`village_street`, `forest_camp`, `castle_courtyard`, `mountain_cliff`, `desert_oasis`, `snow_cabin`, `dark_cave`, `studio_room`)
- **Devanagari Multi-Character Voice Cloning (`voice_studio_tts.py` + `mix_audio.py`)** — pure Devanagari Hindi text for accurate TTS pronunciation, per-character emotion reference samples, subtle FFmpeg emotion polish, SFX placement, and automatic BGM sidechain ducking
- **Story-Driven Scene-by-Scene Workflow** — Gate 1 (approve full mixed audio before animating) + Gate 2 (approve Scene 1 before starting Scene 2)
- **Final Release Pack (`stitch_movie.py` + `make_thumbnails.py`)** — stitched full movie + auto YouTube chapter timestamps + **5–6 clickbait 16:9 thumbnails** with your Minecraft skin + titles & description

---

## Install (GitHub Link)
Clone into your AI agent's skills directory:

```bash
# Example for Antigravity / Claude Code global skills folder
git clone https://github.com/<YOUR-USERNAME>/mc-animation-sleto.git
```

Or paste the GitHub URL directly to your AI agent and ask it to install `mc-animation-sleto`.

---

## Requirements
- **Minecraft Java Edition** (you must own it)
- **Python 3.9+** and **FFmpeg**
  - Windows: `winget install Python.Python.3.13` and `winget install Gyan.FFmpeg`
  - macOS: `brew install ffmpeg whisper-cpp`
- **VoiceStudio** *(optional local TTS server)* — [debpalash/VoiceStudio](https://github.com/debpalash/VoiceStudio) or any local Devanagari voice-cloning CLI (GPU strongly recommended)
- **Disk:** ~3–5 GB free for Minecraft dev run, private Java 25, Flashback, Whisper, and shaders

### One-Command Setup
- **Windows (PowerShell):** `.\setup.ps1`
- **macOS / Linux:** `bash setup.sh`

Then drop in your personal assets (all ignored by Git!):
1. `engine/skins/main.png` (+ side character skins like `engine/skins/dost.png`)
2. `voice/samples/*.wav` + copy `voice/voices.example.json` → `voice/voices.json`
3. Copyright-free music in `assets/bgm/` and SFX in `assets/sfx/`

---

## Quick Repo Structure
```text
mc-animation-sleto/
├── SKILL.md                    # Autonomous agent workflow
├── references/                 # Story, voice, locations, animation, scene loop, thumbnails
├── engine/
│   ├── src/main/java/dev/sceneengine/
│   │   ├── LimbPose.java       # NEW: Keyframe limb/body animator + poses.json replay loader
│   │   ├── LimbPoseBridge.java # NEW: Clean mixin bridge
│   │   └── mixin/AvatarModelPose.java  # NEW: PlayerModel setupAnim mixin
│   └── tools/
│       ├── scene.py            # 16:9 default + auto world_builder & pose_presets expansion
│       ├── frame_cameras.py    # 16:9 framing math
│       ├── edit.py             # 1920x1080, captions OFF by default
│       ├── pose_presets.py     # NEW: 22 movie acting presets -> keyframes
│       ├── world_builder.py    # NEW: 8 horizon-to-horizon location builders
│       └── stitch_movie.py     # NEW: Full movie stitcher + YouTube chapters
├── voice/                      # Devanagari VoiceStudio TTS runner + SFX/BGM auto-duck mixer
├── thumbnails/                 # 5-6 clickbait 16:9 thumbnail generator
├── scripts/                    # check_story.py + yt_search.py
├── assets/                     # Drop your copyright-free BGM & SFX here
└── examples/                   # Demo Devanagari story + Scene 1 plan
```

---

## Credits & License
- **`mc-animation-sleto` extensions, limb animator, 16:9 movie pipeline, Devanagari voice studio tools, world builder & thumbnail generator:** made by **sleto**.
- **Base Scene Engine mod & tooling:** forked/derived from [tenaxtime/claude-mc-shorts](https://github.com/tenaxtime/claude-mc-shorts) (Scene Engine authors). See [LICENSE](LICENSE).
- **External projects (downloaded separately by setup, NOT bundled):** Flashback, Iris, Sodium, Complementary Reimagined, whisper.cpp, Adoptium Java 25, VoiceStudio.
- **Note:** Free to use and fork on GitHub for making your own videos. Do not sell this repository or redistribute outside GitHub. Minecraft is a trademark of Mojang/Microsoft.
