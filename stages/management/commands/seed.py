from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction

from stages.models import (
    Candidature,
    Competence,
    EnseignantReferent,
    Entreprise,
    Etudiant,
    Offre,
    Stage,
    TuteurEntreprise,
)

COMPETENCES = [
    "Python",
    "Django",
    "SQL",
    "HTML et CSS",
    "JavaScript",
    "Git",
    "Linux",
    "Réseaux",
]

ENTREPRISES = [
    ("Cabinet Zongo", "Sokodé", "Comptabilité", "contact@cabinet-zongo.example"),
    ("Sokodé Numérique", "Sokodé", "Services informatiques", "contact@sokode-numerique.example"),
    ("Tchaoudjo Logistique", "Sokodé", "Transport", "contact@tchaoudjo-logistique.example"),
    ("Kara Solaire", "Kara", "Énergie", "contact@kara-solaire.example"),
    ("Lomé Data Services", "Lomé", "Hébergement", "contact@lome-data-services.example"),
    ("Plateau Microfinance", "Atakpamé", "Finance", "contact@plateau-microfinance.example"),
]

ETUDIANTS = [
    {
        "matricule": "IFNTI-2024-001",
        "nom": "Mensah",
        "prenom": "Afi",
        "sexe": "F",
        "date_naissance": date(2004, 2, 14),
        "email": "afi.mensah@etudiant.ifnti.example",
        "promotion": 2027,
        "competences": ["Django", "Git", "Python"],
    },
    {
        "matricule": "IFNTI-2024-002",
        "nom": "Agbeko",
        "prenom": "Kossi",
        "sexe": "M",
        "date_naissance": date(2003, 7, 30),
        "email": "kossi.agbeko@etudiant.ifnti.example",
        "promotion": 2027,
        "competences": ["Linux", "Python", "SQL"],
    },
    {
        "matricule": "IFNTI-2024-003",
        "nom": "Kpodar",
        "prenom": "Abla",
        "sexe": "F",
        "date_naissance": date(2004, 5, 9),
        "email": "abla.kpodar@etudiant.ifnti.example",
        "promotion": 2027,
        "competences": ["HTML et CSS", "JavaScript"],
    },
    {
        "matricule": "IFNTI-2024-004",
        "nom": "Adjakly",
        "prenom": "Komlan",
        "sexe": "M",
        "date_naissance": date(2003, 10, 1),
        "email": "komlan.adjakly@etudiant.ifnti.example",
        "promotion": 2027,
        "competences": ["Linux", "Réseaux"],
    },
    {
        "matricule": "IFNTI-2024-005",
        "nom": "Tchalla",
        "prenom": "Yawa",
        "sexe": "F",
        "date_naissance": date(2004, 12, 19),
        "email": "yawa.tchalla@etudiant.ifnti.example",
        "promotion": 2027,
        "competences": ["Django", "Git", "Python", "SQL"],
    },
    {
        "matricule": "IFNTI-2023-006",
        "nom": "Dossou",
        "prenom": "Mawuli",
        "sexe": "M",
        "date_naissance": date(2004, 3, 22),
        "email": "mawuli.dossou@etudiant.ifnti.example",
        "promotion": 2026,
        "competences": ["Git", "JavaScript"],
    },
]

ENSEIGNANTS = [
    ("Akakpo", "Nadège", "F", date(1982, 9, 17), "nadege.akakpo@ifnti.example"),
    ("Amouzou", "Folly", "M", date(1976, 4, 3), "folly.amouzou@ifnti.example"),
    ("Ouro-Djobo", "Ibrahim", "M", date(1985, 12, 21), "ibrahim.ouro-djobo@ifnti.example"),
]

TUTEURS = [
    ("Kouassi", "Ayélé", "F", date(1984, 3, 12), "ayele.kouassi@tuteur.example", 2),
    ("Attiogbe", "Kodjo", "M", date(1979, 11, 2), "kodjo.attiogbe@tuteur.example", 5),
    ("Pali", "Essowè", "M", date(1988, 6, 25), "essowe.pali@tuteur.example", 4),
    ("Sossou", "Adjoa", "F", date(1990, 1, 8), "adjoa.sossou@tuteur.example", 6),
]

