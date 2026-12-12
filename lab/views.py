"""View halaman web (templat). Data dinamik diambil oleh JavaScript melalui /api/."""
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q
from django.shortcuts import redirect, render
from django.views.generic import DetailView, TemplateView

from . import services
from .models import Peribahasa, Theme
from .serializers import PeribahasaSerializer


def _themes():
    return Theme.objects.annotate(
        count=Count("peribahasa", filter=Q(peribahasa__is_published=True))
    ).order_by("name")


class HomeView(TemplateView):
    template_name = "lab/home.html"

    def get_context_data(self, **kw):
        c = super().get_context_data(**kw)
        daily = services.daily_pick()
        c["daily_data"] = (
            PeribahasaSerializer(daily, context={"bookmark_ids": services.bookmark_ids(self.request.user)}).data
            if daily else None
        )
        c["themes"] = _themes()
        c["total"] = Peribahasa.objects.filter(is_published=True).count()
        c["streak"] = services.current_streak(self.request.user)
        c["examples"] = ["kawan malas study", "gagal peperiksaan", "orang sombong", "kerja berpasukan", "nak jimat duit"]
        return c


class ExploreView(TemplateView):
    template_name = "lab/explore.html"

    def get_context_data(self, **kw):
        c = super().get_context_data(**kw)
        c["themes"] = _themes()
        c["types"] = Peribahasa.Type.choices
        return c


class SituasiView(TemplateView):
    template_name = "lab/situasi.html"

    def get_context_data(self, **kw):
        c = super().get_context_data(**kw)
        c["examples"] = [
            "kawan malas study", "gagal peperiksaan", "orang sombong selepas berjaya",
            "kerja berkumpulan tak adil", "nak jimat duit", "tertipu dengan penipu",
        ]
        return c


class LearnView(TemplateView):
    template_name = "lab/learn.html"

    def get_context_data(self, **kw):
        c = super().get_context_data(**kw)
        mode = self.request.GET.get("mode", "kad")
        c["mode"] = mode if mode in {"kad", "padan", "lengkap", "ayat"} else "kad"
        return c


class ProgressView(LoginRequiredMixin, TemplateView):
    template_name = "lab/progress.html"


class BookmarksView(LoginRequiredMixin, TemplateView):
    template_name = "lab/bookmarks.html"


class SuggestView(LoginRequiredMixin, TemplateView):
    template_name = "lab/suggest.html"


class AboutView(TemplateView):
    template_name = "lab/about.html"


class OfflineView(TemplateView):
    template_name = "lab/offline.html"


class PeribahasaDetailView(DetailView):
    template_name = "lab/detail.html"
    context_object_name = "p"

    def get_queryset(self):
        return Peribahasa.objects.filter(is_published=True).prefetch_related("themes")

    def get_context_data(self, **kw):
        c = super().get_context_data(**kw)
        p = self.object
        ids = services.bookmark_ids(self.request.user)
        c["is_bookmarked"] = bool(ids) and p.id in ids
        c["related"] = (
            Peribahasa.objects.filter(is_published=True, themes__in=p.themes.all())
            .exclude(pk=p.pk).distinct().order_by("?")[:4]
        )
        return c


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect(request.GET.get("next") or "home")
    return render(request, "registration/register.html", {"form": form})


class ServiceWorkerView(TemplateView):
    template_name = "lab/sw.js"
    content_type = "application/javascript"

    def render_to_response(self, context, **kw):
        resp = super().render_to_response(context, **kw)
        resp["Service-Worker-Allowed"] = "/"
        resp["Cache-Control"] = "no-cache"
        return resp


class ManifestView(TemplateView):
    template_name = "lab/manifest.webmanifest"
    content_type = "application/manifest+json"
