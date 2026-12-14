import datetime
import io
import unicodedata

from django.contrib.auth.models import User
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from pypdf import PdfReader

from stages.models import Competence, TuteurEntreprise


def _texte(reponse) -> str:
    """Le texte du PDF, accents décomposés, pour des recherches robustes."""
    lecteur = PdfReader(io.BytesIO(reponse.content))
    texte = "".join(page.extract_text() for page in lecteur.pages)
    return "".join(
        c for c in unicodedata.normalize("NFKD", texte) if not unicodedata.combining(c)
    )


def _telecharger(client, stage):
    return client.get(reverse("stages:convention_pdf", args=[stage.pk]))


def test_un_anonyme_est_redirige_vers_la_connexion(client, convention):
    reponse = _telecharger(client, convention.stage)
    assert reponse.status_code == 302
    assert reponse.headers["Location"].startswith("/comptes/login/")


def test_l_etudiant_du_stage_recoit_le_pdf(client, convention):
    client.force_login(convention.stage.candidature.etudiant.user)
    reponse = _telecharger(client, convention.stage)
    assert reponse.status_code == 200
    assert reponse["Content-Type"] == "application/pdf"


def test_le_tuteur_du_stage_recoit_le_pdf(client, convention):
    client.force_login(convention.stage.tuteur_entreprise.user)
    assert _telecharger(client, convention.stage).status_code == 200


def test_l_enseignant_referent_du_stage_recoit_le_pdf(client, convention):
    client.force_login(convention.stage.enseignant_referent.user)
    assert _telecharger(client, convention.stage).status_code == 200


def test_un_tuteur_de_la_meme_entreprise_repond_404(client, convention, entreprise):
    autre = TuteurEntreprise.objects.create(
        user=User.objects.create_user(username="autre tuteur"),
        entreprise=entreprise,
        nom="Sossou",
        prenom="Adjoa",
        sexe="F",
        date_naissance=datetime.date(1990, 1, 8),
        email="adjoa.sossou@tuteur.example",
    )
    client.force_login(autre.user)
    assert _telecharger(client, convention.stage).status_code == 404


def test_un_stage_sans_convention_repond_404(client, stage):
    client.force_login(stage.candidature.etudiant.user)
    assert _telecharger(client, stage).status_code == 404


def test_le_pdf_montre_le_numero_les_parties_et_la_mention_projet(client, convention):
    client.force_login(convention.stage.candidature.etudiant.user)
    texte = _texte(_telecharger(client, convention.stage))
    assert convention.numero in texte
    assert "Convention de stage" in texte
    assert "Sokode Numerique" in texte
    assert "Afi" in texte and "Mensah" in texte
    assert "IF-000" in texte
    assert "Mickel Tuteur" in texte
    assert "Nadege Akakpo" in texte
    assert "PROJET" in texte
    assert "non signee" in texte.lower()


def test_le_pdf_signe_porte_la_date_de_signature(client, convention_signee):
    client.force_login(convention_signee.stage.candidature.etudiant.user)
    texte = _texte(_telecharger(client, convention_signee.stage))
    assert "signee le" in texte.lower()
    assert "11 mars 2027" in texte


def test_le_pdf_ecrit_les_dates_du_stage_en_francais(client, convention):
    client.force_login(convention.stage.candidature.etudiant.user)
    texte = _texte(_telecharger(client, convention.stage))
    assert "5 avril 2027" in texte
    assert "25 juin 2027" in texte


def test_le_navigateur_propose_le_numero_comme_nom_de_fichier(client, convention):
    client.force_login(convention.stage.candidature.etudiant.user)
    reponse = _telecharger(client, convention.stage)
    assert "attachment" in reponse["Content-Disposition"]
    assert f"{convention.numero}.pdf" in reponse["Content-Disposition"]


def test_le_nombre_de_requetes_ne_depend_pas_des_competences(client, convention):
    etudiant = convention.stage.candidature.etudiant
    client.force_login(etudiant.user)

    def compter_requetes() -> int:
        with CaptureQueriesContext(connection) as requetes:
            assert _telecharger(client, convention.stage).status_code == 200
        return len(requetes)

    sans_competence = compter_requetes()
    etudiant.competences.set(
        Competence.objects.bulk_create([Competence(libelle=f"C{i}") for i in range(30)])
    )
    assert compter_requetes() == sans_competence
