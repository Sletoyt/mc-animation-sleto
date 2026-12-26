#!/usr/bin/env python3
"""Expand movie-style acting presets ("acting" in a plan JSON) into keyframed "poses" for LimbPose.java.

Made by sleto (mc-animation-sleto).

Example plan usage:
  "acting": [
    {"actor": "player", "t": 0,  "dur": 40, "pose": "explain"},
    {"actor": "player", "t": 45, "dur": 30, "pose": "point", "ease": "back"},
    {"actor": "player", "t": 80, "dur": 40, "pose": "shock"},
    {"actor": "dost",   "t": 10, "dur": 50, "pose": "wave", "additive": true}
  ]

Every preset defines natural degrees [pitch, yaw, roll] for head, body, rightArm, leftArm,
rightLeg, leftLeg, and optional bodyOffset [x, y, z].
Animated gestures ("wave", "talk", "explain", "celebrate", "angry") generate rhythmic sub-keyframes
so characters feel genuinely alive instead of snapping between static statues!
"""
import copy
import json
import sys

# Base static poses (degrees [pitch, yaw, roll])
# Minecraft PlayerModel conventions:
#   rightArm.xRot = -90 points straight forward; -150 raises high; -180 straight up
#   zRot negative on leftArm raises arm outward; zRot positive on rightArm raises arm outward
PRESETS = {
    "idle": {
        "head": [0, 0, 0], "body": [0, 0, 0],
        "rightArm": [-6, 0, 4], "leftArm": [-6, 0, -4],
        "rightLeg": [0, 0, 1], "leftLeg": [0, 0, -1],
    },
    "heroic": {
        "head": [-8, 0, 0], "body": [-4, 0, 0],
        "rightArm": [-28, -22, 32], "leftArm": [-28, 22, -32],
        "rightLeg": [0, -8, 6], "leftLeg": [0, 8, -6],
    },
    "point": {
        "head": [-4, -10, 0], "body": [5, -15, 0],
        "rightArm": [-92, -10, 6], "leftArm": [-12, 8, -10],
        "rightLeg": [-6, 0, 2], "leftLeg": [6, 0, -2],
    },
    "point_left": {
        "head": [-4, 10, 0], "body": [5, 15, 0],
        "leftArm": [-92, 10, -6], "rightArm": [-12, -8, 10],
        "rightLeg": [6, 0, 2], "leftLeg": [-6, 0, -2],
    },
    "point_up": {
        "head": [-25, -8, 0], "body": [-6, -10, 0],
        "rightArm": [-152, -8, 12], "leftArm": [-10, 5, -10],
    },
    "think": {
        "head": [14, -12, 10], "body": [6, -6, 0],
        "rightArm": [-115, -34, 24], "leftArm": [-45, 38, -18],
    },
    "shrug": {
        "head": [4, 0, 10], "body": [-2, 0, 0],
        "rightArm": [-58, -18, 42], "leftArm": [-58, 18, -42],
    },
    "shock": {
        "head": [-16, 0, 0], "body": [-12, 0, 0],
        "rightArm": [-125, -24, 38], "leftArm": [-125, 24, -38],
        "rightLeg": [-14, 0, 4], "leftLeg": [10, 0, -4],
    },
    "scared": {
        "head": [12, 0, 6], "body": [16, 0, 0],
        "rightArm": [-105, -28, 22], "leftArm": [-105, 28, -22],
        "bodyOffset": [0, 1.5, 0],
    },
    "sad": {
        "head": [28, 0, 0], "body": [14, 0, 0],
        "rightArm": [-10, 8, -4], "leftArm": [-10, -8, 4],
    },
    "angry": {
        "head": [10, 0, 0], "body": [12, 0, 0],
        "rightArm": [-48, -20, 26], "leftArm": [-48, 20, -26],
        "rightLeg": [-10, 0, 5], "leftLeg": [10, 0, -5],
    },
    "facepalm": {
        "head": [24, 0, -6], "body": [12, 0, 0],
        "rightArm": [-135, -32, 16], "leftArm": [-12, 10, -10],
    },
    "cross_arms": {
        "head": [-2, 0, 3], "body": [-3, 0, 0],
        "rightArm": [-68, -44, 18], "leftArm": [-68, 44, -18],
    },
    "salute": {
        "head": [-4, 0, 0], "body": [-2, 0, 0],
        "rightArm": [-132, -38, 12], "leftArm": [0, 0, -4],
    },
    "reach": {
        "head": [-6, 0, 0], "body": [18, 0, 0],
        "rightArm": [-108, -8, 8], "leftArm": [-96, 10, -8],
    },
    "bow": {
        "head": [38, 0, 0], "body": [42, 0, 0],
        "rightArm": [-18, -10, 12], "leftArm": [-18, 10, -12],
    },
    "sit": {
        "head": [0, 0, 0], "body": [0, 0, 0],
        "rightArm": [-34, -8, 8], "leftArm": [-34, 8, -8],
        "rightLeg": [-82, -10, 4], "leftLeg": [-82, 10, -4],
        "bodyOffset": [0, 9.5, 0],
    },
    "wave": {
        "head": [-4, -6, 6], "body": [2, -4, 0],
        "rightArm": [-148, -12, 34], "leftArm": [-8, 0, -8],
    },
    "explain": {
        "head": [-2, 6, 4], "body": [4, 4, 0],
        "rightArm": [-64, -18, 18], "leftArm": [-48, 22, -16],
    },
    "talk": {
        "head": [2, 0, 0], "body": [2, 0, 0],
        "rightArm": [-46, -14, 14], "leftArm": [-36, 14, -14],
    },
    "celebrate": {
        "head": [-14, 0, 0], "body": [-8, 0, 0],
        "rightArm": [-162, -14, 24], "leftArm": [-162, 14, -24],
    },
    "kneel": {
        "head": [16, 0, 0], "body": [18, 0, 0],
        "rightArm": [-42, -10, 10], "leftArm": [-35, 10, -10],
        "rightLeg": [-82, 0, 2], "leftLeg": [58, 0, -2],
        "bodyOffset": [0, 5.5, 0],
    },
}

