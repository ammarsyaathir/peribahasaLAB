from django.conf import settings
from django.db import models
from django.utils import timezone


class Theme(models.Model):
    """Tema peribahasa (contoh: Kesabaran, Kerjasama)."""

    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(unique=True)
    emoji = models.CharField(max_length=8, default="📜")
    description = models.CharField(max_length=160, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Peribahasa(models.Model):
    class Type(models.TextChoices):
        PERUMPAMAAN = "perumpamaan", "Perumpamaan"
        PEPATAH = "pepatah", "Pepatah"
        BIDALAN = "bidalan", "Bidalan"
        SIMPULAN = "simpulan", "Simpulan Bahasa"

    text = models.CharField("Peribahasa", max_length=255, unique=True)
    type = models.CharField("Jenis", max_length=20, choices=Type.choices, default=Type.PEPATAH)
    meaning = models.TextField("Maksud")
    literal = models.TextField("Gambaran / makna harfiah", blank=True)
    example = models.TextField("Contoh ayat", blank=True)
    keywords = models.CharField(
        "Kata kunci situasi",
        max_length=255,
        blank=True,
        help_text="Perkataan situasi dipisahkan koma. Digunakan oleh carian ikut situasi.",
    )
    difficulty = models.PositiveSmallIntegerField(
        "Tahap", choices=[(1, "Mudah"), (2, "Sederhana"), (3, "Sukar")], default=1
    )
    emoji = models.CharField(max_length=8, default="📜")
    image_url = models.URLField("URL gambar (pilihan)", blank=True)
    themes = models.ManyToManyField(Theme, related_name="peribahasa", blank=True)
    is_published = models.BooleanField("Terbit", default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["text"]
        verbose_name_plural = "peribahasa"

    def __str__(self):
        return self.text

    @property
    def keyword_list(self):
        return [k.strip() for k in self.keywords.split(",") if k.strip()]


class Progress(models.Model):
    """Kemajuan pengguna untuk satu peribahasa (sistem kotak Leitner 1-5)."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="progress")
    peribahasa = models.ForeignKey(Peribahasa, on_delete=models.CASCADE, related_name="progress")
    box = models.PositiveSmallIntegerField(default=1)
    correct_count = models.PositiveIntegerField(default=0)
    wrong_count = models.PositiveIntegerField(default=0)
    last_reviewed = models.DateTimeField(null=True, blank=True)
    next_due = models.DateField(default=timezone.localdate)

    class Meta:
        unique_together = ("user", "peribahasa")
        indexes = [models.Index(fields=["user", "next_due"])]

    def __str__(self):
        return f"{self.user} · {self.peribahasa} · kotak {self.box}"


class Bookmark(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookmarks")
    peribahasa = models.ForeignKey(Peribahasa, on_delete=models.CASCADE, related_name="bookmarks")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "peribahasa")
        ordering = ["-created_at"]


class StudyDay(models.Model):
    """Satu rekod bagi setiap hari pengguna belajar (untuk streak)."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="study_days")
    date = models.DateField(default=timezone.localdate)

    class Meta:
        unique_together = ("user", "date")
        ordering = ["-date"]


class Suggestion(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Menunggu"
        APPROVED = "approved", "Diluluskan"
        REJECTED = "rejected", "Ditolak"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="suggestions")
    text = models.CharField(max_length=255)
    meaning = models.TextField()
    example = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    admin_note = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.text} ({self.get_status_display()})"
