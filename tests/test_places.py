from stages.models import Candidature


def test_sans_candidature_toutes_les_places_restent(offre):
    assert offre.places_restantes == 2
