"""
Logik perniagaan PeribahasaLab (dipisahkan daripada view supaya mudah diuji):
  - peribahasa hari ini
  - carian ikut situasi (padanan kata kunci + stemming ringkas BM)
  - sistem kotak Leitner (ulang kaji berjarak)
  - penjana soalan latihan
  - ringkasan kemajuan & streak
"""
import random
import re
from collections import Counter
from datetime import timedelta

from django.db.models import Sum
from django.utils import timezone

from .models import Bookmark, Peribahasa, Progress, StudyDay, Theme

# ---------------------------------------------------------------- Leitner
LEITNER_DAYS = {1: 0, 2: 1, 3: 3, 4: 7, 5: 14}  # kotak -> hari sehingga ulang kaji
MAX_BOX = 5
MASTERED_BOX = 4  # kotak >= 4 dianggap "dikuasai"

STOPWORDS = set(
    """yang dan di ke dari untuk pada dengan ini itu atau saya aku kau kamu dia kami kita mereka
    adalah ada tidak tak nak mahu hendak akan telah sudah sedang lagi juga pun lah kah nya sangat
    amat sekali bila apabila kalau jika kerana sebab oleh agar supaya tetapi tapi namun serta para
    sebuah seorang suatu sama bagai seperti ibarat umpama bak macam""".split()
)

WORD_RE = re.compile(r"[A-Za-z]+(?:-[A-Za-z]+)*")


def published():
    return Peribahasa.objects.filter(is_published=True)


# ------------------------------------------------------------ hari ini
def daily_pick(day=None):
    """Peribahasa hari ini: sama untuk semua pengguna pada hari yang sama."""
    day = day or timezone.localdate()
    qs = published().order_by("id").prefetch_related("themes")
    count = qs.count()
    if count == 0:
        return None
    return qs[day.toordinal() % count]


# ---------------------------------------------------- carian ikut situasi
def stem(word):
    """Stemmer BM yang sangat ringkas (cukup untuk padanan kata kunci)."""
    w = word.lower()
    for particle in ("lah", "kah", "nya", "pun"):
        if w.endswith(particle) and len(w) - len(particle) >= 3:
            w = w[: -len(particle)]
            break
    for suffix in ("kan", "an", "i"):
        if w.endswith(suffix) and len(w) - len(suffix) >= 4:
            w = w[: -len(suffix)]
            break
    for prefix in ("meng", "meny", "men", "mem", "me", "peng", "peny", "pen", "pem", "pe",
                   "ber", "be", "per", "ter", "di", "ke", "se"):
        if w.startswith(prefix) and len(w) - len(prefix) >= 4:
            w = w[len(prefix):]
            break
    return w


def content_stems(text):
    return {
        stem(t)
        for t in WORD_RE.findall(text.lower())
        if t not in STOPWORDS and len(t) > 2
    }


def search_situation(query, limit=6):
    """
    Cadangkan peribahasa untuk satu situasi, contoh: 'kawan malas study'.
    Skor: frasa kata kunci penuh (+4), sebahagian (+1.5), kata dalam maksud/contoh (+0.5, maks 2).
    Pulangkan senarai (peribahasa, skor, kata_kunci_yang_sepadan).
    """
    q_stems = content_stems(query)
    if not q_stems:
        return []
    items = list(published().prefetch_related("themes"))
    # Kata kunci yang terlalu umum (muncul pada banyak peribahasa) diberi markah lebih rendah.
    df = Counter()
    for p in items:
        stems = set()
        for kw in p.keyword_list:
            stems |= content_stems(kw)
        df.update(stems)
    results = []
    for p in items:
        score, matched = 0.0, []
        for kw in p.keyword_list:
            k_stems = content_stems(kw)
            if not k_stems:
                continue
            if k_stems <= q_stems:
                score += 4.0 * min(1.0, 2.0 / max(1, min(df[s] for s in k_stems)))
                matched.append(kw)
            elif any(len(s) >= 4 and s in q_stems for s in k_stems):
                score += 1.5
                matched.append(kw)
        bag = content_stems(f"{p.text} {p.meaning} {p.example}")
        score += min(2.0, 0.5 * len(bag & q_stems))
        if score >= 2.0:
            results.append((p, round(score, 2), matched[:4]))
    results.sort(key=lambda r: (-r[1], r[0].text))
    return results[:limit]


# ------------------------------------------------------------- Leitner
def record_answer(user, peribahasa, correct):
    """Kemas kini kotak Leitner. Pulangkan Progress, atau None untuk tetamu."""
    if not getattr(user, "is_authenticated", False):
        return None
    today = timezone.localdate()
    prog, _ = Progress.objects.get_or_create(user=user, peribahasa=peribahasa)
    if correct:
        prog.correct_count += 1
        prog.box = min(prog.box + 1, MAX_BOX)
    else:
        prog.wrong_count += 1
        prog.box = 1
    prog.last_reviewed = timezone.now()
    prog.next_due = today + timedelta(days=LEITNER_DAYS[prog.box])
    prog.save()
    StudyDay.objects.get_or_create(user=user, date=today)
    return prog


def current_streak(user):
    if not getattr(user, "is_authenticated", False):
        return 0
    dates = set(StudyDay.objects.filter(user=user).values_list("date", flat=True))
    today = timezone.localdate()
    day = today if today in dates else today - timedelta(days=1)
    streak = 0
    while day in dates:
        streak += 1
        day -= timedelta(days=1)
    return streak


