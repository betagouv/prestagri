"""
Main instruction service functions
"""
from typing import Any, List, Dict, Tuple

from app.services.demarche_numerique import get_dn_dossier, create_dn_annotations, fill_dn_short_text, fill_dn_simple_choice, fill_dn_long_text
from app.model import DNDossier, Annotation, Prestation, Centimes, Response, PrestationType
from .prestations import compute_aide_scolarite, compute_aide_handicap_moins_20ans, compute_aide_hebergement_sans_sejour, compute_centre_vacances


def prefill_dossier_annotations(dossier_number: str) -> Any:
    """Prefill dossier annotations with calculated values"""
    dn_dossier = get_dn_dossier(dossier_number)
    created = create_annotations(dn_dossier.id, dn_dossier)
    annotations = created if created else dn_dossier.annotations
    filled = fill_annotations(dn_dossier.id, dn_dossier.prestations, annotations)
    return {
        "filled": filled,
        "created": created,
        "dn": dn_dossier,
    }


def create_annotations(dossier_id: str, dn_dossier: DNDossier) -> List[Annotation]:
    """Create missing annotations for a dossier"""
    missing_annotations_number = len(dn_dossier.prestations) - len(dn_dossier.annotations)
    return create_dn_annotations(dossier_id, missing_annotations_number) if missing_annotations_number > 0 else []


def fill_annotations(dossier_id: str, prestations: List[Prestation], annotations: List[Annotation]) -> Dict[str, Tuple[Prestation, Annotation]]:
    """Fill annotations with calculated values"""
    associated_annotations = identify_associated_annotations(prestations, annotations)
    for prestation_id in associated_annotations.keys():
        (prestation, annotation) = associated_annotations[prestation_id]
        fill_dn_short_text(dossier_id, annotation.beneficiaire.id, prestation.enfant)
        fill_dn_simple_choice(dossier_id, annotation.type.id, prestation.type)
        fill_dn_short_text(dossier_id, annotation.associated_prestation_id.id, prestation.id)

        response = Response(value=Centimes(valeur=0), explanation={"quotient_familial": "0"})

        # Use match-case (switch) to handle different prestation types
        match prestation.type:
            case PrestationType.AIDE_SCOLARITE.value:
                response = compute_aide_scolarite(prestation)
            case PrestationType.ENFANT_HANDICAP.value:
                response = compute_aide_handicap_moins_20ans(prestation)
            case PrestationType.SEJOUR_LOISIR_SANS_HEBERGEMENT.value:
                response = compute_aide_hebergement_sans_sejour(prestation)
            case PrestationType.CENTRE_VACANCES.value:
                response = compute_centre_vacances(prestation)

        fill_dn_short_text(dossier_id, annotation.simulation_QF.id, str(response.explanation["quotient_familial"]))
        fill_dn_short_text(dossier_id, annotation.simulation_montant.id, str(response.value))
        fill_dn_long_text(dossier_id, annotation.simulation_explication.id, response.formatted_explanation)

    return associated_annotations


def identify_associated_annotations(
    prestations: List[Prestation],
    annotations: List[Annotation]
) -> Dict[str, Tuple[Prestation, Annotation]]:
    """
    Match prestations with their corresponding annotations based on associated_prestation_id.

    Args:
        prestations: List of prestations from the dossier
        annotations: List of annotations from the dossier

    Returns:
        Dictionary mapping prestation IDs to (prestation, annotation) tuples
    """
    # Create a mapping of annotation_id to annotation for O(1) lookups
    annotation_map = {a.associated_prestation_id.value: a for a in annotations}

    result = {}

    # First pass: match prestations with annotations by ID
    for prestation in prestations:
        if prestation.id in annotation_map:
            result[prestation.id] = (prestation, annotation_map[prestation.id])
            del annotation_map[prestation.id]

    # Second pass: assign remaining annotations to unmatched prestations
    remaining_annotations = list(annotation_map.values())
    for prestation in prestations:
        if prestation.id not in result and remaining_annotations:
            result[prestation.id] = (prestation, remaining_annotations.pop(0))

    return result
