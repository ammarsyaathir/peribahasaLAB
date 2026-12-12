"""Jana audio Bahasa Melayu untuk setiap peribahasa, satu folder bagi setiap suara.

    pip install edge-tts gTTS
    python scripts/generate_audio.py --set yasmin    # Microsoft neural, perempuan
    python scripts/generate_audio.py --set osman     # Microsoft neural, lelaki
    python scripts/generate_audio.py --set google    # Google, perempuan (jika Microsoft disekat)

Hasil: lab/static/lab/audio/<set>/<slug>.mp3 . Jana seberapa banyak set yang mahu;
pengguna memilih suara dalam aplikasi. Set yang tiada fail akan jatuh ke suara peranti.
"""
import argparse, asyncio, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "lab" / "data" / "peribahasa.json"
OUT = ROOT / "lab" / "static" / "lab" / "audio"

SETS = {
    "yasmin": ("edge", "ms-MY-YasminNeural"),
    "osman": ("edge", "ms-MY-OsmanNeural"),
    "google": ("gtts", None),
}


def slug(text: str) -> str:
    # Mesti sama dengan slug() dalam lab/static/lab/js/app.js
    return re.sub(r"(^-|-$)", "", re.sub(r"[^a-z0-9]+", "-", text.lower()))


async def make(engine, voice, rate, text, f):
    if engine == "edge":
        import edge_tts
        await edge_tts.Communicate(text, voice, rate=rate).save(str(f))
    else:
        from gtts import gTTS
        await asyncio.to_thread(lambda: gTTS(text, lang="ms", tld="com.my").save(str(f)))


async def main(name: str, rate: str) -> None:
    engine, voice = SETS[name]
    out = OUT / name
    out.mkdir(parents=True, exist_ok=True)
    items = json.loads(DATA.read_text(encoding="utf-8"))
    for i, p in enumerate(items, 1):
        f = out / f"{slug(p['text'])}.mp3"
        if f.exists():
            continue
        for attempt in range(4):
            try:
                await make(engine, voice, rate, p["text"], f)
                break
            except Exception as e:
                f.unlink(missing_ok=True)
                if attempt == 3:
                    raise SystemExit(f"Gagal pada '{p['text']}': {e}")
                await asyncio.sleep(2 * (attempt + 1))
        print(f"[{i}/{len(items)}] {name}/{f.name}")
        await asyncio.sleep(0.4)
    print(f"Siap set '{name}'. Commit lab/static/lab/audio/ dan bina semula Docker.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=list(SETS), default="yasmin")
    ap.add_argument("--rate", default="-10%")
    a = ap.parse_args()
    asyncio.run(main(a.set, a.rate))
