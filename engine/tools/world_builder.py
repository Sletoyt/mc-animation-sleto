#!/usr/bin/env python3
"""Procedural horizon-to-horizon 16:9 location builder for mc-animation-sleto.

Unlike small flat Shorts sets, 16:9 movie cameras see WIDE and DEEP. This module expands a
`"location"` block in a scene plan JSON into Minecraft setup commands covering:
  1. Foreground  (acting stage, paths, props, practical lighting)
  2. Midground   (houses/pillars/walls/trees/fences surrounding the stage)
  3. Background  (distant hills, mountains, tree lines, or cliff walls out to ~75 blocks)

Made by sleto (mc-animation-sleto).

Example plan JSON:
  "location": {
    "preset": "village_street",      // village_street | forest_camp | castle_courtyard | mountain_cliff | desert_oasis | snow_cabin | dark_cave | studio_room
    "radius": 64,                    // scenic build radius in blocks (default 56)
    "time": 1000,                    // 1000 morning | 6000 noon | 12500 sunset | 18000 night
    "seed": 42,
    "lights": true,
    "horizon": true                  // builds distant hills/silhouette wall so empty flat void is never visible
  }
"""
import copy
import json
import math
import random
import sys


def _fill(x1, y1, z1, x2, y2, z2, block):
    xa, xb = sorted((int(x1), int(x2)))
    ya, yb = sorted((int(y1), int(y2)))
    za, zb = sorted((int(z1), int(z2)))
    return f"fill ~{xa} ~{ya} ~{za} ~{xb} ~{yb} ~{zb} {block}"


def _set(x, y, z, block):
    return f"setblock ~{int(x)} ~{int(y)} ~{int(z)} {block}"


def _tree(cmds, x, z, trunk="oak_log", leaves="oak_leaves[persistent=true]", h=5):
    cmds.append(_fill(x, 0, z, x, h - 1, z, trunk))
    cmds.append(_fill(x - 2, h - 2, z - 2, x + 2, h - 1, z + 2, leaves))
    cmds.append(_fill(x - 1, h, z - 1, x + 1, h, z + 1, leaves))
    cmds.append(_set(x, h + 1, z, leaves))


def _lamp_post(cmds, x, z, post="oak_fence", light="lantern"):
    cmds.append(_fill(x, 0, z, x, 3, z, post))
    cmds.append(_set(x, 4, z, light))


