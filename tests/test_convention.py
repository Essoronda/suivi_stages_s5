import datetime

import pytest
from django.contrib import admin
from django.db import IntegrityError, transaction
from freezegun import freeze_time

from stages.models import Convention


@freeze_time("2027-03-10")
def test_la_premiere_convention_de_2027_est_001(creer_stage):
    assert Convention.objects.create(stage=creer_stage()).numero == "CONV-2027-001"


@freeze_time("2027-03-10")
def test_la_convention_suivante_est_002(creer_stage):
    Convention.objects.create(stage=creer_stage(0))
    assert Convention.objects.create(stage=creer_stage(1)).numero == "CONV-2027-002"


@freeze_time("2028-01-05")
def test_la_premiere_convention_de_2028_repart_a_001(creer_stage):
    with freeze_time("2027-03-10"):
        Convention.objects.create(stage=creer_stage(0))
    assert Convention.objects.create(stage=creer_stage(1)).numero == "CONV-2028-001"


@freeze_time("2027-03-10")
def test_reenregistrer_une_convention_ne_change_pas_son_numero(creer_stage):
    convention = Convention.objects.create(stage=creer_stage())
    convention.date_signature = datetime.date(2027, 3, 11)
    convention.save()
    convention.refresh_from_db()
    assert convention.numero == "CONV-2027-001"


@freeze_time("2027-03-10")
def test_apres_une_suppression_le_numero_suit_le_maximum(creer_stage):
    conventions = [Convention.objects.create(stage=creer_stage(i)) for i in range(5)]
    conventions[2].delete()
    assert Convention.objects.create(stage=creer_stage(5)).numero == "CONV-2027-006"


@freeze_time("2027-03-10")
def test_la_base_refuse_deux_conventions_du_meme_numero(creer_stage):
    Convention.objects.create(stage=creer_stage(0))
    with transaction.atomic(), pytest.raises(IntegrityError):
        Convention.objects.create(stage=creer_stage(1), numero="CONV-2027-001")


@freeze_time("2027-03-10")
def test_le_prochain_numero_se_calcule_sans_enregistrer(creer_stage):
    assert Convention.prochain_numero() == "CONV-2027-001"
    assert not Convention.objects.exists()
    Convention.objects.create(stage=creer_stage())
    assert Convention.prochain_numero() == "CONV-2027-002"


def test_une_convention_neuve_n_est_pas_signee(convention):
    assert convention.date_signature is None


def test_la_convention_est_administrable():
    assert admin.site.is_registered(Convention)
