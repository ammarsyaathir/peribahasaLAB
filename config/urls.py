from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "PeribahasaLab Admin"
admin.site.site_title = "PeribahasaLab"
admin.site.index_title = "Urus peribahasa, tema dan cadangan"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("api/", include("lab.api_urls")),
    path("", include("lab.urls")),
]
