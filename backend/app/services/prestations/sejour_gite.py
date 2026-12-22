import textwrap
from typing import Any
from datetime import date

from app.catala.aides import get_catala_sejour_gite
from app.services.quotient_familial import get_quotient_familial
from app.model import Response, Centimes, Menage


def get_sejour_gite(
    menage: Menage,
    date_naissance: date,
    date_debut_sejour: date,
    duree_sejour: int,
    incapacite_permanente_superieure_50: bool,
    duree_deja_prise_en_charge: int,
    montant_debourse: Centimes,
    montant_pris_en_charge_par_autre_organisme: Centimes,
    en_pension: bool
) -> Response:
    quotient_familial_response = get_quotient_familial(menage)
    aide = get_catala_sejour_gite(
        date_naissance=date_naissance,
        date_debut_sejour=date_debut_sejour,
        duree_sejour=duree_sejour,
        incapacite_permanente_superieure_50=incapacite_permanente_superieure_50,
        duree_deja_prise_en_charge=duree_deja_prise_en_charge,
        montant_debourse=montant_debourse,
        montant_pris_en_charge_par_autre_organisme=montant_pris_en_charge_par_autre_organisme,
        quotient_familial=quotient_familial_response.value,
        en_pension=en_pension
    )
    aide.explanation["quotient_familial"] = quotient_familial_response.value
    aide.formatted_explanation = format_explanation(aide.explanation)
    return aide


def format_explanation(raw_explanation: Any) -> str:
    str_explanation = {
        "quotient_familial": raw_explanation["quotient_familial"],
        "duree_eligible": raw_explanation["duree_eligible"],
        "taux_jour": raw_explanation["taux_jour"],
        "duree_sejour": raw_explanation["duree_sejour"],
        "duree_deja_prise_en_charge": raw_explanation["duree_deja_prise_en_charge"],
        "aide": raw_explanation["aide"],
        "ineligibilite": raw_explanation["ineligibilite"]
    }
    template_explanation = """
        Quotient Familial : {quotient_familial}
        Durée éligible : {duree_eligible} jours
        Taux par jour : {taux_jour}
        Durée du séjour : {duree_sejour} jours
        Durée déjà prise en charge : {duree_deja_prise_en_charge} jours
        Aide calculée : {aide}
        Inéligibilités : {ineligibilite}
    """
    return textwrap.dedent(template_explanation.format(**str_explanation)).strip()
