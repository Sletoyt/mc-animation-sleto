# Phase 4: 5–6 Clickbait Thumbnails & YouTube Release Pack

After **every scene is done and stitched**, deliver:

## 1. 5–6 Clickbait Thumbnails (User's Skin!)
Extract **5–6 dramatic 16:9 PNG frames** from your rendered scenes/cameras featuring the **user's own Minecraft skin** (`shock`, `point`, `heroic`, `dark_cave`, dramatic face-off, wide cinematic reveal).

Create `thumbs.json` with **5–6 distinct curiosity-driven headlines** (2–4 punchy words max — huge readability on mobile!):
```json
{
  "variants": [
    {"preset": "shock_red",    "image": "frames/t1_shock.png",  "title": "YE KYA HUA?!", "badge": "DON'T GO"},
    {"preset": "secret_gold",  "image": "frames/t2_point.png",  "title": "ASLI RAAZ!",   "badge": "SECRET"},
    {"preset": "versus_split", "image": "frames/t3_vs.png",     "title": "99% WRONG!",   "badge": "PROOF"},
    {"preset": "dark_horror",  "image": "frames/t4_cave.png",   "title": "RAAT KA DAR",  "badge": "SCARY"},
    {"preset": "neon_hype",    "image": "frames/t5_hero.png",   "title": "IMPOSSIBLE!",  "badge": "WOW"},
    {"preset": "story_epic",   "image": "frames/t6_wide.png",   "title": "FULL STORY",   "badge": "MOVIE"}
  ]
}
```
*(Optional: add `"font": "path/to/NotoSansDevanagari-Bold.ttf"` if you want Devanagari text on thumbnails.)*

Run:
```bash
python thumbnails/make_thumbnails.py --config thumbs.json --out final_thumbs/
```
Inspect every generated thumbnail (`thumb_01`–`thumb_06`) visually: readable text, user skin face clearly visible, high contrast, zero clutter!

## 2. Title, Description & Tags
Deliver alongside the thumbnails:
- **3–5 Title Options:** Curiosity-driven, honest to the story, Hindi/Hinglish natural phrasing (max ~65 chars).
- **YouTube Description:** Strong 2-line hook, brief summary, **chapter timestamps** from `final_movie_chapters.txt`, credits (`Made with mc-animation-sleto`), hashtags.
- **Tags:** 12–18 targeted Hindi + English Minecraft story/animation tags.
