# Phase 3a: Full 16:9 Horizon-to-Horizon Locations

In **16:9 widescreen (`1920×1080`)**, viewers see way further left, right, and deep into the background than in vertical Shorts. **Never film against empty flat plains.**

## Three-Layer Set Rule
1. **Foreground:** Main acting ground, stone path/floor, practical props (campfire, market stall, desk, table, lanterns).
2. **Midground:** Surrounding buildings, pillars, fences, varied trees, warm lighting creating depth & separation.
3. **Background (Horizon):** Hills, mountains, cliff walls, distant tree lines, or walls extending out past the camera's sightline (`radius: 48–68` blocks) + shaders atmospheric fog.

## Using `world_builder.py` Presets in a Plan
```json
"location": {
  "preset": "village_street",
  "radius": 52,
  "time": 12500,
  "seed": 42,
  "lights": true,
  "horizon": true
}
```
Available presets:
- `village_street` — cobblestone street, houses both sides, market stalls, lamp posts, tree line, distant hills
- `forest_camp` — campfire clearing, log benches, tent, dense spruce/oak forest, hills
- `castle_courtyard` — stone brick battlements, watchtowers, lanterns, snowy mountain ring
- `mountain_cliff` — scenic overlook cliff, pine forest, tall snow-capped peaks
- `desert_oasis` — oasis water pool, sandstone rim, palm trees, desert dunes
- `snow_cabin` — cozy spruce cabin, gravel path, snow pines, ice peaks
- `dark_cave` — full enclosed deepslate cavern, tuff pillars, soul lanterns
- `studio_room` — clean modern indoor studio set with ceiling light panels

Always add custom story-specific props in `"setup"` (placed after generated preset commands so your custom edits win!).

## Check Every Camera Sheet
When you run `--preview`, inspect the **far background** of every frame: if flat superflat grass or void peeks through, raise `"radius"`, rotate the camera toward richer scenery, or add background structures/trees.
