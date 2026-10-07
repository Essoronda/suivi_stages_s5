def test_une_entreprise_s_affiche_avec_sa_ville(entreprise):
    assert str(entreprise) == "Sokodé Numérique (Sokodé)"


def test_une_offre_s_affiche_avec_son_entreprise(offre):
    assert str(offre) == "Développeur Django junior — Sokodé Numérique"


def test_un_etudiant_s_affiche_prenom_puis_nom(etudiants):
    assert str(etudiants[0]) == "Afi Mensah"
