"""
Prestation-specific parsing functions for Demarche Numerique
"""
from datetime import datetime
from typing import Any

from app.model import Menage, FoyerFiscal, Trajet, Centimes
from app.utils import to_bool
from .models import ChampLabel, MISSING_DATA
from .parsers import get_champ_by_label, parse_date


def parse_data_for_aide_scolarite_data(raw_prestation: Any, raw_dn_dossier: Any) -> Any:
    """
    Parse data for Aide Scolarite prestation

    Returns a dict with:
    - menage: Menage
    - etudiant_fiscalement_independant: FoyerFiscal | None
    - trajet_domicile_agent: Trajet
    - trajet_domicile_etudiant: Trajet | None
    - montant_materiel_specifique: Centimes | None
    - etudiant_post_bac: bool
    """
    menage = Menage(
        beneficiaire_porteur_handicap=to_bool(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_ENFANT_PORTEUR_HANDICAP).value),
        garde_alternee=to_bool(get_champ_by_label(raw_dn_dossier["champs"], ChampLabel.LABEL_ENFANT_GARDE_ALTERNEE).value),
        parent_isole=to_bool(get_champ_by_label(raw_dn_dossier["champs"], ChampLabel.LABEL_PARENT_ISOLE).value),
        outre_mer=to_bool(get_champ_by_label(raw_dn_dossier["champs"], ChampLabel.LABEL_OUTRE_MER).value),
        membres=[FoyerFiscal(
            revenu=Centimes.from_euros_int(int(get_champ_by_label(raw_dn_dossier["champs"], ChampLabel.LABEL_REVENU_FISCAL).value)),
            personnes=int(get_champ_by_label(raw_dn_dossier["champs"], ChampLabel.LABEL_AVIS_IMPOTS_DEPENDANTS).value or "0")
        )]
    )

    revenu_fiscal_enfant = get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_REVENU_FISCAL_ENFANT).value
    etudiant_fiscalement_independant = None if (revenu_fiscal_enfant == MISSING_DATA) else FoyerFiscal(
        revenu=Centimes.from_euros_int(int(revenu_fiscal_enfant)),
        personnes=int(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_AVIS_IMPOTS_DEPENDANTS_ENFANT).value)
    )

    trajet_domicile_agent = Trajet(
        distance_km=int(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_DISTANCE_AGENT_ECOLE).value),
        duree_minutes=int(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_DUREE_AGENT_ECOLE).value or "0"),
    )

    duree_trajet_domicile_enfant = get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_DUREE_ENFANT_ECOLE).value
    trajet_domicile_etudiant = None if duree_trajet_domicile_enfant == MISSING_DATA else Trajet(
        distance_km=int(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_DISTANCE_ENFANT_ECOLE).value),
        duree_minutes=int(duree_trajet_domicile_enfant),
    )

    champ_materiel_specifique = get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_MATERIEL_SPECIFIQUE).value
    montant_materiel_specifique = None if champ_materiel_specifique == MISSING_DATA else Centimes.from_euros_int(int(champ_materiel_specifique))
    etudiant_post_bac = to_bool(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_ENFANT_ETUDES_SUPERIEURES).value)

    return {
        "menage": menage,
        "etudiant_fiscalement_independant": etudiant_fiscalement_independant,
        "trajet_domicile_agent": trajet_domicile_agent,
        "trajet_domicile_etudiant": trajet_domicile_etudiant,
        "montant_materiel_specifique": montant_materiel_specifique,
        "etudiant_post_bac": etudiant_post_bac
    }


def parse_data_for_enfant_handicap_data(raw_prestation: Any) -> Any:
    """
    Parse data for Enfant Handicap prestation

    Returns a dict with:
    - annee_demandee: int
    - date_naissance: datetime
    - date_fin_validite: datetime
    - pourcentage_incapacite_permanente: int
    - pourcentage_en_internat: int
    """
    return {
        "annee_demandee": int(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_ANNEE_DEMANDEE).value),
        "date_naissance": parse_date(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_NAISSANCE_ENFANT).value),
        "date_fin_validite": parse_date(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_FIN_AEEH).value),
        "pourcentage_incapacite_permanente": int(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_POURCENTAGE_INCAPACITE).value),
        "pourcentage_en_internat": int(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_POURCENTAGE_EN_INTERNAT).value),
    }


