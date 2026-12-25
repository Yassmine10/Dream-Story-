import json
import shutil
from pathlib import Path

from django.conf import settings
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
            destination = media_root / name
            if not source.is_file():
                raise FileNotFoundError(f"Photo de catalogue absente du paquet: {name}")
            destination.parent.mkdir(parents=True, exist_ok=True)
            if not destination.exists():
                shutil.copy2(source, destination)

        call_command("loaddata", str(fixture), verbosity=0)
        self.stdout.write(self.style.SUCCESS("Catalogue initial importé."))
