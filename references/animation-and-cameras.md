# Phase 3b: Movie-Style 3D Limb Animations & 16:9 Cameras

## Limb Keyframe System (`LimbPose.java` + `AvatarModelPose` Mixin)
Eye and mouth animation are optional; **expressive hand, arm, head, and body acting** carry the movie!

### Fast Way: Acting Presets (`"acting"`)
`scene.py` auto-expands `"acting"` into smooth multi-keyframe `"poses"` tracks:
```json
"acting": [
  {"actor": "player", "t": 0,  "dur": 60, "pose": "explain"},
  {"actor": "player", "t": 65, "dur": 35, "pose": "point", "ease": "back"},
  {"actor": "player", "t": 105, "dur": 45, "pose": "shock"},
  {"actor": "dost",   "t": 10, "dur": 40, "pose": "wave", "additive": true}
]
```
22 built-in presets (`engine/tools/pose_presets.py`):
`idle`, `heroic`, `point`, `point_left`, `point_up`, `think`, `shrug`, `shock`, `scared`, `sad`, `angry`, `facepalm`, `cross_arms`, `salute`, `reach`, `bow`, `sit`, `wave`, `explain`, `talk`, `celebrate`, `kneel`.

- Use `"additive": true` when a character should **walk AND gesture** at the same time (e.g., walking while waving!).
- Use `"breathe": true` (default) so characters subtly breathe while holding a pose.

### Full Custom Control: Raw Keyframes (`"poses"`)
All rotations are in **degrees `[pitch, yaw, roll]`**:
- `rightArm: [-90, 0, 0]` points straight forward; `[-160, 0, 15]` raises high overhead.
- `leftArm: [pitch, yaw, -angle]` swings outward cleanly.
- `bodyOffset: [0, 9.5, 0]` lowers the torso/arms/head to sit neatly on a block or bench!
- Easing options: `easeInOut` (cinematic default), `easeOut`, `easeIn`, `linear`, `step`, `back`.

### Smooth During Flashback Replay Export
After recording, `Director.java` writes `out/<name>/poses.json` mapped to exact Flashback replay ticks. During `--export`, Flashback's fractional replay tick drives interpolation smoothly at 30/60 fps and slow-mo!

## 16:9 Cinematic Camera Language
- Always set `"export": {"width": 1920, "height": 1080, "fps": 30, "shaders": true}`.
- **Establishing shot:** `pull_up`, `swoop`, or slow `slide` showing the full horizon location.
- **Dialogue shots:** Over-the-shoulder, medium two-shot, or gentle `push_in` (FOV `48–58` looks much more cinematic than wide `70`!).
- **Reaction beats:** Quick close-up on the character's posed reaction (`shock`, `think`, `sad`).
- Use `"frame"` cameras with `size: "wide" | "full" | "medium" | "close"` — `frame_cameras.py` now defaults to **16:9 aspect ratio**.
