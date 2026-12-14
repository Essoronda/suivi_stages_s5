from django.contrib.auth.decorators import login_required, permission_required
from django.core.exceptions import PermissionDenied
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

#from stages.forms import OffreForm
from stages.forms import Changer_statut
from stages.models.etudiant import Etudiant

from ..models import Candidature, Offre


@login_required
@permission_required("stages.add_candidature", raise_exception=True)
def candidature_offre(request: HttpRequest, offre_id: int) -> HttpResponse:
    """Dépose la candidature d'un étudiant à une offre."""
    offre = get_object_or_404(Offre, pk=offre_id)
    etudiant = get_object_or_404(Etudiant, user=request.user)
    if request.method == "POST":
        Candidature.objects.get_or_create(etudiant=etudiant, offre=offre)
        return redirect("stages:detail_offre", offre.pk)
    return render(
        request,
        "stages/candidature_offre.html",
        {"offre": offre, "etudiant": etudiant},
    )
    
    
@login_required
def changer_statut_candidature(request: HttpRequest, candidature_id: int) -> HttpResponse:
    """
    Change le statut d'une candidature.
    """
    print('changement de statut')
    user=request.user
    if Etudiant.objects.filter(user=user).exists():
        raise PermissionDenied
    candidature = get_object_or_404(
        Candidature, 
        pk=candidature_id,
        offre__entreprise__tuteurs__user=user
    )
    if request.method != "POST":
        print(request.method)
        return redirect("stages:detail_offre", pk=candidature.offre.pk)
    form = Changer_statut(request.POST, instance=candidature)
    if form.is_valid():
        print("formulaire valide")
        form.save()
        return redirect("stages:detail_offre", pk=candidature.offre.pk)
    print(form.errors)
    return render(
        request,
        "stages/detail_offre.html",
        {"offre": candidature.offre},
    )