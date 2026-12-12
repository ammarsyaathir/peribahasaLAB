"""Jana audio Bahasa Melayu sebenar (suara neural ms-MY) untuk setiap peribahasa.

Jalankan SEKALI di komputer yang ada internet (laptop atau VM), kemudian commit fail mp3:

    pip install edge-tts
    python scripts/generate_audio.py            # suara perempuan (Yasmin)
    python scripts/generate_audio.py --voice ms-MY-OsmanNeural   # suara lelaki

Fail disimpan di lab/static/lab/audio/<slug>.mp3. Aplikasi memainkan fail ini dahulu;
jika tiada, ia guna suara peranti (Web Speech API).
"""
import argparse, asyncio, json, re
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "lab" / "data" / "peribahasa.json"
OUT = ROOT / "lab" / "static" / "lab" / "audio"


def slug(text: str) -> str:
    # Mesti sama dengan slug() dalam lab/static/lab/js/app.js
    return re.sub(r"(^-|-$)", "", re.sub(r"[^a-z0-9]+", "-", text.lower()))


async def main(voice: str, rate: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    items = json.loads(DATA.read_text(encoding="utf-8"))
    for i, p in enumerate(items, 1):
        f = OUT / f"{slug(p['text'])}.mp3"
        if f.exists():
            continue
        await edge_tts.Communicate(p["text"], voice, rate=rate).save(str(f))
        print(f"[{i}/{len(items)}] {f.name}")
    print("Siap. Commit lab/static/lab/audio/ dan bina semula Docker.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", default="ms-MY-YasminNeural")
    ap.add_argument("--rate", default="-10%")
    a = ap.parse_args()
    asyncio.run(main(a.voice, a.rate))
