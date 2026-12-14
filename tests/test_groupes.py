from django.contrib.auth.models import Group
from django.core.management import call_command


def test_creer_groupes_cree_les_trois_groupes(db):
    call_command("creer_groupes")
    assert set(Group.objects.values_list("name", flat=True)) == {
        "etudiants",
        "tuteurs",
        "enseignants_referents",
    }


def test_le_groupe_des_enseignants_recoit_la_permission_des_statistiques(db):
    call_command("creer_groupes")
    assert Group.objects.get(name="enseignants_referents").permissions.filter(
        codename="voir_statistiques"
    ).exists()
