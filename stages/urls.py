from django.urls import path

from stages.views import (
    candidature_views,
    convention_views,
    entreprise_views,
    offre_views,
    statistiques_views,
)

app_name = "stages"

urlpatterns = [
    path("", offre_views.liste_offres, name="liste_offres"),
    path("offres/<int:pk>/", offre_views.detail_offre, name="detail_offre"),
    path("offres/publier/<int:pk>/", offre_views.publier_offre, name="publier_offre"),
    path("<int:pk>/convention.pdf", convention_views.convention_pdf, name="convention_pdf"),
    path("entreprises/", entreprise_views.liste_entreprises, name="liste_entreprises"),
    path("entreprises/<int:pk>/", entreprise_views.detail_entreprise, name="detail_entreprise"),
    path("candidature/<int:offre_id>/", candidature_views.candidature_offre, name="candidature_offre"),
    path("candidature/<int:candidature_id>/changer_statut/", candidature_views.changer_statut_candidature, name="changer_statut_candidature"),
    path("statistiques/", statistiques_views.statistiques, name="statistiques"),
    path("statistiques.pdf", statistiques_views.statistiques_pdf, name="statistiques_pdf"),
]
