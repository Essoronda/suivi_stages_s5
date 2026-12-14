from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from weasyprint import HTML

from stages.models import Convention, Stage


@login_required
def convention_pdf(request: HttpRequest, pk: int) -> HttpResponse:
    """La convention du stage, en PDF, pour les trois parties concernées."""
    stage = get_object_or_404(
        Stage.objects.select_related(
            "candidature__etudiant__user",
            "tuteur_entreprise__user",
            "enseignant_referent__user",
            "convention",
        ).filter(
            Q(candidature__etudiant__user=request.user)
            | Q(tuteur_entreprise__user=request.user)
            | Q(enseignant_referent__user=request.user)
        ),
        pk=pk,
    )
    convention = get_object_or_404(Convention, stage=stage)
    html = render_to_string(
        "stages/convention_pdf.html",
        {"convention": convention, "stage": stage},
        request=request,
    )
    pdf = HTML(string=html, base_url=request.build_absolute_uri("/")).write_pdf()
    reponse = HttpResponse(pdf, content_type="application/pdf")
    reponse["Content-Disposition"] = (
        f'attachment; filename="{convention.numero}.pdf"'
    )
    return reponse
