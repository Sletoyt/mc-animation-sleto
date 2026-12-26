# Phase 3c: Scene-by-Scene Production Loop & Gate 2

Never animate all scenes blindly at once. Build **one scene at a time**, let the user approve it, then move to the next!

## For Each Scene `N`
1. Read `audio_build/mix/timeline.json` for all lines where `"scene": N`.
   - Set plan `"length"` to `(scene_duration_seconds * 20) + 20` ticks.
2. Plan cameras matching **exact emotional & dialogue beats** (not robotic random cuts).
3. Write `plans/scene_0N.json` using `"location"`, `"people"`, `"acting"`/`"poses"`, `"actions"`, and `"cameras"`.
4. **Preview Pass (fast, no shaders):**
   ```bash
   python engine/tools/scene.py run plans/scene_0N.json --preview
   ```
   Open every `out/<name>/preview/*_sheet.jpg`! Verify:
   - Character limbs/hands pose clearly and don't clip through walls/ground
   - No trees/posts block the camera
   - Horizon looks full and cinematic (no flat void)
5. **Full Export (`1920×1080`, shaders ON):**
   ```bash
   python engine/tools/scene.py run plans/scene_0N.json --export
   ```
   Check `smooth.json`: fix any `FAIL` before editing.
6. **Edit Scene `N` (16:9, NO Captions):**
   ```json
   {
     "voice": "audio_build/mix/scenes/scene_0N_mix.wav",
     "language": "hi",
     "out": "renders/scene_0N.mp4",
     "scenes": "engine/out",
     "captions": false,
     "game_audio_db": -16,
     "shots": [
       {"at": 0, "src": "scene_0N/establishing", "start": 0},
       {"at": 3.5, "src": "scene_0N/medium_talk", "start": 70}
     ]
   }
   ```
   Run: `python engine/tools/edit.py edits/scene_0N.json`
   Verify with `python engine/tools/check_smooth.py renders/scene_0N.mp4`.
7. **Gate 2:** Show `renders/scene_0N.mp4` to the user and **STOP** until they say to proceed to Scene `N+1` (or request tweaks).

## Final Stitch (After All Scenes Are Approved)
Write `movie_manifest.json`:
```json
{
  "out": "renders/final_movie.mp4",
  "fade": 0.4,
  "scenes": [
    {"file": "renders/scene_01.mp4", "title": "Intro - गाँव का रहस्य"},
    {"file": "renders/scene_02.mp4", "title": "असली सच"}
  ]
}
```
Run:
```bash
python engine/tools/stitch_movie.py movie_manifest.json
```
Produces `final_movie.mp4` + `final_movie_chapters.txt` ready for YouTube!
