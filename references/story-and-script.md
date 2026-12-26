# Phase 1: Story & Devanagari Script (`mc-animation-sleto`)

## Style: *Samjhane Wala* Story Movie (Not Fast Explainer Shorts)
- Target natural storytelling pace: **~2.4–2.8 words/second** (give viewers breathing room to absorb the world and acting!).
- Use **conversation, curiosity, and emotional beats** instead of rapid stat dumps.
- Break the movie into clear **Scenes** (each scene = 1 location + 1 story beat, usually 15–45 seconds).

## Devanagari Rule (CRITICAL)
Because videos export **without captions**, write every spoken line in **pure Devanagari Hindi**:
- ✅ `"अरे रुको! क्या तुम्हें पता है इस गाँव के पीछे असल में क्या छुपा है?"`
- ❌ `"Arre ruko! Kya tumhe pata hai is gaon ke peeche..."`

Tips for realistic TTS emotion:
- Use `।` for full calm stops, `...` for suspense pauses, `!` for energy, `?` for rising curiosity.
- Avoid brackets or English abbreviations inside spoken text. Write Minecraft terms naturally in Devanagari when TTS reads them better (e.g., `डायमंड`, `क्रीपर`, `नेदर`, `टोटेम`).

## `story.json` Format
```json
{
  "title": "गाँव के नीचे का रहस्य",
  "lines": [
    {
      "scene": 1,
      "speaker": "MAIN",
      "emotion": "curious",
      "text": "यार, तुमने कभी सोचा है कि इस पुराने गाँव के पीछे रात को वो नीली रोशनी क्यों जलती है?",
      "pause_after": 0.35,
      "sfx": [{"name": "wind.wav", "offset": 0.0, "vol": 0.3}]
    },
    {
      "scene": 1,
      "speaker": "DOST",
      "emotion": "scared",
      "text": "भाई... प्लीज़ वहाँ मत जाओ! सब कहते हैं वहाँ से कोई वापस नहीं आता।",
      "pause_after": 0.45
    }
  ]
}
```

## Validate Before Voice Generation
```bash
python scripts/check_story.py story.json --voices voice/voices.json
```
Fix every `FAIL` and check every `WARN`, then show the script + scene/location plan to the user.
