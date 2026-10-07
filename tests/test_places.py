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


def test_une_offre_surbookee_n_a_plus_de_place_mais_pas_moins_de_zero(offre, etudiants):
    for etudiant in etudiants:
        Candidature.objects.create(
            etudiant=etudiant, offre=offre, statut=Candidature.Statut.RETENUE
        )

    assert offre.places_restantes == 0
