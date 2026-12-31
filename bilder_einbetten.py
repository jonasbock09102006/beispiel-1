"""Lädt die Bilder von btb-bock.de und bettet sie in den Entwurf ein.
Aufruf im selben Ordner wie die HTML-Datei:  python bilder_einbetten.py
"""
import base64
import re
import urllib.request
from pathlib import Path

ordner = Path(__file__).resolve().parent
quelle = ordner / "btb-bock-entwurf.html"
ziel = ordner / "btb-bock-entwurf-mit-bildern.html"

html = quelle.read_text(encoding="utf-8")
urls = sorted(set(re.findall(r'src="(https://www\.btb-bock\.de/[^"]+)"', html)))
fehler = 0

for url in urls:
    try:
        anfrage = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(anfrage, timeout=30) as antwort:
            typ = antwort.headers.get_content_type()
            if not typ.startswith("image/"):
                raise ValueError(f"kein Bild, sondern {typ}")
            daten = base64.b64encode(antwort.read()).decode("ascii")
        html = html.replace(f'src="{url}"', f'src="data:{typ};base64,{daten}"')
        print("OK     ", url)
    except Exception as e:
        fehler += 1
        print("FEHLER ", url, "-", e)

ziel.write_text(html, encoding="utf-8")
print(f"\n{len(urls) - fehler} von {len(urls)} Bildern eingebettet: {ziel.name}")
