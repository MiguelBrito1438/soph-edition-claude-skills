"""Diagnóstico sem instalar, baixar modelos ou alterar o ambiente."""
import importlib.util
import shutil
import sys
from pathlib import Path
from base import run

ok = sys.version_info >= (3, 10)
print("Python", sys.version.split()[0], sys.executable)
for name in ("ffmpeg", "ffprobe", "yt-dlp", "node", "hyperframes", "demucs"):
    required = name in ("ffmpeg", "ffprobe")
    found = shutil.which(name)
    status = found or ("FALTA" if required else "opcional ausente")
    if found and name in ("ffmpeg", "ffprobe", "yt-dlp", "node"):
        status = run(name, "-version" if required else "--version").stdout.splitlines()[0]
    print(name, status)
    ok &= bool(found or not required)
for name in ("numpy", "PIL", "faster_whisper", "demucs"):
    required = name in ("numpy", "PIL")
    found = bool(importlib.util.find_spec(name))
    print(name, "OK" if found else ("FALTA" if required else "opcional ausente"))
    ok &= found or not required
engine = Path(__file__).resolve().parents[1]/"motion"/"node_modules"
for package in ("three", "gsap", "playwright-core"):
    print(package, "OK" if (engine/package/"package.json").is_file() else "opcional ausente")
sys.exit(0 if ok else 1)
