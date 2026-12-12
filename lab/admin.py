from django.contrib import admin, messages

from .models import Bookmark, Peribahasa, Progress, StudyDay, Suggestion, Theme


@admin.register(Theme)
class ThemeAdmin(admin.ModelAdmin):
    list_display = ("emoji", "name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Peribahasa)
class PeribahasaAdmin(admin.ModelAdmin):
    list_display = ("text", "type", "difficulty", "is_published", "updated_at")
    list_filter = ("type", "difficulty", "is_published", "themes")
    search_fields = ("text", "meaning", "example", "keywords")
    filter_horizontal = ("themes",)
    actions = ["publish", "unpublish"]

    @admin.action(description="Terbitkan peribahasa terpilih")
    def publish(self, request, queryset):
        n = queryset.update(is_published=True)
        self.message_user(request, f"{n} peribahasa diterbitkan.", messages.SUCCESS)

    @admin.action(description="Nyahterbit peribahasa terpilih")
    def unpublish(self, request, queryset):
        n = queryset.update(is_published=False)
        self.message_user(request, f"{n} peribahasa dinyahterbit.", messages.WARNING)


@admin.register(Suggestion)
class SuggestionAdmin(admin.ModelAdmin):
    list_display = ("text", "user", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("text", "meaning", "user__username")
    actions = ["approve", "reject"]

    @admin.action(description="Lulus (cipta draf peribahasa, belum diterbitkan)")
    def approve(self, request, queryset):
        count = 0
        for s in queryset.filter(status=Suggestion.Status.PENDING):
            Peribahasa.objects.get_or_create(
                text=s.text,
                defaults={"meaning": s.meaning, "example": s.example, "is_published": False},
            )
            s.status = Suggestion.Status.APPROVED
            s.save(update_fields=["status"])
            count += 1
        self.message_user(
            request,
            f"{count} cadangan diluluskan. Semak draf di Peribahasa, lengkapkan tema dan terbitkan.",
            messages.SUCCESS,
        )

    @admin.action(description="Tolak cadangan terpilih")
    def reject(self, request, queryset):
        n = queryset.filter(status=Suggestion.Status.PENDING).update(status=Suggestion.Status.REJECTED)
        self.message_user(request, f"{n} cadangan ditolak.", messages.WARNING)


admin.site.register(Progress)
admin.site.register(Bookmark)
admin.site.register(StudyDay)
