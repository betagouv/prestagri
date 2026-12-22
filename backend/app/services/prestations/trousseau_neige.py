import textwrap
from typing import Any
from datetime import date

from app.catala.aides import get_catala_trousseau_neige
from app.services.quotient_familial import get_quotient_familial
from app.model import Response, Centimes, Menage


def get_trousseau_neige(
    menage: Menage,
    date_naissance: date,
    date_debut_sejour: date,
    date_fin_sejour: date,
    montant_debourse: Centimes,
    montant_pris_en_charge_par_autre_organisme: Centimes,
    deja_percu_cette_annee_scolaire: bool,
    centre_agree: bool
) -> Response:
    quotient_familial_response = get_quotient_familial(menage)
    aide = get_catala_trousseau_neige(
        date_naissance=date_naissance,
        date_debut_sejour=date_debut_sejour,
        date_fin_sejour=date_fin_sejour,
        montant_debourse=montant_debourse,
        montant_pris_en_charge_par_autre_organisme=montant_pris_en_charge_par_autre_organisme,
        deja_percu_cette_annee_scolaire=deja_percu_cette_annee_scolaire,
        quotient_familial=quotient_familial_response.value,
        centre_agree=centre_agree
    )
    aide.explanation["quotient_familial"] = quotient_familial_response.value
    aide.formatted_explanation = format_explanation(aide.explanation)
    return aide


def format_explanation(raw_explanation: Any) -> str:
    str_explanation = {
        "quotient_familial": raw_explanation["quotient_familial"],
        "aide": raw_explanation["aide"],
        "ineligibilite": raw_explanation["ineligibilite"]
    }
    template_explanation = """
        Quotient Familial : {quotient_familial}
        Aide calculée : {aide}
        Inéligibilités : {ineligibilite}
    """
    return textwrap.dedent(template_explanation.format(**str_explanation)).strip()
