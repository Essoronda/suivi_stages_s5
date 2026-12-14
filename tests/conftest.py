import datetime

import pytest
from django.contrib.auth.models import Group, Permission, User

from stages.models import Competence, Entreprise, Etudiant, Offre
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
    tuteur= TuteurEntreprise(
        user=User.objects.create_user(username="super tuteur"),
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
    return TuteurEntreprise(
        user=User.objects.create_user(username="super tuteurconcurrent"),
        entreprise=entreprise_concurrente,
        nom="Tuteur Concurrent",
        prenom="Mickel Concurrent",
        sexe="M",
        date_naissance=datetime.date(1997, 1, 1),
        email="mickelconcurrent@entreprise.exemple"
    )