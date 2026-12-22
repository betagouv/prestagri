import textwrap
from typing import Any
from datetime import date

from app.catala.aides import get_catala_sejour_maison_repos
from app.model import Response, Centimes


def get_sejour_maison_repos(
    prescription_medicale: bool,
    etablissement_agree: bool,
    duree_sejour: int,
    date_debut_sejour: date,
    date_naissance_enfants: list[date],
    nb_jours_deja_pris_en_charge_annee_civile: int
) -> Response:
    aide = get_catala_sejour_maison_repos(
        prescription_medicale=prescription_medicale,
        etablissement_agree=etablissement_agree,
        duree_sejour=duree_sejour,
        date_debut_sejour=date_debut_sejour,
        date_naissance_enfants=date_naissance_enfants,
        nb_jours_deja_pris_en_charge_annee_civile=nb_jours_deja_pris_en_charge_annee_civile
    )
    aide.formatted_explanation = format_explanation(aide.explanation)
    return aide


def format_explanation(raw_explanation: Any) -> str:
    # Format enfants_eligibles as a string of dates
    enfants_eligibles_list = raw_explanation["enfants_eligibles"]
    if isinstance(enfants_eligibles_list, list):
        enfants_eligibles_str = ", ".join([str(d) for d in enfants_eligibles_list])
    else:
        enfants_eligibles_str = str(enfants_eligibles_list)

    str_explanation = {
        "ineligibilite": raw_explanation["ineligibilite"],
        "duree_eligible": raw_explanation["duree_eligible"],
        "enfants_eligibles": enfants_eligibles_str,
        "taux_jour": raw_explanation["taux_jour"],
        "aide": raw_explanation["aide"]
    }
    template_explanation = """
        Inéligibilités : {ineligibilite}
        Durée éligible : {duree_eligible} jours
        Enfants éligibles : {enfants_eligibles}
        Taux par jour : {taux_jour}
        Aide calculée : {aide}
    """
    return textwrap.dedent(template_explanation.format(**str_explanation)).strip()
