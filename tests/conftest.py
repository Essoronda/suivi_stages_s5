import datetime

import pytest
from django.contrib.auth.models import Group, Permission, User

from stages.models import (
    Candidature,
    Competence,
    Convention,
    EnseignantReferent,
    Entreprise,
    Etudiant,
    Offre,
    Stage,
)
from stages.models.tuteur_entreprise import TuteurEntreprise


@pytest.fixture
def groupe_etudiant(db) -> Group:
    groupe=Group.objects.create(name="etudiants")
    groupe.permissions.set(
        [Permission.objects.get(codename="add_candidature")]
    )
    return groupe





@pytest.fixture
def entreprise(db)-> Entreprise:
    return Entreprise.objects.create(
        nom="Sokodé Numérique",
        ville="Sokodé",
        secteur="Services informatiques",
        contact="contact@sokode-numerique.example",
    )


@pytest.fixture
def offre(entreprise)-> Offre:
    offre = Offre.objects.create(
        entreprise=entreprise,
        titre="Développeur Django junior",
        description="Stage de fin d'études.",
        date_debut=datetime.date(2027, 4, 5),
        date_fin=datetime.date(2027, 6, 25),
        nb_places=2,
    )
    offre.competences.add(Competence.objects.create(libelle="Django"))
    offre.save()
    return offre


@pytest.fixture
def etudiants(db, groupe_etudiant)-> list[Etudiant]:
    etudiants=[]
    for numero, (prenom, nom, sexe) in enumerate(
        [
            ("Afi", "Mensah", "F"),
            ("Kodjo", "Agbeko", "M"),
            ("Yawa", "Tchalla", "F"),
        ]
    ):
        etudiants.append(
            Etudiant.objects.create(
                nom=nom,
                user=User.objects.create_user(username=f"IF-{numero:03}", password=f"IF-{numero:03}"),
                prenom=prenom,
                sexe=sexe,
                date_naissance=datetime.date(2004, 1, 1),
                email=f"{prenom.lower()}@ifnti.example",
                matricule=f"IF-{numero:03}",
                promotion=2027,
            )
        )
    groupe_etudiant.user_set.set(etudiant.user for etudiant in etudiants)
    return etudiants
        




@pytest.fixture
def tuteur(entreprise)-> TuteurEntreprise:
    user = User.objects.create_user(username="super tuteur")
    user.user_permissions.add(Permission.objects.get(codename="add_offre"))
    tuteur= TuteurEntreprise(
        user=user,
        entreprise=entreprise,
        nom="Tuteur",
        prenom="Mickel",
        sexe="M",
        date_naissance=datetime.date(1997, 1, 1),
        email="mickel@entreprise.exemple"
    )
    tuteur.save()
    return tuteur
    
    

@pytest.fixture
def tuteur_concurrent(db)-> TuteurEntreprise:
    entreprise_concurrente=Entreprise.objects.create(
        nom="Kara Numerique",
        ville="Kara",
        secteur="Services informatiques",
        contact="contact@kara-numerique.example",
    )
    user = User.objects.create_user(username="super tuteurconcurrent")
    user.user_permissions.add(Permission.objects.get(codename="add_offre"))
    tuteur = TuteurEntreprise(
        user=user,
        entreprise=entreprise_concurrente,
        nom="Tuteur Concurrent",
        prenom="Mickel Concurrent",
        sexe="M",
        date_naissance=datetime.date(1997, 1, 1),
        email="mickelconcurrent@entreprise.exemple"
    )
    tuteur.save()
    return tuteur


@pytest.fixture
def enseignant(db) -> EnseignantReferent:
    return EnseignantReferent.objects.create(
        user=User.objects.create_user(username="super enseignant"),
        nom="Akakpo",
        prenom="Nadège",
        sexe="F",
        date_naissance=datetime.date(1982, 9, 17),
        email="nadege.akakpo@ifnti.example",
    )


@pytest.fixture
def creer_stage(entreprise, etudiants, tuteur, enseignant):
    """Fabrique un stage, avec sa candidature et son offre, à la demande."""

    def creer(indice: int = 0) -> Stage:
        offre = Offre.objects.create(
            entreprise=entreprise,
            titre=f"Offre {indice}",
            description="Une offre de plus.",
            date_debut=datetime.date(2027, 4, 5),
            date_fin=datetime.date(2027, 6, 25),
        )
        candidature = Candidature.objects.create(
            etudiant=etudiants[indice % len(etudiants)], offre=offre
        )
        return Stage.objects.create(
            candidature=candidature,
            tuteur_entreprise=tuteur,
            enseignant_referent=enseignant,
            sujet=f"Sujet {indice}",
        )

    return creer


@pytest.fixture
def stage(creer_stage) -> Stage:
    return creer_stage()


@pytest.fixture
def convention(stage) -> Convention:
    return Convention.objects.create(stage=stage)


@pytest.fixture
def convention_signee(convention) -> Convention:
    convention.date_signature = datetime.date(2027, 3, 11)
    convention.save()
    return convention