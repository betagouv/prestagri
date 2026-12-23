import textwrap
from typing import Any
from datetime import date

from app.catala.aides import get_catala_aide_logement
from app.model import Response, Centimes


def get_aide_logement(
    date_demande: date,
    date_demenagement: date,
    date_demande_precedente: date | None,
    montant_debourse: Centimes,
    montant_pris_en_charge_par_autre_organisme: Centimes,
    jeune_menage: bool,
    inclus_personne_en_situation_de_handicap: bool,
    nb_membres_du_foyer: int,
    dont_personnes_a_charge: int,
    revenu_fiscal_reference: Centimes
) -> Response:
    aide = get_catala_aide_logement(
        date_demande=date_demande,
        date_demenagement=date_demenagement,
        date_demande_precedente=date_demande_precedente,
        montant_debourse=montant_debourse,
        montant_pris_en_charge_par_autre_organisme=montant_pris_en_charge_par_autre_organisme,
        jeune_menage=jeune_menage,
        inclus_personne_en_situation_de_handicap=inclus_personne_en_situation_de_handicap,
        nb_membres_du_foyer=nb_membres_du_foyer,
        dont_personnes_a_charge=dont_personnes_a_charge,
        revenu_fiscal_reference=revenu_fiscal_reference
    )
    aide.formatted_explanation = format_explanation(aide.explanation)
    return aide


def format_explanation(raw_explanation: Any) -> str:
    str_explanation = {
        "ineligibilite": raw_explanation["ineligibilite"],
        "pourcentage": raw_explanation["pourcentage"],
        "aide": raw_explanation["aide"]
    }
    template_explanation = """
        Inéligibilités : {ineligibilite}
        Pourcentage : {pourcentage}%
        Aide calculée : {aide}
    """
    return textwrap.dedent(template_explanation.format(**str_explanation)).strip()
