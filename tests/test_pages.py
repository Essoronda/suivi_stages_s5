from django.urls import reverse


def test_la_liste_des_offres_montre_l_entreprise(client, offre):
    reponse = client.get(reverse("stages:liste_offres"))

    assert reponse.status_code == 200
    contenu = reponse.content.decode()
    assert offre.titre in contenu
    assert offre.entreprise.nom in contenu


def test_le_detail_d_une_offre_montre_ses_competences(client, offre):
    reponse = client.get(reverse("stages:detail_offre", args=[offre.pk]))

    assert "Django" in reponse.content.decode()


def test_une_offre_inexistante_repond_404(client, db):
    reponse = client.get(reverse("stages:detail_offre", args=[999999]))

    assert reponse.status_code == 404


def test_la_liste_des_entreprises_les_montre(client, entreprise):
    reponse = client.get(reverse("stages:liste_entreprises"))

    assert "Sokodé Numérique" in reponse.content.decode()


def test_le_detail_d_une_entreprise_liste_ses_offres(client, offre):
    reponse = client.get(
        reverse("stages:detail_entreprise", args=[offre.entreprise.pk])
    )

    assert offre.titre in reponse.content.decode()


def test_une_offre_sans_place_apparait_complete(client, offre, etudiants):
    for etudiant in etudiants[:2]:
        offre.candidatures.create(etudiant=etudiant, statut="retenue")

    contenu = client.get(reverse("stages:liste_offres")).content.decode()

    assert "complète" in contenu


def test_une_offre_avec_des_places_n_apparait_pas_complete(client, offre):
    contenu = client.get(reverse("stages:liste_offres")).content.decode()

    assert "complète" not in contenu
    assert "2 sur 2" in contenu
