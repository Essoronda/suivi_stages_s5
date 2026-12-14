from .candidature_views import candidature_offre
from .convention_views import convention_pdf
from .entreprise_views import detail_entreprise, liste_entreprises
from .offre_views import detail_offre, liste_offres
from .statistiques_views import statistiques

__all__ = [
    "candidature_offre",
    "convention_pdf",
    "detail_entreprise",
    "detail_offre",
    "liste_entreprises",
    "liste_offres",
    "statistiques",
]
