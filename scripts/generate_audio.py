"""Jana audio Bahasa Melayu sebenar (suara neural ms-MY) untuk setiap peribahasa.

Jalankan SEKALI di komputer yang ada internet (laptop atau VM), kemudian commit fail mp3:

    pip install edge-tts gTTS
    python scripts/generate_audio.py --engine gtts   # jika edge disekat
    python scripts/generate_audio.py            # suara perempuan (Yasmin)
    python scripts/generate_audio.py --voice ms-MY-OsmanNeural   # suara lelaki

Fail disimpan di lab/static/lab/audio/<slug>.mp3. Aplikasi memainkan fail ini dahulu;
jika tiada, ia guna suara peranti (Web Speech API).
"""
import argparse, asyncio, json, re
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "lab" / "data" / "peribahasa.json"
OUT = ROOT / "lab" / "static" / "lab" / "audio"


def slug(text: str) -> str:
    # Mesti sama dengan slug() dalam lab/static/lab/js/app.js
    return re.sub(r"(^-|-$)", "", re.sub(r"[^a-z0-9]+", "-", text.lower()))


async def make_edge(text, f, voice, rate):
    import edge_tts
    await edge_tts.Communicate(text, voice, rate=rate).save(str(f))


async def make_gtts(text, f):
    from gtts import gTTS
    await asyncio.to_thread(lambda: gTTS(text, lang="ms", tld="com.my").save(str(f)))


async def main(engine: str, voice: str, rate: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    items = json.loads(DATA.read_text(encoding="utf-8"))
    for i, p in enumerate(items, 1):
        f = OUT / f"{slug(p['text'])}.mp3"
        if f.exists():
            continue
        for attempt in range(4):
            try:
                if engine == "edge":
                    await make_edge(p["text"], f, voice, rate)
                else:
                    await make_gtts(p["text"], f)
                break
            except Exception as e:  # cuba semula
                f.unlink(missing_ok=True)
                if attempt == 3:
                    raise SystemExit(f"Gagal pada '{p['text']}': {e}")
                await asyncio.sleep(2 * (attempt + 1))
        print(f"[{i}/{len(items)}] {f.name}")
        await asyncio.sleep(0.4)
    print("Siap. Commit lab/static/lab/audio/ dan bina semula Docker.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", choices=["edge", "gtts"], default="edge")
    ap.add_argument("--voice", default="ms-MY-YasminNeural")
    ap.add_argument("--rate", default="-10%")
    a = ap.parse_args()
    asyncio.run(main(a.engine, a.voice, a.rate))