OFFRES = [
    {
        "entreprise": "Sokodé Numérique",
        "titre": "Développeur Django junior",
        "description": "Stage de fin d'études : développeur Django junior.",
        "date_debut": date(2027, 4, 5),
        "date_fin": date(2027, 6, 25),
        "nb_places": 2,
        "competences": ["Django", "Git", "Python"],
    },
    {
        "entreprise": "Cabinet Zongo",
        "titre": "Automatisation de la facturation",
        "description": "Stage de fin d'études : automatisation de la facturation.",
        "date_debut": date(2027, 4, 5),
        "date_fin": date(2027, 6, 11),
        "nb_places": 1,
        "competences": ["Python", "SQL"],
    },
    {
        "entreprise": "Lomé Data Services",
        "titre": "Supervision du parc de serveurs",
        "description": "Stage de fin d'études : supervision du parc de serveurs.",
        "date_debut": date(2027, 4, 12),
        "date_fin": date(2027, 7, 2),
        "nb_places": 1,
        "competences": ["Linux", "Réseaux"],
    },
    {
        "entreprise": "Kara Solaire",
        "titre": "Tableau de bord de production solaire",
        "description": "Stage de fin d'études : tableau de bord de production solaire.",
        "date_debut": date(2027, 4, 12),
        "date_fin": date(2027, 6, 25),
        "nb_places": 1,
        "competences": ["JavaScript", "Python", "SQL"],
    },
    {
        "entreprise": "Plateau Microfinance",
        "titre": "Refonte du site vitrine",
        "description": "Stage de fin d'études : refonte du site vitrine.",
        "date_debut": date(2027, 5, 3),
        "date_fin": date(2027, 6, 25),
        "nb_places": 1,
        "competences": ["HTML et CSS", "JavaScript"],
    },
    {
        "entreprise": "Tchaoudjo Logistique",
        "titre": "Suivi des tournées de livraison",
        "description": "Stage de fin d'études : suivi des tournées de livraison.",
        "date_debut": date(2026, 4, 6),
        "date_fin": date(2026, 6, 26),
        "nb_places": 1,
        "competences": ["Django", "Python", "SQL"],
    },
    {
        "entreprise": "Sokodé Numérique",
        "titre": "Application mobile de suivi des stages",
        "description": "Stage de fin d'études : application mobile de suivi des stages.",
        "date_debut": date(2027, 4, 5),
        "date_fin": date(2027, 6, 25),
        "nb_places": 1,
        "competences": ["Django", "Git", "Python"],
    },
    {
        "entreprise": "Sokodé Numérique",
        "titre": "Migration du parc vers Linux",
        "description": "Stage de fin d'études : migration du parc vers Linux.",
        "date_debut": date(2027, 4, 12),
        "date_fin": date(2027, 7, 2),
        "nb_places": 2,
        "competences": ["Linux", "Réseaux"],
    },
]

CANDIDATURES = [
    ("IFNTI-2024-001", "Développeur Django junior", "retenue"),
    ("IFNTI-2024-005", "Développeur Django junior", "retenue"),
    ("IFNTI-2024-002", "Développeur Django junior", "refusee"),
    ("IFNTI-2024-002", "Supervision du parc de serveurs", "retenue"),
    ("IFNTI-2024-004", "Supervision du parc de serveurs", "refusee"),
    ("IFNTI-2024-003", "Refonte du site vitrine", "deposee"),
    ("IFNTI-2023-006", "Refonte du site vitrine", "deposee"),
    ("IFNTI-2023-006", "Tableau de bord de production solaire", "deposee"),
    ("IFNTI-2024-005", "Automatisation de la facturation", "refusee"),
]

STAGES = [
    (
        "IFNTI-2024-001",
        "Développeur Django junior",
        "ayele.kouassi@tuteur.example",
        "nadege.akakpo@ifnti.example",
        "Portail de prise de rendez-vous",
    ),
    (
        "IFNTI-2024-005",
        "Développeur Django junior",
        "ayele.kouassi@tuteur.example",
        "folly.amouzou@ifnti.example",
        "API de suivi des interventions",
    ),
    (
        "IFNTI-2024-002",
        "Supervision du parc de serveurs",
        "kodjo.attiogbe@tuteur.example",
        "ibrahim.ouro-djobo@ifnti.example",
        "Alertes de supervision Prometheus",
    ),
]


