from django.contrib.auth.models import Permission
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from stages.models import Entreprise
from stages.models.candidature import Candidature


def test_un_anonyme_estrevoyer_a_la_connexion(client, offre, etudiants):
    # etudiant= etudiants[0]
    response=client.post(
        reverse("stages:candidature_offre", args=[offre.pk])
    )
    
    assert response.status_code==302
    print(response.headers)
    assert response.headers["Location"].startswith("/comptes/login/")
    assert not Candidature.objects.exists()
    
    

def test_un_etudiant_candidate_en_son_propre_nom(client, offre, etudiants):
    etudiant=etudiants[0]
    client.force_login(etudiant.user)
    client.post(
        reverse("stages:candidature_offre", args=[offre.pk])
    )
    
    assert Candidature.objects.get().etudiant==etudiant

def test_un_titeur_ne_peut_pas_candidater(client, offre, tuteur):
    client.force_login(tuteur.user)
    response=client.post(
        reverse("stages:candidature_offre", args=[offre.pk])
    )
    assert response.status_code==403
    
    
    
    
def test_un_tuteur_peut_approuver_une_candidature(client, tuteur, etudiants, offre):
    candidature=Candidature.objects.create(
        etudiant=etudiants[0],
        offre=offre,
    )
    client.force_login(tuteur.user)
    response=client.post(
        reverse(
            "stages:changer_statut_candidature",
            args=[candidature.pk]),
            {"statut":"retenue"}
        )
    #print(response.text)
    assert response.status_code==302
    
    
    
    
def test_un_tuteur_concurrent_ne_peut_pas_approuver_une_candidature(client, tuteur_concurrent, etudiants, offre):
    candidature=Candidature.objects.create(
        etudiant=etudiants[0],
        offre=offre,
    )
    client.force_login(tuteur_concurrent .user)
    response=client.post(
        reverse(
            "stages:changer_statut_candidature",
            args=[candidature.pk]),
            {"statut":"retenue"}
    )
    
    assert response.status_code==404
    
    
    
def test_un_visiteur_anonyme_ne_peut_pas_changer_statut_d_une_candidature(client, etudiants, offre):
    candidature=Candidature.objects.create(
        etudiant=etudiants[0],
        offre=offre,
    )
    response=client.post(
        reverse(
            "stages:changer_statut_candidature",
            args=[candidature.pk]),
            {"statut":"retenue"}
    )
    
    assert response.status_code==302
    
    assert response.headers["Location"].startswith("/comptes/login/")


def test_un_etudiant_connecte_alors_qu_il_ne_pas_changer_statut_d_une_candidature(client, etudiants, offre):
    candidature=Candidature.objects.create(
        etudiant=etudiants[0],
        offre=offre,
    )
    client.force_login(etudiants[0].user)
    response=client.post(
        reverse(
            "stages:changer_statut_candidature",
            args=[candidature.pk]),
            {"statut":"retenue"}
    )
    
    assert response.status_code==403
    candidature.refresh_from_db()
    assert candidature.statut==Candidature.Statut.DEPOSEE



def test_un_visiteur_anonyme_ne_peut_pas_publier_une_offre(client, offre):
    response=client.post(
        reverse(
            "stages:publier_offre",
            args=[offre.pk]),
    )
    
    assert response.status_code==302
    
    assert response.headers["Location"].startswith("/comptes/login/")
    
def test_tuteur_autre_entreprise_ne_peut_pas_publier_une_offre(client, tuteur_concurrent, offre):
    client.force_login(tuteur_concurrent.user)
    response=client.post(
        reverse(
            "stages:publier_offre",
            args=[offre.entreprise.pk]),
    )
    
    assert response.status_code==404


def test_un_etudiant_ne_peut_pas_publier_une_offre(client, etudiants, offre):
    client.force_login(etudiants[0].user)
    response=client.post(
        reverse(
            "stages:publier_offre",
            args=[offre.pk]),
    )
    
    assert response.status_code==403


def test_un_anonyme_ne_peut_pas_voir_les_statistiques(client):
    reponse = client.get(reverse("stages:statistiques"))
    assert reponse.status_code == 302
    assert reponse.headers["Location"].startswith("/comptes/login/")


def test_un_connecte_sans_permission_ne_peut_pas_voir_les_statistiques(client, etudiants):
    client.force_login(etudiants[0].user)
    assert client.get(reverse("stages:statistiques")).status_code == 403


def test_un_enseignant_autorise_voit_les_statistiques(client, enseignant):
    enseignant.user.user_permissions.add(
        Permission.objects.get(codename="voir_statistiques")
    )
    client.force_login(enseignant.user)
    reponse = client.get(reverse("stages:statistiques"))
    assert reponse.status_code == 200
    assert "Taux de placement" in reponse.content.decode()


def test_la_page_des_statistiques_coute_un_nombre_fixe_de_requetes(
    client, enseignant
):
    enseignant.user.user_permissions.add(
        Permission.objects.get(codename="voir_statistiques")
    )
    client.force_login(enseignant.user)

    def compter_requetes() -> int:
        with CaptureQueriesContext(connection) as requetes:
            assert client.get(reverse("stages:statistiques")).status_code == 200
        return len(requetes)

    petit_jeu = compter_requetes()
    Entreprise.objects.bulk_create(
        [
            Entreprise(
                nom=f"Entreprise {numero}",
                ville="Sokodé",
                secteur="Divers",
                contact="contact@example.com",
            )
            for numero in range(300)
        ]
    )
    assert compter_requetes() == petit_jeu