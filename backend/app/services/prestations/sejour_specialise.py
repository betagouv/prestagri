import textwrap
from typing import Any
from datetime import date

from app.catala.aides import get_catala_sejour_specialise
from app.model import Response, Centimes, Menage


def get_sejour_specialise(
    date_fin_sejour: date,
    duree_sejour: int,
    duree_deja_prise_en_charge: int,
    montant_debourse: Centimes,
    montant_pris_en_charge_par_autre_organisme: Centimes
) -> Response:
    aide = get_catala_sejour_specialise(
        date_fin_sejour=date_fin_sejour,
        duree_sejour=duree_sejour,
        duree_deja_prise_en_charge=duree_deja_prise_en_charge,
        montant_debourse=montant_debourse,
        montant_pris_en_charge_par_autre_organisme=montant_pris_en_charge_par_autre_organisme
    )
    aide.formatted_explanation = format_explanation(aide.explanation)
    return aide


def format_explanation(raw_explanation: Any) -> str:
    str_explanation = {
        "duree_eligible": raw_explanation["duree_eligible"],
        "allocation_differentielle_possible": raw_explanation["allocation_differentielle_possible"],
        "taux_jour": raw_explanation["taux_jour"],
        "duree_sejour": raw_explanation["duree_sejour"],
        "duree_deja_prise_en_charge": raw_explanation["duree_deja_prise_en_charge"],
        "aide": raw_explanation["aide"],
        "ineligibilite": raw_explanation["ineligibilite"],
        "versement_pas_avant": raw_explanation["versement_pas_avant"]
    }
    template_explanation = """
        Durée éligible : {duree_eligible} jours
        Allocation différentielle possible : {allocation_differentielle_possible}
        Taux par jour : {taux_jour}
        Durée du séjour : {duree_sejour} jours
        Durée déjà prise en charge : {duree_deja_prise_en_charge} jours
        Aide calculée : {aide}
        Inéligibilités : {ineligibilite}
        Versement pas avant : {versement_pas_avant}
    """
    return textwrap.dedent(template_explanation.format(**str_explanation)).strip()