class Command(BaseCommand):
    help = "Charge un jeu de données de démonstration pour le suivi des stages."

    def add_arguments(self, parser):
        parser.add_argument(
            "--flush",
            action="store_true",
            help="Supprime les données existantes avant de recharger le jeu de démonstration.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["flush"]:
            self._flush()
            self.stdout.write(self.style.WARNING("Données existantes supprimées."))

        competences = self._seed_competences()
        entreprises = self._seed_entreprises()
        etudiants = self._seed_etudiants(competences)
        enseignants = self._seed_enseignants()
        tuteurs = self._seed_tuteurs(entreprises)
        offres = self._seed_offres(entreprises, competences)
        candidatures = self._seed_candidatures(etudiants, offres)
        self._seed_stages(candidatures, tuteurs, enseignants)

        self.stdout.write(
            self.style.SUCCESS(
                "Jeu de démonstration chargé : "
                f"{len(competences)} compétences, "
                f"{len(entreprises)} entreprises, "
                f"{len(etudiants)} étudiants, "
                f"{len(offres)} offres, "
                f"{len(candidatures)} candidatures, "
                f"{len(STAGES)} stages."
            )
        )

    def _flush(self):
        Stage.objects.all().delete()
        Candidature.objects.all().delete()
        Offre.objects.all().delete()
        TuteurEntreprise.objects.all().delete()
        EnseignantReferent.objects.all().delete()
        Etudiant.objects.all().delete()
        Entreprise.objects.all().delete()
        Competence.objects.all().delete()

    def _seed_competences(self):
        return {
            libelle: Competence.objects.get_or_create(libelle=libelle)[0]
            for libelle in COMPETENCES
        }

    def _seed_entreprises(self):
        return {
            nom: Entreprise.objects.get_or_create(
                nom=nom,
                defaults={"ville": ville, "secteur": secteur, "contact": contact},
            )[0]
            for nom, ville, secteur, contact in ENTREPRISES
        }

    def _seed_etudiants(self, competences):
        etudiants = {}
        for data in ETUDIANTS:
            valeurs = {k: v for k, v in data.items() if k not in {"matricule", "competences"}}
            etudiant, _ = Etudiant.objects.get_or_create(
                matricule=data["matricule"], defaults=valeurs
            )
            etudiant.competences.set(competences[c] for c in data["competences"])
            etudiants[data["matricule"]] = etudiant
        return etudiants

    def _seed_enseignants(self):
        enseignants = {}
        for nom, prenom, sexe, naissance, email in ENSEIGNANTS:
            enseignant, _ = EnseignantReferent.objects.get_or_create(
                email=email,
                defaults={
                    "nom": nom,
                    "prenom": prenom,
                    "sexe": sexe,
                    "date_naissance": naissance,
                },
            )
            enseignants[email] = enseignant
        return enseignants

    def _seed_tuteurs(self, entreprises):
        tuteurs = {}
        for nom, prenom, sexe, naissance, email, entreprise_id in TUTEURS:
            entreprise = entreprises[ENTREPRISES[entreprise_id - 1][0]]
            tuteur, _ = TuteurEntreprise.objects.get_or_create(
                email=email,
                defaults={
                    "nom": nom,
                    "prenom": prenom,
                    "sexe": sexe,
                    "date_naissance": naissance,
                    "entreprise": entreprise,
                },
            )
            tuteurs[email] = tuteur
        return tuteurs

    def _seed_offres(self, entreprises, competences):
        offres = {}
        for data in OFFRES:
            offre, _ = Offre.objects.get_or_create(
                entreprise=entreprises[data["entreprise"]],
                titre=data["titre"],
                defaults={
                    "description": data["description"],
                    "date_debut": data["date_debut"],
                    "date_fin": data["date_fin"],
                    "nb_places": data["nb_places"],
                },
            )
            offre.competences.set(competences[c] for c in data["competences"])
            offres[data["titre"]] = offre
        return offres

    def _seed_candidatures(self, etudiants, offres):
        candidatures = {}
        for matricule, titre, statut in CANDIDATURES:
            candidature, _ = Candidature.objects.get_or_create(
                etudiant=etudiants[matricule],
                offre=offres[titre],
                defaults={"statut": statut},
            )
            candidatures[(matricule, titre)] = candidature
        return candidatures

    def _seed_stages(self, candidatures, tuteurs, enseignants):
        for matricule, titre, email_tuteur, email_enseignant, sujet in STAGES:
            Stage.objects.get_or_create(
                candidature=candidatures[(matricule, titre)],
                defaults={
                    "tuteur_entreprise": tuteurs[email_tuteur],
                    "enseignant_referent": enseignants[email_enseignant],
                    "sujet": sujet,
                },
            )
