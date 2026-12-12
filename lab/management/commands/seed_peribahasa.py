from django.core.management.base import BaseCommand

from lab import importer
from lab.models import Peribahasa


class Command(BaseCommand):
    help = "Masukkan tema dan peribahasa (JSON atau CSV). Tanpa --file, guna data terbina dalam."

    def add_arguments(self, parser):
        parser.add_argument("--file", help="Laluan fail .json atau .csv peribahasa")
        parser.add_argument("--themes-file", help="Laluan themes.json (pilihan)")
        parser.add_argument(
            "--if-empty", action="store_true",
            help="Hanya jalan jika belum ada peribahasa (selamat untuk Docker entrypoint)",
        )

    def handle(self, *args, **opts):
        if opts["if_empty"] and Peribahasa.objects.exists():
            self.stdout.write("Data sudah ada, langkau seed.")
            return
        themes_path = opts["themes_file"] or importer.DATA_DIR / "themes.json"
        data_path = opts["file"] or importer.DATA_DIR / "peribahasa.json"
        if not opts["file"] or opts["themes_file"]:
            try:
                n = importer.import_themes(importer.load_file(themes_path))
                self.stdout.write(f"Tema: {n}")
            except FileNotFoundError:
                self.stdout.write(self.style.WARNING("themes.json tiada, langkau."))
        created, updated = importer.import_peribahasa(importer.load_file(data_path))
        self.stdout.write(self.style.SUCCESS(f"Peribahasa: {created} baharu, {updated} dikemas kini."))
