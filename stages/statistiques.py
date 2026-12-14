from django.db.models import Count, OuterRef, Q, Subquery, Sum
from django.db.models.functions import Coalesce

from .models import Competence, Entreprise, Etudiant, Offre


def taux_placement() -> list[dict]:
    """Par promotion : effectif, placés, taux arrondi ; de la plus récente à la plus ancienne."""
    lignes = (
        Etudiant.objects.values("promotion")
        .annotate(
            nb_etudiants=Count("pk", distinct=True),
            nb_places=Count(
                "pk",
                distinct=True,
                filter=Q(candidatures__stage__isnull=False),
            ),
        )
        .order_by("-promotion")
    )
    for ligne in lignes:
        # Le pourcentage, lui, se calcule en Python : la base ne compte
        # que ce qui est difficile à compter sans boucle.
        ligne["taux"] = round(ligne["nb_places"] * 100 / ligne["nb_etudiants"])
    return list(lignes)


def bilan_entreprises() -> list[dict]:
    """Par entreprise : offres, places offertes, candidatures, stages obtenus."""
    places = (
        Offre.objects.filter(entreprise=OuterRef("pk"))
        .values("entreprise")
        .annotate(total=Sum("nb_places"))
        .values("total")
    )
    return list(
        Entreprise.objects.annotate(
            nb_offres=Count("offres", distinct=True),
            # Les places viennent d'une sous-requête : jointes directement aux
            # candidatures, elles seraient comptées autant de fois qu'il y en a.
            places=Coalesce(Subquery(places), 0),
            nb_candidatures=Count("offres__candidatures", distinct=True),
            nb_stages=Count("offres__candidatures__stage", distinct=True),
        )
    )


def top_competences() -> list[dict]:
    """Les cinq compétences les plus demandées, avec le nombre d'étudiants qui les ont."""
    return list(
        Competence.objects.annotate(
            nb_offres=Count("offres", distinct=True),
            nb_etudiants=Count("etudiants", distinct=True),
        )
        .filter(nb_offres__gt=0)
        .order_by("-nb_offres", "libelle")[:5]
    )
