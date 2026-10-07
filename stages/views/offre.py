from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render

from ..models import Candidature, Offre


def liste_offres(request):
    offres = (
        Offre.objects.select_related("entreprise")
        .prefetch_related("competences")
        # Les retenues de toutes les offres en une seule requête : sans cela,
        # places_restantes compterait les siennes offre par offre.
        .annotate(
            nb_retenues=Count(
                "candidatures",
                filter=Q(candidatures__statut=Candidature.Statut.RETENUE),
            )
        )
    )
    return render(request, "stages/liste_offres.html", {"offres": offres})


def detail_offre(request, pk):
    offre = get_object_or_404(
        Offre.objects.select_related("entreprise").prefetch_related("competences"),
        pk=pk,
    )
    return render(
        request,
        "stages/detail_offre.html",
        {"offre": offre, "candidatures": offre.candidatures.count()},
    )