# Multi-beat motion patterns layered on top of base poses during hold duration
RHYTHMS = {
    "wave":      (6,  [("rightArm", [0, 0, 18]), ("rightArm", [0, 0, -18])]),
    "talk":      (9,  [("rightArm", [-14, -6, 6], "head", [-5, 4, 3]), ("leftArm", [-12, 6, -6], "head", [4, -4, -3])]),
    "explain":   (12, [("rightArm", [-18, -10, 10], "leftArm", [10, 6, -6], "head", [-4, 8, 4]),
                       ("rightArm", [12, 4, -4], "leftArm", [-18, 10, -10], "head", [3, -6, -4])]),
    "celebrate": (7,  [("rightArm", [-12, 0, 14], "leftArm", [-12, 0, -14], "bodyOffset", [0, -1.2, 0]),
                       ("rightArm", [10, 0, -8], "leftArm", [10, 0, 8], "bodyOffset", [0, 0, 0])]),
    "angry":     (5,  [("head", [4, -8, 0], "body", [4, 0, 0]), ("head", [4, 8, 0], "body", [0, 0, 0])]),
    "scared":    (4,  [("rightArm", [0, 0, 6], "leftArm", [0, 0, -6], "head", [0, -5, 0]),
                       ("rightArm", [0, 0, -6], "leftArm", [0, 0, 6], "head", [0, 5, 0])]),
}


def _add_vec(base, delta):
    b = list(base) if base else [0.0, 0.0, 0.0]
    return [round(b[i] + delta[i], 2) for i in range(3)]


def _pose_to_key(t, pose, weight=1.0, ease="easeInOut", additive=False):
    k = {"t": round(float(t), 2), "weight": round(float(weight), 3), "ease": ease}
    if additive:
        k["additive"] = True
    for part in ("head", "body", "rightArm", "leftArm", "rightLeg", "leftLeg", "bodyOffset"):
        if part in pose:
            k[part] = [round(float(v), 2) for v in pose[part]]
    return k


def expand(plan):
    """Expand plan["acting"] cues into plan["poses"] tracks without overwriting manual tracks."""
    acting = plan.get("acting")
    if not acting:
        return plan
    out = copy.deepcopy(plan)
    tracks = {}
    for tr in out.get("poses", []):
        tracks[tr.get("actor", "player")] = tr

    for cue in acting:
        actor = cue.get("actor", "player")
        name = cue.get("pose", "idle").lower()
        if name not in PRESETS:
            raise SystemExit(f'Unknown acting pose "{name}". Available: {", ".join(sorted(PRESETS))}')
        t0 = float(cue.get("t", 0))
        dur = float(cue.get("dur", 40))
        blend_in = float(cue.get("blend_in", min(10.0, max(4.0, dur * 0.22))))
        blend_out = float(cue.get("blend_out", 0.0))  # set > 0 to return to vanilla idle
        ease = cue.get("ease", "easeOut" if name in ("shock", "point", "point_up", "angry") else "easeInOut")
        additive = bool(cue.get("additive", False))
        weight = float(cue.get("weight", 1.0))

        base = copy.deepcopy(PRESETS[name])
        # Allow per-cue tweaks (e.g. "head": [0, 20, 0])
        for part in ("head", "body", "rightArm", "leftArm", "rightLeg", "leftLeg", "bodyOffset"):
            if part in cue:
                base[part] = cue[part]

        tr = tracks.setdefault(actor, {"actor": actor, "breathe": bool(cue.get("breathe", True)), "keys": []})
        keys = tr["keys"]

        # Smooth entry key if actor didn't already have a key nearby
        if not any(abs(k["t"] - t0) < 1.0 for k in keys) and cue.get("from_vanilla", not keys):
            keys.append(_pose_to_key(t0, PRESETS["idle"], weight=0.0, ease="easeInOut", additive=additive))

        t_hit = t0 + blend_in
        keys.append(_pose_to_key(t_hit, base, weight=weight, ease=ease, additive=additive))

        t_end = t0 + dur
        if name in RHYTHMS and t_end > t_hit + 6:
            step, beats = RHYTHMS[name]
            cur_t = t_hit + step
            bi = 0
            while cur_t < t_end - 2:
                beat = beats[bi % len(beats)]
                p = copy.deepcopy(base)
                for j in range(0, len(beat), 2):
                    part, delta = beat[j], beat[j + 1]
                    p[part] = _add_vec(p.get(part), delta)
                keys.append(_pose_to_key(cur_t, p, weight=weight, ease="easeInOut", additive=additive))
                cur_t += step
                bi += 1

        keys.append(_pose_to_key(t_end, base, weight=weight, ease="easeInOut", additive=additive))
        if blend_out > 0:
            keys.append(_pose_to_key(t_end + blend_out, PRESETS["idle"], weight=0.0, ease="easeInOut", additive=additive))

    for tr in tracks.values():
        tr["keys"].sort(key=lambda k: k["t"])
    out["poses"] = list(tracks.values())
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Available acting poses:", ", ".join(sorted(PRESETS)))
        print("Usage: pose_presets.py PLAN.json [OUT.json]")
        raise SystemExit(0)
    data = json.loads(open(sys.argv[1], encoding="utf-8").read())
    res = expand(data)
    text = json.dumps(res, indent=2)
    if len(sys.argv) >= 3:
        open(sys.argv[2], "w", encoding="utf-8").write(text)
    else:
        print(text)
