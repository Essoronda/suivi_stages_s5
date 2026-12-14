from django.contrib.auth.decorators import login_required, permission_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.template.loader import render_to_string
from django.utils import timezone
from weasyprint import HTML

from stages.statistiques import bilan_entreprises, taux_placement, top_competences


def _contexte():
    return {
        "placements": taux_placement(),
        "entreprises": bilan_entreprises(),
        "competences": top_competences(),
    }


@login_required
@permission_required("stages.voir_statistiques", raise_exception=True)
def statistiques(request: HttpRequest) -> HttpResponse:
    return render(request, "stages/statistiques.html", _contexte())


@login_required
@permission_required("stages.voir_statistiques", raise_exception=True)
def statistiques_pdf(request: HttpRequest) -> HttpResponse:
    """Les mêmes tableaux en PDF, avec la date du jour : aucun calcul recopié."""
    html = render_to_string(
        "stages/statistiques_pdf.html",
        {**_contexte(), "aujourd_hui": timezone.localdate()},
        request=request,
    )
    pdf = HTML(string=html, base_url=request.build_absolute_uri("/")).write_pdf()
    reponse = HttpResponse(pdf, content_type="application/pdf")
    reponse["Content-Disposition"] = 'attachment; filename="statistiques.pdf"'
    return reponse
