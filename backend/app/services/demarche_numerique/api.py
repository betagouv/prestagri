"""
API functions for Demarche Numerique integration
"""
import json
from typing import Any, List

import requests

from app.services.properties import properties
from app.model import DNDossier, Annotation
from .models import ChampLabel
from .parsers import parse_dn_demarche, parse_dn_dossier, parse_annotation, get_champ_repetable_by_label

MISSING_DATA = "information manquante"
url = "https://demarche.numerique.gouv.fr/api/v2/graphql"  # TODO set as varenv properties


def get_pilotage_data() -> List[DNDossier]:
    """Fetch all dossiers from the demarche numerique pilotage API"""
    headers = {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer ' + properties.dn_pilotage_token
    }
    data = '{ "query": "{ demarche(number:'+ properties.dn_demarche_id +') { title dossiers { nodes {id state dateDepot datePassageEnInstruction dateDerniereModificationAnnotations demandeur { ... on PersonnePhysique {civilite} } champs { id label stringValue ... on RepetitionChamp { rows { champs {id label stringValue} } } } annotations {label stringValue ... on RepetitionChamp { rows { champs {id label stringValue} } } } } } } }" }'
    r = requests.post(url, headers=headers, data=data)
    return parse_dn_demarche(r.json())


def get_dn_dossier(dossier_number: str) -> DNDossier:
    """Fetch a specific dossier by its number"""
    headers = {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer ' + properties.dn_pilotage_token
    }
    data = '{ "query": "{ dossier(number: ' + dossier_number + ') { id state dateDepot datePassageEnInstruction dateDerniereModificationAnnotations demandeur { ... on PersonnePhysique {civilite} } champs { id label stringValue ... on RepetitionChamp { rows { champs {id label stringValue} } } } annotations {id label stringValue ... on RepetitionChamp { rows { champs {id label stringValue} } } } } }" }'

    r = requests.post(url, headers=headers, data=data)
    return parse_dn_dossier(r.json()["data"]["dossier"])


def create_dn_annotations(dossier_id: str, number: int) -> List[Annotation]:
    """Create annotations for a dossier"""
    headers = {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer ' + properties.dn_pilotage_token
    }
    data = {
        "query": "mutation dossierModifierAnnotations($input: DossierModifierAnnotationsInput!) { dossierModifierAnnotations(input: $input) { annotations { id label stringValue ... on RepetitionChamp { rows { champs { id label stringValue} } } } errors { message } clientMutationId } }",
        "variables": {
            "input": {
                "instructeurId": properties.dn_instructeurice_id,
                "dossierId": dossier_id,
                "annotations": [
                    {
                        "id": "Q2hhbXAtNjc3NjI1Mg==",
                        "value": {"repetition": number}
                    }
                ]
            }
        }
    }
    r = requests.post(url, headers=headers, data=json.dumps(data))
    raw = r.json()
    annotations = get_champ_repetable_by_label(raw["data"]["dossierModifierAnnotations"]["annotations"], ChampLabel.LABEL_INSTRUCTION_REPETABLE)
    return parse_annotation(annotations)


def fill_dn_decimal(dossier_id: str, field_id: str, value: float) -> Any:
    """Fill a decimal field in a dossier"""
    return fill_dn_field(dossier_id, field_id, {"decimalNumber": value})


def fill_dn_short_text(dossier_id: str, field_id: str, value: str) -> Any:
    """Fill a short text field in a dossier"""
    return fill_dn_field(dossier_id, field_id, {"text": value})


def fill_dn_long_text(dossier_id: str, field_id: str, value: str) -> Any:
    """Fill a long text field in a dossier"""
    return fill_dn_field(dossier_id, field_id, {"textarea": value})


def fill_dn_simple_choice(dossier_id: str, field_id: str, value: str) -> Any:
    """Fill a simple choice field in a dossier"""
    return fill_dn_field(dossier_id, field_id, {"dropDownList": value})


def fill_dn_field(dossier_id: str, field_id: str, value: Any) -> Any:
    """Generic function to fill any field in a dossier"""
    headers = {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer ' + properties.dn_pilotage_token
    }
    data = {
        "query": "mutation dossierModifierAnnotations($input: DossierModifierAnnotationsInput!) { dossierModifierAnnotations(input: $input) { annotations { id label stringValue ... on RepetitionChamp { rows { champs { id label stringValue} } } } errors { message } clientMutationId } }",
        "variables": {
            "input": {
                "instructeurId": properties.dn_instructeurice_id,
                "dossierId": dossier_id,
                "annotations": [
                    {
                        "id": field_id,
                        "value": value
                    }
                ]
            }
        }
    }
    r = requests.post(url, headers=headers, data=json.dumps(data))
    return r.json()
