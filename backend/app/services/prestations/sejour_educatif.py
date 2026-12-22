import textwrap
from typing import Any
from datetime import date

from app.catala.aides import get_catala_sejour_educatif
from app.services.quotient_familial import get_quotient_familial
from app.model import Response, Centimes, Menage


def get_sejour_educatif(
    menage: Menage,
    date_naissance: date,
    date_debut_sejour: date,
    duree_sejour: int,
    au_moins_partiellement_en_periode_scolaire: bool,
    voyages_deja_pris_en_charge_annee_civile: int,
    voyages_deja_pris_en_charge_annee_scolaire: int,
    nb_jours_deja_pris_en_charge_annee_civile: int,
    enfant_scolarise: bool,
    montant_debourse: Centimes,
    montant_pris_en_charge_par_autre_organisme: Centimes,
    classe_agreee: bool
) -> Response:
    quotient_familial_response = get_quotient_familial(menage)
    aide = get_catala_sejour_educatif(
        date_naissance=date_naissance,
        date_debut_sejour=date_debut_sejour,
        duree_sejour=duree_sejour,
        au_moins_partiellement_en_periode_scolaire=au_moins_partiellement_en_periode_scolaire,
        voyages_deja_pris_en_charge_annee_civile=voyages_deja_pris_en_charge_annee_civile,
        voyages_deja_pris_en_charge_annee_scolaire=voyages_deja_pris_en_charge_annee_scolaire,
        nb_jours_deja_pris_en_charge_annee_civile=nb_jours_deja_pris_en_charge_annee_civile,
        enfant_scolarise=enfant_scolarise,
        montant_debourse=montant_debourse,
        montant_pris_en_charge_par_autre_organisme=montant_pris_en_charge_par_autre_organisme,
        quotient_familial=quotient_familial_response.value,
        classe_agreee=classe_agreee
    )
    aide.explanation["quotient_familial"] = quotient_familial_response.value
    aide.formatted_explanation = format_explanation(aide.explanation)
    return aide


def format_explanation(raw_explanation: Any) -> str:
    str_explanation = {
        "quotient_familial": raw_explanation["quotient_familial"],
        "duree_eligible": raw_explanation["duree_eligible"],
        "taux_jour": raw_explanation["taux_jour"],
        "duree_sejour": raw_explanation.get("duree_sejour", "N/A"),
        "nb_jours_deja_pris_en_charge_annee_civile": raw_explanation.get("nb_jours_deja_pris_en_charge_annee_civile", "N/A"),
        "aide": raw_explanation["aide"],
        "ineligibilite": raw_explanation["ineligibilite"]
    }
    template_explanation = """
        Quotient Familial : {quotient_familial}
        Durée éligible : {duree_eligible} jours
        Taux par jour : {taux_jour}
        Durée du séjour : {duree_sejour} jours
        Jours déjà pris en charge cette année civile : {nb_jours_deja_pris_en_charge_annee_civile} jours
        Aide calculée : {aide}
        Inéligibilités : {ineligibilite}
    """
    return textwrap.dedent(template_explanation.format(**str_explanation)).strip()