def parse_data_for_sejour_loisir_sans_hebergement_data(raw_prestation: Any, raw_dn_dossier: Any) -> Any:
    """
    Parse data for Séjour Loisir Sans Hébergement prestation

    Returns a dict with:
    - menage: Menage
    - date_naissance: datetime
    - date_debut_sejour: datetime
    - duree_sejour: float
    - montant_debourse: Centimes
    - centre_agree: bool
    """
    menage = Menage(
        beneficiaire_porteur_handicap=to_bool(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_ENFANT_PORTEUR_HANDICAP).value),
        garde_alternee=to_bool(get_champ_by_label(raw_dn_dossier["champs"], ChampLabel.LABEL_ENFANT_GARDE_ALTERNEE).value),
        parent_isole=to_bool(get_champ_by_label(raw_dn_dossier["champs"], ChampLabel.LABEL_PARENT_ISOLE).value),
        outre_mer=to_bool(get_champ_by_label(raw_dn_dossier["champs"], ChampLabel.LABEL_OUTRE_MER).value),
        membres=[FoyerFiscal(
            revenu=Centimes.from_euros_int(int(get_champ_by_label(raw_dn_dossier["champs"], ChampLabel.LABEL_REVENU_FISCAL).value)),
            personnes=int(get_champ_by_label(raw_dn_dossier["champs"], ChampLabel.LABEL_AVIS_IMPOTS_DEPENDANTS).value or "0")
        )]
    )

    return {
        "menage": menage,
        "date_naissance": parse_date(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_NAISSANCE_ENFANT).value),
        "date_debut_sejour": parse_date(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_DATE_DEBUT_SEJOUR).value),
        "duree_sejour": float(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_DUREE_SEJOUR).value),
        "montant_debourse": Centimes.from_euros_int(int(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_MONTANT_DEBOURSE_SEJOUR).value)),
        "centre_agree": to_bool(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_CENTRE_AGREE).value),
    }


def parse_data_for_centre_vacances_data(raw_prestation: Any, raw_dn_dossier: Any) -> Any:
    menage = Menage(
        beneficiaire_porteur_handicap=to_bool(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_ENFANT_PORTEUR_HANDICAP).value),
        garde_alternee=to_bool(get_champ_by_label(raw_dn_dossier["champs"], ChampLabel.LABEL_ENFANT_GARDE_ALTERNEE).value),
        parent_isole=to_bool(get_champ_by_label(raw_dn_dossier["champs"], ChampLabel.LABEL_PARENT_ISOLE).value),
        outre_mer=to_bool(get_champ_by_label(raw_dn_dossier["champs"], ChampLabel.LABEL_OUTRE_MER).value),
        membres=[FoyerFiscal(
            revenu=Centimes.from_euros_int(int(get_champ_by_label(raw_dn_dossier["champs"], ChampLabel.LABEL_REVENU_FISCAL).value)),
            personnes=int(get_champ_by_label(raw_dn_dossier["champs"], ChampLabel.LABEL_AVIS_IMPOTS_DEPENDANTS).value or "0")
        )]
    )

    duree_deja_prise_en_charge_value = get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_DUREE_DEJA_PRISE_EN_CHARGE).value
    montant_pris_en_charge_value = get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_MONTANT_PRISE_EN_CHARGE_AUTRE_ORGANISME).value

    return {
        "menage": menage,
        "date_naissance": parse_date(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_NAISSANCE_ENFANT).value),
        "date_debut_sejour": parse_date(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_DATE_DEBUT_SEJOUR).value),
        "duree_sejour": int(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_DUREE_SEJOUR).value),
        "duree_deja_prise_en_charge": int(duree_deja_prise_en_charge_value) if duree_deja_prise_en_charge_value != MISSING_DATA else 0,
        "montant_debourse": Centimes.from_euros_int(int(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_MONTANT_DEBOURSE_SEJOUR).value)),
        "montant_pris_en_charge_par_autre_organisme": Centimes.from_euros_int(int(montant_pris_en_charge_value)) if montant_pris_en_charge_value != MISSING_DATA else Centimes.from_euros_int(0),
        "centre_agree": to_bool(get_champ_by_label(raw_prestation["champs"], ChampLabel.LABEL_CENTRE_AGREE).value),
    }
