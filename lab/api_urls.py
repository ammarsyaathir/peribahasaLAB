from django.urls import path

from . import api_views as v

urlpatterns = [
    path("", v.api_index, name="api-index"),
    path("peribahasa/", v.PeribahasaList.as_view(), name="api-peribahasa-list"),
    path("peribahasa/<int:pk>/", v.PeribahasaDetail.as_view(), name="api-peribahasa-detail"),
    path("daily/", v.daily, name="api-daily"),
    path("themes/", v.ThemeList.as_view(), name="api-themes"),
    path("situasi/", v.situasi, name="api-situasi"),
    path("practice/answer/", v.practice_answer, name="api-practice-answer"),
    path("practice/<str:mode>/", v.practice, name="api-practice"),
    path("flashcards/", v.flashcards, name="api-flashcards"),
    path("flashcards/review/", v.flashcards_review, name="api-flashcards-review"),
    path("bookmarks/", v.BookmarkList.as_view(), name="api-bookmarks"),
    path("bookmarks/toggle/", v.bookmarks_toggle, name="api-bookmarks-toggle"),
    path("progress/", v.progress, name="api-progress"),
    path("suggestions/", v.SuggestionListCreate.as_view(), name="api-suggestions"),
]
