from stages.models import Candidature


def test_sans_candidature_toutes_les_places_restent(offre):
    assert offre.places_restantes == 2


def test_seule_une_candidature_retenue_consomme_une_place(offre, etudiants):
    deposee, retenue, refusee = (
        Candidature.Statut.DEPOSEE,
        Candidature.Statut.RETENUE,
        Candidature.Statut.REFUSEE,
    )
    for etudiant, statut in zip(etudiants, [deposee, retenue, refusee]):
        Candidature.objects.create(etudiant=etudiant, offre=offre, statut=statut)

    assert offre.places_restantes == 1
