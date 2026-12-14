from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

GROUPES = {
    "etudiants": ["add_candidature"],
    "tuteurs": ["add_offre"],
    "enseignants_referents": ["voir_statistiques"],
}


class Command(BaseCommand):
    help = "Crée les groupes de rôles et leur donne leurs permissions."

    def handle(self, *args, **options):
        for nom, codenames in GROUPES.items():
            groupe, _ = Group.objects.get_or_create(name=nom)
            groupe.permissions.set(
                Permission.objects.filter(codename__in=codenames)
            )
            self.stdout.write(f"Groupe {nom} : {', '.join(codenames)}")
