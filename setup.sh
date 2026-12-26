#!/usr/bin/env bash
# One-command macOS/Linux setup for mc-animation-sleto (made by sleto)
set -e
echo "=== mc-animation-sleto Setup ==="

command -v python3 >/dev/null 2>&1 || { echo "Install Python 3.9+ first."; exit 1; }
command -v ffmpeg >/dev/null 2>&1 || echo "Note: install ffmpeg (e.g. brew install ffmpeg)."

python3 engine/tools/scene.py setup --whisper --shaders
python3 engine/tools/scene.py doctor

if [ ! -f voice/voices.json ]; then
  cp voice/voices.example.json voice/voices.json
  echo "Created voice/voices.json from example template."
fi

echo ""
echo "Next steps:"
echo "  1. Drop your main skin into engine/skins/main.png (+ side character skins)"
echo "  2. Drop clean voice samples into voice/samples/ and edit voice/voices.json"
echo "  3. Drop copyright-free music into assets/bgm/ and SFX into assets/sfx/"
echo "  4. Start VoiceStudio (or configure cli_template in voice/voices.json)"
