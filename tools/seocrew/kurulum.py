"""Kurulum ve durum: yalıtılmış Python ortamı ile Chromium."""
from __future__ import annotations

import os
import subprocess
import sys
import venv
from pathlib import Path

EV = Path(os.environ.get("SEO_CREW_EV", Path(__file__).resolve().parent.parent))
ORTAM = EV / ".venv"
TARAYICILAR = EV / "tarayicilar"


def _ortam_python() -> Path:
    return ORTAM / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")


def durum() -> dict:
    python = _ortam_python()
    bilgi = {"ev": str(EV), "python": sys.version.split()[0], "ortam": python.exists(),
             "playwright": False, "chromium": False}
    if python.exists():
        bilgi["playwright"] = subprocess.run(
            [str(python), "-c", "import playwright"], capture_output=True).returncode == 0
    bilgi["chromium"] = TARAYICILAR.exists() and any(TARAYICILAR.glob("chromium*"))
    bilgi["hazir"] = bilgi["ortam"] and bilgi["playwright"] and bilgi["chromium"]
    return bilgi


def kur() -> int:
    """Ortamı ve Chromium'u kurar. Sistem Python'una paket yüklemez."""
    if not _ortam_python().exists():
        print("Python ortamı oluşturuluyor...")
        venv.EnvBuilder(with_pip=True, clear=False).create(ORTAM)
    python = str(_ortam_python())
    print("Tarayıcı kitaplığı yükleniyor...")
    adimlar = [[python, "-m", "pip", "install", "--quiet", "--upgrade", "pip"],
               [python, "-m", "pip", "install", "--quiet", "-r", str(EV / "requirements.txt")]]
    for komut in adimlar:
        if subprocess.run(komut).returncode != 0:
            print("Paket kurulumu başarısız oldu.", file=sys.stderr)
            return 1
    print("Chromium indiriliyor (birkaç dakika sürebilir)...")
    ortam = dict(os.environ, PLAYWRIGHT_BROWSERS_PATH=str(TARAYICILAR))
    if subprocess.run([python, "-m", "playwright", "install", "chromium"], env=ortam).returncode != 0:
        print("Chromium indirilemedi.", file=sys.stderr)
        return 1
    print("Kurulum tamam.")
    return 0