def _house(cmds, x, z, w=7, d=6, h=4, wall="oak_planks", trim="stripped_oak_log", roof="spruce_planks", floor="cobblestone"):
    x2, z2 = x + w, z + d
    # Foundation + floor
    cmds.append(_fill(x, -1, z, x2, -1, z2, floor))
    # Hollow walls
    cmds.append(_fill(x, 0, z, x2, h, z2, wall))
    cmds.append(_fill(x + 1, 0, z + 1, x2 - 1, h - 1, z2 - 1, "air"))
    # Corner pillars
    for cx in (x, x2):
        for cz in (z, z2):
            cmds.append(_fill(cx, 0, cz, cx, h, cz, trim))
    # Pitched roof
    for step in range((d // 2) + 2):
        if z + step > z2 - step:
            break
        cmds.append(_fill(x - 1, h + 1 + step, z + step, x2 + 1, h + 1 + step, z2 - step, roof))
    # Door & glowing windows on front face (+z or -z facing center)
    mid_x = (x + x2) // 2
    front_z = z2 if z < 0 else z
    cmds.append(_set(mid_x, 0, front_z, "air"))
    cmds.append(_set(mid_x, 1, front_z, "air"))
    cmds.append(_set(mid_x - 2, 1, front_z, "glass_pane"))
    cmds.append(_set(mid_x + 2, 1, front_z, "glass_pane"))
    cmds.append(_set(mid_x, 2, front_z, "wall_torch" if front_z == z else "lantern[hanging=true]"))
    # Warm interior glow
    cmds.append(_set(mid_x, h - 1, (z + z2) // 2, "glowstone"))


def _horizon_hills(cmds, rng, r, base_block="grass_block", fill_block="stone", cap_block=None, peak_h=14):
    """Build distant stepped hills around the full 360-degree horizon so no flat void shows in 16:9 shots."""
    step = 10
    for angle_deg in range(0, 360, step):
        ang = math.radians(angle_deg)
        dist = r + rng.randint(-6, 8)
        cx = int(math.cos(ang) * dist)
        cz = int(math.sin(ang) * dist)
        hw = rng.randint(7, 13)
        h = rng.randint(max(5, peak_h // 2), peak_h)
        # Keep within reasonable command volume (Minecraft fill limit ~32768 blocks)
        cmds.append(_fill(cx - hw, -1, cz - 4, cx + hw, h // 2, cz + 4, fill_block))
        cmds.append(_fill(cx - hw + 2, h // 2 + 1, cz - 3, cx + hw - 2, h - 1, cz + 3, base_block))
        if cap_block and h > 9:
            cmds.append(_fill(cx - hw + 3, h, cz - 2, cx + hw - 3, h + 1, cz + 2, cap_block))


def _build_village_street(cmds, rng, r, lights, horizon):
    # Wide scenic main road + plaza
    cmds.append(_fill(-r, -1, -3, r, -1, 3, "cobblestone"))
    cmds.append(_fill(-6, -1, -6, 6, -1, 6, "stone_bricks"))
    cmds.append(_fill(-2, -1, -2, 2, -1, 2, "mossy_cobblestone"))
    # Houses lining both sides of the wide 16:9 street
    for hx in (-28, -15, 10, 23):
        _house(cmds, hx, -13, w=8, d=7, h=4, wall="oak_planks", roof="spruce_planks")
        _house(cmds, hx, 7, w=8, d=7, h=4, wall="birch_planks", roof="dark_oak_planks")
    # Foreground market stalls / details
    cmds.append(_fill(-9, 0, -6, -7, 0, -6, "oak_fence"))
    cmds.append(_fill(-9, 2, -6, -7, 2, -5, "red_wool"))
    cmds.append(_fill(7, 0, -6, 9, 0, -6, "oak_fence"))
    cmds.append(_fill(7, 2, -6, 9, 2, -5, "yellow_wool"))
    # Trees & bushes in midground
    for _ in range(18):
        tx = rng.randint(-r + 12, r - 12)
        tz = rng.choice([rng.randint(-r + 12, -16), rng.randint(16, r - 12)])
        _tree(cmds, tx, tz, h=rng.randint(5, 7))
    if lights:
        for lx in range(-32, 36, 12):
            _lamp_post(cmds, lx, -4)
            _lamp_post(cmds, lx, 4)
    if horizon:
        _horizon_hills(cmds, rng, r, base_block="grass_block", fill_block="stone", cap_block="oak_leaves[persistent=true]", peak_h=14)


def _build_forest_camp(cmds, rng, r, lights, horizon):
    # Dirt clearing & campfire
    cmds.append(_fill(-8, -1, -8, 8, -1, 8, "coarse_dirt"))
    cmds.append(_fill(-4, -1, -4, 4, -1, 4, "moss_block"))
    cmds.append(_set(0, 0, 0, "campfire[lit=true]"))
    # Log benches
    cmds.append(_fill(-3, 0, 2, -1, 0, 2, "spruce_log[axis=x]"))
    cmds.append(_fill(1, 0, 2, 3, 0, 2, "spruce_log[axis=x]"))
    # Tent silhouette
    cmds.append(_fill(-7, 0, -5, -4, 0, -2, "white_wool"))
    cmds.append(_fill(-6, 1, -5, -5, 1, -2, "white_wool"))
    cmds.append(_fill(-6, 0, -4, -5, 0, -2, "air"))
    # Dense surrounding pine/oak forest
    for _ in range(42):
        ang = rng.uniform(0, math.tau)
        dist = rng.uniform(11, r - 6)
        tx, tz = int(math.cos(ang) * dist), int(math.sin(ang) * dist)
        if rng.random() < 0.65:
            _tree(cmds, tx, tz, trunk="spruce_log", leaves="spruce_leaves[persistent=true]", h=rng.randint(6, 9))
        else:
            _tree(cmds, tx, tz, trunk="oak_log", leaves="oak_leaves[persistent=true]", h=rng.randint(5, 7))
    if lights:
        for lx, lz in ((-5, -1), (5, -1), (0, -6), (0, 6)):
            _lamp_post(cmds, lx, lz, post="spruce_fence")
    if horizon:
        _horizon_hills(cmds, rng, r, base_block="moss_block", fill_block="spruce_log", peak_h=16)


def _build_castle_courtyard(cmds, rng, r, lights, horizon):
    cmds.append(_fill(-22, -1, -22, 22, -1, 22, "stone_bricks"))
    cmds.append(_fill(-3, -1, -22, 3, -1, 22, "polished_andesite"))
    cmds.append(_fill(-22, -1, -3, 22, -1, 3, "polished_andesite"))
    # Outer battlements
    for side in (
        (-22, 0, -22, 22, 7, -22),
        (-22, 0, 22, 22, 7, 22),
        (-22, 0, -22, -22, 7, 22),
        (22, 0, -22, 22, 7, 22),
    ):
        cmds.append(_fill(*side, "stone_bricks"))
    # Corner watchtowers
    for tx in (-22, 18):
        for tz in (-22, 18):
            cmds.append(_fill(tx, 0, tz, tx + 4, 13, tz + 4, "deepslate_bricks"))
            cmds.append(_fill(tx + 1, 1, tz + 1, tx + 3, 12, tz + 3, "air"))
            cmds.append(_set(tx + 2, 14, tz + 2, "soul_lantern" if lights else "stone_brick_wall"))
    if lights:
        for lx in (-12, -5, 5, 12):
            _lamp_post(cmds, lx, -4, post="stone_brick_wall", light="lantern")
            _lamp_post(cmds, lx, 4, post="stone_brick_wall", light="lantern")
    if horizon:
        _horizon_hills(cmds, rng, r, base_block="stone", fill_block="deepslate", cap_block="snow_block", peak_h=20)


def _build_desert_oasis(cmds, rng, r, lights, horizon):
    cmds.append(_fill(-r, -1, -r, r, -1, r, "sand"))
    # Small water pool
    cmds.append(_fill(-6, -1, -8, 6, -1, -2, "water"))
    cmds.append(_fill(-7, -1, -9, 7, -1, -1, "sandstone"))
    cmds.append(_fill(-6, -1, -8, 6, -1, -2, "water"))
    for _ in range(14):
        ang = rng.uniform(0, math.tau)
        dist = rng.uniform(9, r - 10)
        tx, tz = int(math.cos(ang) * dist), int(math.sin(ang) * dist)
        _tree(cmds, tx, tz, trunk="jungle_log", leaves="jungle_leaves[persistent=true]", h=rng.randint(5, 8))
    if lights:
        for lx, lz in ((-8, -4), (8, -4), (0, 6)):
            _lamp_post(cmds, lx, lz, post="sandstone_wall", light="lantern")
    if horizon:
        _horizon_hills(cmds, rng, r, base_block="sand", fill_block="sandstone", peak_h=12)


def _build_snow_cabin(cmds, rng, r, lights, horizon):
    cmds.append(_fill(-r, -1, -r, r, -1, r, "snow_block"))
    cmds.append(_fill(-4, -1, -12, 4, -1, 10, "gravel"))
    _house(cmds, -5, -13, w=10, d=7, h=5, wall="spruce_planks", trim="spruce_log", roof="dark_oak_planks", floor="cobblestone")
    for _ in range(30):
        ang = rng.uniform(0, math.tau)
        dist = rng.uniform(13, r - 6)
        tx, tz = int(math.cos(ang) * dist), int(math.sin(ang) * dist)
        _tree(cmds, tx, tz, trunk="spruce_log", leaves="spruce_leaves[persistent=true]", h=rng.randint(6, 9))
    if lights:
        for lx in (-4, 4):
            _lamp_post(cmds, lx, -4, post="spruce_fence", light="lantern")
            _lamp_post(cmds, lx, 6, post="spruce_fence", light="lantern")
    if horizon:
        _horizon_hills(cmds, rng, r, base_block="snow_block", fill_block="stone", cap_block="packed_ice", peak_h=18)


def _build_studio_room(cmds, rng, r, lights, horizon):
    cmds.append(_fill(-16, -1, -16, 16, -1, 16, "smooth_quartz"))
    cmds.append(_fill(-16, 0, -14, 16, 10, -14, "light_gray_concrete"))
    cmds.append(_fill(-16, 0, -14, -16, 10, 14, "gray_concrete"))
    cmds.append(_fill(16, 0, -14, 16, 10, 14, "gray_concrete"))
    if lights:
        cmds.append(_fill(-8, 9, -6, 8, 9, -6, "sea_lantern"))
        cmds.append(_fill(-8, 9, 4, 8, 9, 4, "sea_lantern"))


def _build_dark_cave(cmds, rng, r, lights, horizon):
    cmds.append(_fill(-22, -1, -22, 22, -1, 22, "deepslate"))
    cmds.append(_fill(-22, 10, -22, 22, 11, 22, "deepslate"))
    cmds.append(_fill(-22, 0, -22, 22, 10, -22, "deepslate"))
    cmds.append(_fill(-22, 0, 22, 22, 10, 22, "deepslate"))
    cmds.append(_fill(-22, 0, -22, -22, 10, 22, "deepslate"))
    cmds.append(_fill(22, 0, -22, 22, 10, 22, "deepslate"))
    for _ in range(18):
        px, pz = rng.randint(-16, 16), rng.randint(-16, 16)
        if abs(px) < 4 and abs(pz) < 4:
            continue
        cmds.append(_fill(px, 0, pz, px, rng.randint(2, 6), pz, "tuff"))
    if lights:
        for lx, lz in ((-6, -6), (6, -6), (-6, 6), (6, 6)):
            cmds.append(_set(lx, 0, lz, "soul_lantern"))


def _build_mountain_cliff(cmds, rng, r, lights, horizon):
    cmds.append(_fill(-14, -1, -12, 14, -1, 12, "grass_block"))
    cmds.append(_fill(-14, -1, 13, 14, -1, 20, "stone"))
    for _ in range(22):
        tx = rng.randint(-r + 10, r - 10)
        tz = rng.randint(-r + 10, -14)
        _tree(cmds, tx, tz, trunk="spruce_log", leaves="spruce_leaves[persistent=true]", h=rng.randint(6, 9))
    if lights:
        for lx in (-6, 6):
            _lamp_post(cmds, lx, -4)
    if horizon:
        _horizon_hills(cmds, rng, r, base_block="stone", fill_block="deepslate", cap_block="snow_block", peak_h=24)


BUILDERS = {
    "village_street": _build_village_street,
    "forest_camp": _build_forest_camp,
    "castle_courtyard": _build_castle_courtyard,
    "desert_oasis": _build_desert_oasis,
    "snow_cabin": _build_snow_cabin,
    "studio_room": _build_studio_room,
    "dark_cave": _build_dark_cave,
    "mountain_cliff": _build_mountain_cliff,
}


def expand(plan):
    """Expand plan["location"] into setup commands so 16:9 wide shots have full horizon scenery."""
    loc = plan.get("location")
    if not loc:
        return plan
    out = copy.deepcopy(plan)
    preset = loc.get("preset", "village_street").lower()
    if preset not in BUILDERS:
        raise SystemExit(f'Unknown location preset "{preset}". Available: {", ".join(sorted(BUILDERS))}')

    r = int(loc.get("radius", 48))
    rng = random.Random(int(loc.get("seed", 42)))
    lights = bool(loc.get("lights", True))
    horizon = bool(loc.get("horizon", True))

    cmds = []
    if "time" in loc:
        cmds.append(f"time set {int(loc['time'])}")
    if loc.get("weather"):
        cmds.append(f"weather {loc['weather']}")

    BUILDERS[preset](cmds, rng, r, lights, horizon)
    # Put generated set before plan's own custom setup commands so user overrides win
    out["setup"] = cmds + list(out.get("setup", []))
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Available location presets:", ", ".join(sorted(BUILDERS)))
        print("Usage: world_builder.py PLAN.json [OUT.json]")
        raise SystemExit(0)
    data = json.loads(open(sys.argv[1], encoding="utf-8").read())
    res = expand(data)
    text = json.dumps(res, indent=2)
    if len(sys.argv) >= 3:
        open(sys.argv[2], "w", encoding="utf-8").write(text)
    else:
        print(text)
