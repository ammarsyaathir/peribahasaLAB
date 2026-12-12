from django.urls import path

from . import views as v

urlpatterns = [
    path("", v.HomeView.as_view(), name="home"),
    path("jelajah/", v.ExploreView.as_view(), name="explore"),
    path("situasi/", v.SituasiView.as_view(), name="situasi"),
    path("latihan/", v.LearnView.as_view(), name="learn"),
    path("kemajuan/", v.ProgressView.as_view(), name="progress"),
    path("simpanan/", v.BookmarksView.as_view(), name="bookmarks"),
    path("cadang/", v.SuggestView.as_view(), name="suggest"),
    path("tentang/", v.AboutView.as_view(), name="about"),
    path("p/<int:pk>/", v.PeribahasaDetailView.as_view(), name="detail"),
    path("daftar/", v.register, name="register"),
    path("offline/", v.OfflineView.as_view(), name="offline"),
    path("sw.js", v.ServiceWorkerView.as_view(), name="sw"),
    path("manifest.webmanifest", v.ManifestView.as_view(), name="manifest"),
]
