import io
import unicodedata

import pytest
from django.contrib.auth.models import Permission
from django.urls import reverse
from freezegun import freeze_time
from pypdf import PdfReader


def _texte(reponse) -> str:
    """Le texte du PDF, accents décomposés, pour des recherches robustes."""
    texte = "".join(page.extract_text() for page in PdfReader(io.BytesIO(reponse.content)).pages)
    return "".join(
        c for c in unicodedata.normalize("NFKD", texte) if not unicodedata.combining(c)
    )


@pytest.fixture
def enseignant_autorise(enseignant):
    enseignant.user.user_permissions.add(
        Permission.objects.get(codename="voir_statistiques")
    )
    return enseignant


def test_un_anonyme_ne_peut_pas_telecharger_le_pdf_des_statistiques(client):
    reponse = client.get(reverse("stages:statistiques_pdf"))
    assert reponse.status_code == 302
    assert reponse.headers["Location"].startswith("/comptes/login/")


def test_un_connecte_sans_permission_ne_peut_pas_telecharger_le_pdf(client, etudiants):
    client.force_login(etudiants[0].user)
    assert client.get(reverse("stages:statistiques_pdf")).status_code == 403


def test_un_enseignant_autorise_recoit_le_pdf(client, enseignant_autorise):
    client.force_login(enseignant_autorise.user)
    reponse = client.get(reverse("stages:statistiques_pdf"))
    assert reponse.status_code == 200
    assert reponse["Content-Type"] == "application/pdf"


@freeze_time("2027-03-10")
def test_le_pdf_des_statistiques_montre_le_taux_et_la_date_du_jour(
    client, enseignant_autorise, creer_stage
):
    creer_stage()
    client.force_login(enseignant_autorise.user)
    texte = _texte(client.get(reverse("stages:statistiques_pdf")))
    assert "Taux de placement" in texte
    assert "33 %" in texte
    assert "10 mars 2027" in texte
