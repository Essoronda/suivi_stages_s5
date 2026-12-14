import datetime

from django.contrib.auth.models import User

from stages.models import Candidature, Competence, Etudiant, Offre
from stages.statistiques import bilan_entreprises, taux_placement, top_competences


def _offre(entreprise, titre, nb_places=1, competences=()):
    offre = Offre.objects.create(
        entreprise=entreprise,
        titre=titre,
        description="Une offre.",
        date_debut=datetime.date(2027, 4, 5),
        date_fin=datetime.date(2027, 6, 25),
        nb_places=nb_places,
    )
    offre.competences.set(competences)
    return offre


def test_une_promotion_sans_place_affiche_zero(etudiants):
    ligne = taux_placement()[0]
    assert ligne["promotion"] == 2027
    assert ligne["nb_etudiants"] == 3
    assert ligne["nb_places"] == 0
    assert ligne["taux"] == 0


def test_un_etudiant_avec_deux_stages_compte_une_fois(creer_stage):
    creer_stage(0)
    creer_stage(0)  # le même étudiant, une autre offre
    ligne = taux_placement()[0]
    assert ligne["nb_places"] == 1
    assert ligne["taux"] == 33


def test_les_promotions_sont_triees_de_la_plus_recente_a_la_plus_ancienne(db):
    for promotion in (2025, 2027, 2026):
        Etudiant.objects.create(
            user=User.objects.create_user(username=f"u{promotion}"),
            nom="Test",
            prenom="Test",
            sexe="M",
            date_naissance=datetime.date(2004, 1, 1),
            email=f"{promotion}@ifnti.example",
            matricule=f"IF-{promotion}",
            promotion=promotion,
        )
    assert [ligne["promotion"] for ligne in taux_placement()] == [2027, 2026, 2025]


def test_le_bilan_additionne_les_places_offertes(entreprise, etudiants):
    premiere = _offre(entreprise, "Première", nb_places=3)
    _offre(entreprise, "Seconde", nb_places=2)
    for etudiant in etudiants:
        Candidature.objects.create(etudiant=etudiant, offre=premiere)
    ligne = bilan_entreprises()[0]
    assert ligne.nb_offres == 2
    assert ligne.places == 5
    assert ligne.nb_candidatures == 3
    assert ligne.nb_stages == 0


def test_le_bilan_compte_les_stages_obtenus(creer_stage):
    creer_stage()
    assert bilan_entreprises()[0].nb_stages == 1


def test_une_entreprise_sans_offre_apparait_avec_des_zeros(entreprise):
    ligne = bilan_entreprises()[0]
    assert ligne.nb_offres == 0
    assert ligne.places == 0
    assert ligne.nb_candidatures == 0
    assert ligne.nb_stages == 0


def test_les_competences_sont_triees_par_demande_puis_par_libelle(entreprise):
    python = Competence.objects.create(libelle="Python")
    django = Competence.objects.create(libelle="Django")
    git = Competence.objects.create(libelle="Git")
    _offre(entreprise, "A", competences=[python, git])
    _offre(entreprise, "B", competences=[python, django])
    _offre(entreprise, "C", competences=[django])
    lignes = top_competences()
    assert [ligne.libelle for ligne in lignes] == ["Django", "Python", "Git"]


def test_seulement_cinq_competences_sont_montrees(entreprise):
    for numero in range(6):
        competence = Competence.objects.create(libelle=f"Comp {numero}")
        _offre(entreprise, f"Offre {numero}", competences=[competence])
    assert len(top_competences()) == 5


def test_une_competence_compte_les_etudiants_qui_la_possedent(entreprise, etudiants):
    django = Competence.objects.create(libelle="Django")
    _offre(entreprise, "A", competences=[django])
    etudiants[0].competences.add(django)
    etudiants[1].competences.add(django)
    ligne = next(l for l in top_competences() if l == django)
    assert ligne.nb_etudiants == 2
