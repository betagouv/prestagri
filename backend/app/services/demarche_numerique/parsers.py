"""
Parsing functions for Demarche Numerique data
"""
from datetime import datetime
from locale import setlocale, LC_ALL
from typing import Any, List

from app.model import DNDossier, Prestation, Annotation, Champ, DossierState
from .models import ChampLabel, MISSING_DATA


def get_champ_by_label(dossier: Any, label: ChampLabel) -> Champ:
    """Get a single champ by its label from a dossier"""
    for champ in dossier:
        if champ["label"] == label.value:
            return Champ(
                id=champ["id"],
                value=champ["stringValue"]
            )
    return Champ(id=MISSING_DATA, value=MISSING_DATA)


def get_champ_repetable_by_label(dossier: Any, label: ChampLabel) -> List[Any]:
    """Get a repeatable champ (with rows) by its label from a dossier"""
    for champ in dossier:
        if champ["label"] == label.value:
            return champ["rows"]
    return []


def parse_dn_demarche(dn_data: Any) -> List[DNDossier]:
    """Parse a complete demarche response into a list of DNDossier"""
    dossiers = dn_data["data"]["demarche"]["dossiers"]["nodes"]
    parsed = []
    for dossier in dossiers:
        parsed.append(parse_dn_dossier(dossier))
    return parsed


def parse_dn_dossier(dossier: Any) -> DNDossier:
    """Parse a single dossier into a DNDossier object"""
    prestations = get_champ_repetable_by_label(dossier["champs"], ChampLabel.LABEL_PRESTATION_REPETABLE)
    annotations = get_champ_repetable_by_label(dossier["annotations"], ChampLabel.LABEL_INSTRUCTION_REPETABLE)
    return DNDossier(
        id=dossier["id"],
        state=DossierState(dossier["state"]),
        date_depot=datetime.fromisoformat(dossier["dateDepot"]),
        date_instruction=datetime.fromisoformat(dossier["datePassageEnInstruction"]) if dossier["datePassageEnInstruction"] else None,
        date_dernier_changement=datetime.fromisoformat(dossier["dateDerniereModificationAnnotations"]),
        matricule=get_champ_by_label(dossier["champs"], ChampLabel.LABEL_MATRICULE).value,
        affectation=get_champ_by_label(dossier["champs"], ChampLabel.LABEL_AFFECTATION).value,
        category=get_champ_by_label(dossier["champs"], ChampLabel.LABEL_CATEGORY).value,
        civilite=dossier["demandeur"]["civilite"],
        adresse=get_champ_by_label(dossier["champs"], ChampLabel.LABEL_ADDRESS).value,
        revenu_fiscal_reference=get_champ_by_label(dossier["champs"], ChampLabel.LABEL_REVENU_FISCAL).value,
        date_naissance=get_champ_by_label(dossier["champs"], ChampLabel.LABEL_BIRTHDATE).value,
        prestations=parse_prestation(prestations, dossier),
        annotations=parse_annotation(annotations),
    )


def parse_prestation(prestations: List[Any], dossier: Any) -> List[Prestation]:
    """Parse a list of prestation data into Prestation objects"""
    result = []
    for p in prestations:
        champs = p["champs"]
        prestation = Prestation(
            id=get_champ_by_label(champs, ChampLabel.LABEL_TYPE_PRESTATION).id,
            type=get_champ_by_label(champs, ChampLabel.LABEL_TYPE_PRESTATION).value,
            enfant=get_champ_by_label(champs, ChampLabel.LABEL_ENFANT_CONCERNE).value,
            calcul_data={}
        )
        # Import here to avoid circular dependencies
        from .prestation_parsers import (
            parse_data_for_aide_scolarite_data,
            parse_data_for_enfant_handicap_data,
            parse_data_for_sejour_loisir_sans_hebergement_data,
            parse_data_for_centre_vacances_data,
        )
        from app.model import PrestationType

        match prestation.type:
            case PrestationType.AIDE_SCOLARITE.value:
                prestation.calcul_data = parse_data_for_aide_scolarite_data(p, dossier)
            case PrestationType.ENFANT_HANDICAP.value:
                prestation.calcul_data = parse_data_for_enfant_handicap_data(p)
            case PrestationType.SEJOUR_LOISIR_SANS_HEBERGEMENT.value:
                prestation.calcul_data = parse_data_for_sejour_loisir_sans_hebergement_data(p, dossier)
            case PrestationType.CENTRE_VACANCES.value:
                prestation.calcul_data = parse_data_for_centre_vacances_data(p, dossier)
        result.append(prestation)
    return result


def parse_annotation(annotations: List[Any]) -> List[Annotation]:
    """Parse a list of annotation data into Annotation objects"""
    result = []
    for a in annotations:
        champs = a["champs"]
        result.append(Annotation(
            type=get_champ_by_label(champs, ChampLabel.LABEL_ANNOTATION_TYPE_PRESTATION),
            beneficiaire=get_champ_by_label(champs, ChampLabel.LABEL_BENEFICIAIRE),
            associated_prestation_id=get_champ_by_label(champs, ChampLabel.LABEL_ASSOCIATED_PRESTATION),
            simulation_montant=get_champ_by_label(champs, ChampLabel.LABEL_SIMULATION_AMOUNT),
            simulation_explication=get_champ_by_label(champs, ChampLabel.LABEL_SIMULATION_EXPLANATION),
            simulation_QF=get_champ_by_label(champs, ChampLabel.LABEL_SIMULATION_QF),
            montant_retenu=get_champ_by_label(champs, ChampLabel.LABEL_MONTANT_RETENU),
            qf_retenu=get_champ_by_label(champs, ChampLabel.LABEL_QF_RETENU),
        ))
    return result


def parse_date(date_str: str) -> datetime:
    """Parse a French date string into a datetime object"""
    setlocale(LC_ALL, "fr_FR.utf8")
    return datetime.strptime(date_str, "%d %B %Y")
