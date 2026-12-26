# One-command Windows setup for mc-animation-sleto (made by sleto)
$ErrorActionPreference = "Stop"
Write-Host "=== mc-animation-sleto Setup (Windows) ===" -ForegroundColor Cyan

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "Python not found. Install with: winget install Python.Python.3.13" -ForegroundColor Red
    exit 1
}
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    Write-Host "FFmpeg not found. Install with: winget install Gyan.FFmpeg" -ForegroundColor Yellow
}

python engine/tools/scene.py setup --whisper --shaders
python engine/tools/scene.py doctor

if (-not (Test-Path "voice/voices.json")) {
    Copy-Item "voice/voices.example.json" "voice/voices.json"
    Write-Host "Created voice/voices.json from example template." -ForegroundColor Green
}

Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1. Drop your main skin into engine/skins/main.png (+ side character skins)"
Write-Host "  2. Drop clean voice samples into voice/samples/ and edit voice/voices.json"
Write-Host "  3. Drop copyright-free music into assets/bgm/ and SFX into assets/sfx/"
Write-Host "  4. Start VoiceStudio (or configure cli_template in voice/voices.json)"
