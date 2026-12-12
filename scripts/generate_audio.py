"""Jana audio Bahasa Melayu untuk setiap peribahasa, satu folder bagi setiap suara.

    pip install edge-tts gTTS
    python scripts/generate_audio.py --set yasmin    # Microsoft neural, perempuan
    python scripts/generate_audio.py --set osman     # Microsoft neural, lelaki
    python scripts/generate_audio.py --set google    # Google, perempuan (jika Microsoft disekat)

    # ElevenLabs (letak kunci dalam persekitaran, JANGAN dalam chat atau repo):
    export ELEVENLABS_API_KEY=...        # Windows PowerShell: $env:ELEVENLABS_API_KEY="..."
    export ELEVENLABS_VOICE_ID=...       # ID suara dari perpustakaan suara ElevenLabs
    python scripts/generate_audio.py --set elevenlabs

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
    "elevenlabs": ("eleven", None),
}


def slug(text: str) -> str:
    # Mesti sama dengan slug() dalam lab/static/lab/js/app.js
    return re.sub(r"(^-|-$)", "", re.sub(r"[^a-z0-9]+", "-", text.lower()))


def eleven_save(text, f):
    import os, urllib.request
    key, vid = os.environ.get("ELEVENLABS_API_KEY"), os.environ.get("ELEVENLABS_VOICE_ID")
    if not key or not vid:
        raise SystemExit("Tetapkan ELEVENLABS_API_KEY dan ELEVENLABS_VOICE_ID dahulu.")
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_64",
        data=json.dumps({"text": text, "model_id": "eleven_multilingual_v2",
                         "language_code": "ms"}).encode("utf-8"),
        headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        f.write_bytes(r.read())


async def make(engine, voice, rate, text, f):
    if engine == "edge":
        import edge_tts
        await edge_tts.Communicate(text, voice, rate=rate).save(str(f))
    elif engine == "eleven":
        await asyncio.to_thread(eleven_save, text, f)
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
            except SystemExit:
                raise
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
