"""REST API PeribahasaLab (JSON). Pengesahan melalui sesi Django + CSRF."""
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.reverse import reverse

from . import services
from .models import Bookmark, Peribahasa, Suggestion, Theme
from .serializers import (
    AnswerSerializer, PeribahasaSerializer, ReviewSerializer,
    SuggestionSerializer, ThemeSerializer,
)


def ctx(request):
    return {"request": request, "bookmark_ids": services.bookmark_ids(request.user)}


def progress_payload(user, prog):
    if prog is None:
        return {"saved": False}
    return {
        "saved": True, "box": prog.box, "next_due": prog.next_due.isoformat(),
        "streak": services.current_streak(user),
    }


@api_view(["GET"])
def api_index(request):
    r = request
    return Response({
        "name": "PeribahasaLab API", "version": "1.0",
        "endpoints": {
            "peribahasa": reverse("api-peribahasa-list", request=r),
            "daily": reverse("api-daily", request=r),
            "themes": reverse("api-themes", request=r),
            "situasi": reverse("api-situasi", request=r) + "?q=kawan malas study",
            "practice": reverse("api-practice", args=["padan"], request=r),
            "practice_answer": reverse("api-practice-answer", request=r),
            "flashcards": reverse("api-flashcards", request=r),
            "flashcards_review": reverse("api-flashcards-review", request=r),
            "bookmarks": reverse("api-bookmarks", request=r),
            "bookmarks_toggle": reverse("api-bookmarks-toggle", request=r),
            "progress": reverse("api-progress", request=r),
            "suggestions": reverse("api-suggestions", request=r),
        },
    })


class PeribahasaList(generics.ListAPIView):
    """GET /api/peribahasa/?q=&theme=&type=&difficulty=&bookmarked=1&page="""
    serializer_class = PeribahasaSerializer

    def get_serializer_context(self):
        return ctx(self.request)

    def get_queryset(self):
        p = self.request.query_params
        qs = Peribahasa.objects.filter(is_published=True).prefetch_related("themes")
        q = (p.get("q") or "").strip()
        if q:
            qs = qs.filter(
                Q(text__icontains=q) | Q(meaning__icontains=q)
                | Q(example__icontains=q) | Q(keywords__icontains=q)
            )
        if p.get("theme"):
            qs = qs.filter(themes__slug=p["theme"])
        if p.get("type") in {c[0] for c in Peribahasa.Type.choices}:
            qs = qs.filter(type=p["type"])
        if (p.get("difficulty") or "").isdigit():
            qs = qs.filter(difficulty=int(p["difficulty"]))
        if p.get("bookmarked") in ("1", "true"):
            if not self.request.user.is_authenticated:
                return qs.none()
            qs = qs.filter(bookmarks__user=self.request.user)
        return qs.distinct().order_by("text")


class PeribahasaDetail(generics.RetrieveAPIView):
    serializer_class = PeribahasaSerializer
    queryset = Peribahasa.objects.filter(is_published=True).prefetch_related("themes")

    def get_serializer_context(self):
        return ctx(self.request)


@api_view(["GET"])
def daily(request):
    p = services.daily_pick()
    if p is None:
        return Response({"detail": "Tiada peribahasa."}, status=404)
    data = PeribahasaSerializer(p, context=ctx(request)).data
    return Response({"date": timezone.localdate().isoformat(), "peribahasa": data})


class ThemeList(generics.ListAPIView):
    serializer_class = ThemeSerializer
    pagination_class = None
    queryset = Theme.objects.annotate(
        count=Count("peribahasa", filter=Q(peribahasa__is_published=True))
    ).order_by("name")


@api_view(["GET"])
def situasi(request):
    """GET /api/situasi/?q=kawan malas study -> peribahasa yang sesuai + sebab."""
    q = (request.query_params.get("q") or "").strip()
    if len(q) < 3:
        return Response({"detail": "Taip sekurang-kurangnya 3 huruf."}, status=400)
    c = ctx(request)
    results = []
    for p, score, matched in services.search_situation(q):
        item = PeribahasaSerializer(p, context=c).data
        item["score"] = score
        item["matched"] = matched
        results.append(item)
    return Response({"query": q, "count": len(results), "results": results})


@api_view(["GET"])
def practice(request, mode):
    """GET /api/practice/<padan|lengkap|ayat>/?n=5"""
    builder = services.PRACTICE_BUILDERS.get(mode)
    if builder is None:
        return Response({"detail": "Mod tidak wujud."}, status=404)
    try:
        n = int(request.query_params.get("n", 5))
    except ValueError:
        n = 5
    n = max(3, min(n, 8))
    return Response(builder(n))


@api_view(["POST"])
def practice_answer(request):
    """POST {id, correct, mode}. Tetamu: tidak disimpan (saved=false)."""
    s = AnswerSerializer(data=request.data)
    s.is_valid(raise_exception=True)
    p = get_object_or_404(Peribahasa, pk=s.validated_data["id"], is_published=True)
    prog = services.record_answer(request.user, p, s.validated_data["correct"])
    return Response(progress_payload(request.user, prog))


@api_view(["GET"])
def flashcards(request):
    try:
        limit = max(1, min(int(request.query_params.get("n", 10)), 20))
    except ValueError:
        limit = 10
    cards, due = services.flashcard_queue(request.user, limit)
    c = ctx(request)
    out = []
    for p, box in cards:
        item = PeribahasaSerializer(p, context=c).data
        item["box"] = box  # 0 = kad baharu
        out.append(item)
    return Response({"due_count": due, "count": len(out), "cards": out, "guest": not request.user.is_authenticated})


@api_view(["POST"])
def flashcards_review(request):
    s = ReviewSerializer(data=request.data)
    s.is_valid(raise_exception=True)
    p = get_object_or_404(Peribahasa, pk=s.validated_data["id"], is_published=True)
    prog = services.record_answer(request.user, p, s.validated_data["known"])
    return Response(progress_payload(request.user, prog))


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def bookmarks_toggle(request):
    pk = request.data.get("id")
    p = get_object_or_404(Peribahasa, pk=pk, is_published=True)
    obj, created = Bookmark.objects.get_or_create(user=request.user, peribahasa=p)
    if not created:
        obj.delete()
    return Response({"bookmarked": created, "id": p.id})


class BookmarkList(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = PeribahasaSerializer

    def get_serializer_context(self):
        return ctx(self.request)

    def get_queryset(self):
        return (Peribahasa.objects.filter(is_published=True, bookmarks__user=self.request.user)
                .prefetch_related("themes").order_by("-bookmarks__created_at"))


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def progress(request):
    return Response(services.progress_summary(request.user))


class SuggestionListCreate(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = SuggestionSerializer
    pagination_class = None

    def get_queryset(self):
        return Suggestion.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
