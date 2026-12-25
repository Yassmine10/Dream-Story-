import os

from django.contrib.auth import get_user_model
from django.core.management import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Crée le premier compte administrateur à partir des secrets Render."

    def handle(self, *args, **options):
        username = os.environ.get("DJANGO_SUPERUSER_USERNAME", "").strip()
        password = os.environ.get("DJANGO_SUPERUSER_PASSWORD", "")
        if not username or not password:
            self.stdout.write("Compte admin ignoré: renseignez les deux variables DJANGO_SUPERUSER_* sur Render.")
            return

        user_model = get_user_model()
        if user_model.objects.filter(username=username).exists():
            self.stdout.write("Compte admin déjà présent, mot de passe conservé.")
            return
        if len(password) < 12:
            raise CommandError("DJANGO_SUPERUSER_PASSWORD doit contenir au moins 12 caractères.")
        user_model.objects.create_superuser(username=username, email="", password=password)
        self.stdout.write(self.style.SUCCESS("Compte administrateur initial créé."))