def flashcard_queue(user, limit=10):
    """Kad yang perlu diulang kaji dahulu, kemudian kad baharu. Pulangkan ([(p, box)], due_count)."""
    base = published().prefetch_related("themes")
    if not getattr(user, "is_authenticated", False):
        pool = list(base)
        random.shuffle(pool)
        return [(p, 0) for p in pool[:limit]], 0
    today = timezone.localdate()
    due_qs = Progress.objects.filter(
        user=user, next_due__lte=today, peribahasa__is_published=True
    ).select_related("peribahasa")
    due_count = due_qs.count()
    cards = [(pr.peribahasa, pr.box) for pr in due_qs.order_by("box", "next_due")[:limit]]
    need = limit - len(cards)
    if need > 0:
        seen = Progress.objects.filter(user=user).values_list("peribahasa_id", flat=True)
        fresh = list(base.exclude(id__in=list(seen)))
        random.shuffle(fresh)
        cards += [(p, 0) for p in fresh[:need]]
    return cards, due_count


def bookmark_ids(user):
    if not getattr(user, "is_authenticated", False):
        return None
    return set(Bookmark.objects.filter(user=user).values_list("peribahasa_id", flat=True))


# ------------------------------------------------------- soalan latihan
def _sample(n):
    items = list(published())
    random.shuffle(items)
    return items[:n]


def build_match(n=5):
    items = _sample(n)
    meanings = [{"id": p.id, "meaning": p.meaning} for p in items]
    random.shuffle(meanings)
    return {
        "mode": "padan",
        "pairs": [{"id": p.id, "text": p.text, "emoji": p.emoji} for p in items],
        "meanings": meanings,
    }


def _content_words(text):
    return [w for w in WORD_RE.findall(text) if len(w) >= 5 and w.lower() not in STOPWORDS]


def build_fill(n=6):
    pool = list(published())
    vocab = sorted({w.lower() for p in pool for w in _content_words(p.text)})
    random.shuffle(pool)
    questions = []
    for p in pool:
        words = _content_words(p.text)
        if not words:
            continue
        answer = random.choice(words)
        masked = re.sub(r"\b" + re.escape(answer) + r"\b", "_____", p.text, count=1)
        in_text = {w.lower() for w in WORD_RE.findall(p.text)}
        distractors = [w for w in vocab if w not in in_text]
        if len(distractors) < 3:
            continue
        options = random.sample(distractors, 3) + [answer.lower()]
        random.shuffle(options)
        questions.append({
            "id": p.id, "masked": masked, "options": options,
            "answer": answer.lower(), "text": p.text, "meaning": p.meaning, "emoji": p.emoji,
        })
        if len(questions) >= n:
            break
    return {"mode": "lengkap", "questions": questions}


def build_context(n=6):
    pool = [p for p in published() if p.example and p.text.lower() in p.example.lower()]
    random.shuffle(pool)
    everyone = list(published())
    questions = []
    for p in pool[:n]:
        sentence = re.sub(re.escape(p.text), "_____", p.example, count=1, flags=re.IGNORECASE)
        same_type = [x for x in everyone if x.id != p.id and x.type == p.type]
        others = [x for x in everyone if x.id != p.id and x.type != p.type]
        random.shuffle(same_type)
        random.shuffle(others)
        picks = (same_type + others)[:3]
        options = [{"id": x.id, "text": x.text} for x in picks] + [{"id": p.id, "text": p.text}]
        random.shuffle(options)
        questions.append({
            "id": p.id, "sentence": sentence, "options": options, "answer": p.id,
            "text": p.text, "meaning": p.meaning, "emoji": p.emoji,
        })
    return {"mode": "ayat", "questions": questions}


PRACTICE_BUILDERS = {"padan": build_match, "lengkap": build_fill, "ayat": build_context}


# -------------------------------------------------------- ringkasan
def progress_summary(user):
    today = timezone.localdate()
    total = published().count()
    progs = Progress.objects.filter(user=user, peribahasa__is_published=True)
    agg = progs.aggregate(c=Sum("correct_count"), w=Sum("wrong_count"))
    correct, wrong = agg["c"] or 0, agg["w"] or 0
    accuracy = round(100 * correct / (correct + wrong)) if (correct + wrong) else None

    themes = []
    for t in Theme.objects.all():
        t_total = t.peribahasa.filter(is_published=True).count()
        if not t_total:
            continue
        themes.append({
            "slug": t.slug, "name": t.name, "emoji": t.emoji, "total": t_total,
            "mastered": progs.filter(peribahasa__themes=t, box__gte=MASTERED_BOX).count(),
        })

    active = set(StudyDay.objects.filter(user=user, date__gte=today - timedelta(days=13))
                 .values_list("date", flat=True))
    days = [
        {"date": (today - timedelta(days=i)).isoformat(), "active": (today - timedelta(days=i)) in active}
        for i in range(13, -1, -1)
    ]
    return {
        "total": total,
        "seen": progs.count(),
        "mastered": progs.filter(box__gte=MASTERED_BOX).count(),
        "due": progs.filter(next_due__lte=today).count(),
        "accuracy": accuracy,
        "streak": current_streak(user),
        "boxes": {str(i): progs.filter(box=i).count() for i in range(1, MAX_BOX + 1)},
        "themes": themes,
        "days": days,
    }
