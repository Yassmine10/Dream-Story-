import json
import shutil
import tempfile
from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.files.storage import default_storage
from django.core.management import BaseCommand, call_command

from shop.models import Product


class Command(BaseCommand):
    help = "Importe une seule fois le catalogue public initial dans une base vide."

    def handle(self, *args, **options):
        if Product.objects.exists():
            self.stdout.write("Catalogue déjà présent, aucune donnée modifiée.")
            return

        fixture = Path(__file__).resolve().parents[2] / "fixtures" / "catalog.json"
        seed_root = settings.BASE_DIR / "seed_media"
        media_root = Path(settings.MEDIA_ROOT)
        records = json.loads(fixture.read_text(encoding="utf-8"))
        media_names = set()
        for record in records:
            for key, value in record.get("fields", {}).items():
                if key.endswith("image_file") and value:
                    media_names.add(value)
        for name in media_names:
            source = seed_root / name
            if not source.is_file():
                raise FileNotFoundError(f"Photo de catalogue absente du paquet: {name}")
            if settings.USE_CLOUDINARY_MEDIA:
                with source.open("rb") as image_file:
                    stored_name = default_storage.save(name, File(image_file))
                for record in records:
                    for key, value in record.get("fields", {}).items():
                        if key.endswith("image_file") and value == name:
                            record["fields"][key] = stored_name
            else:
                destination = media_root / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                if not destination.exists():
                    shutil.copy2(source, destination)

        if settings.USE_CLOUDINARY_MEDIA:
            temporary_fixture = None
            try:
                with tempfile.NamedTemporaryFile(mode="w", suffix=".json", encoding="utf-8", delete=False) as handle:
                    json.dump(records, handle, ensure_ascii=False, indent=2)
                    temporary_fixture = handle.name
                call_command("loaddata", temporary_fixture, verbosity=0)
            finally:
                if temporary_fixture:
                    Path(temporary_fixture).unlink(missing_ok=True)
        else:
            call_command("loaddata", str(fixture), verbosity=0)
        self.stdout.write(self.style.SUCCESS("Catalogue initial importé."))
