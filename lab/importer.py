"""Import tema & peribahasa daripada JSON atau CSV (digunakan oleh `seed_peribahasa`)."""
import csv
import json
from pathlib import Path

from django.utils.text import slugify

from .models import Peribahasa, Theme

DATA_DIR = Path(__file__).resolve().parent / "data"
VALID_TYPES = {c[0] for c in Peribahasa.Type.choices}


def load_file(path):
    path = Path(path)
    if path.suffix.lower() == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            r["themes"] = [t.strip() for t in (r.get("themes") or "").replace(",", ";").split(";") if t.strip()]
        return rows
    return json.loads(path.read_text(encoding="utf-8"))


def import_themes(items):
    for t in items:
        Theme.objects.update_or_create(
            slug=t["slug"],
            defaults={"name": t["name"], "emoji": t.get("emoji", "📜"), "description": t.get("description", "")},
        )
    return len(items)


def _resolve_theme(label):
    theme = Theme.objects.filter(slug=label).first() or Theme.objects.filter(name__iexact=label).first()
    if theme:
        return theme
    return Theme.objects.create(name=label, slug=slugify(label) or "tema")


def import_peribahasa(items):
    created = updated = 0
    for it in items:
        text = (it.get("text") or "").strip()
        if not text or not (it.get("meaning") or "").strip():
            continue
        typ = (it.get("type") or "pepatah").strip().lower()
        try:
            difficulty = min(3, max(1, int(it.get("difficulty") or 1)))
        except ValueError:
            difficulty = 1
        obj, was_created = Peribahasa.objects.update_or_create(
            text=text,
            defaults={
                "type": typ if typ in VALID_TYPES else "pepatah",
                "meaning": it["meaning"].strip(),
                "literal": (it.get("literal") or "").strip(),
                "example": (it.get("example") or "").strip(),
                "keywords": (it.get("keywords") or "").strip(),
                "difficulty": difficulty,
                "emoji": (it.get("emoji") or "📜").strip() or "📜",
                "is_published": True,
            },
        )
        obj.themes.set([_resolve_theme(t) for t in (it.get("themes") or [])])
        created += was_created
        updated += not was_created
    return created, updated
