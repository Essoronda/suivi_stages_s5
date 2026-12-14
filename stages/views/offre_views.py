from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Count, Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from stages.forms import OffreForm
from stages.models import Candidature, Entreprise, Offre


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
        Offre.objects.select_related("entreprise").prefetch_related(
            "competences", "candidatures__etudiant", "candidatures__stage__convention"
        ),
        pk=pk,
    )
    #print(offre, offre.candidatures.statut)
    return render(
        request,
        "stages/detail_offre.html",
        {"offre": offre, "candidatures": offre.candidatures.count()},
    )


@login_required
@permission_required("stages.add_offre", raise_exception=True)
def publier_offre(request: HttpRequest, pk: int) -> HttpResponse:
    """
    Publie une offre pour une entreprise donnée.
    """
    entreprise = get_object_or_404(Entreprise, pk=pk, tuteurs__user=request.user)
    if request.method == "POST":
        form=OffreForm(request.POST)
        if form.is_valid():
            offre = form.save(commit=False)
            offre.entreprise = entreprise
            offre.save()
            form.save_m2m()
            return redirect("stages:detail_offre",offre.pk)
    else:
        form =OffreForm()
    return render(request, "stages/publier_offre.html", {"entreprise": entreprise,"form": form})



