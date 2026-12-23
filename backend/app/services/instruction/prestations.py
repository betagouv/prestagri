"""
Computation functions for Instruction service
"""
from app.model import Prestation, Response, Centimes
from app.services.aide_scolarite import get_aide_scolarite
from app.services.prestations.handicap import get_aide_handicap_moins_20ans
from app.services.prestations.sejour_loisir_sans_hebergement import get_sejour_loisir_sans_hebergement
from app.services.prestations.centre_vacances_avec_hebergement import get_centre_vacances_avec_hebergement


def compute_aide_scolarite(prestation: Prestation) -> Response[Centimes]:
    """Compute aide scolarite for a prestation"""
    data = prestation.calcul_data
    return get_aide_scolarite(
        menage=data["menage"],
        etudiant_fiscalement_independant=data["etudiant_fiscalement_independant"],
        trajet_domicile_agent=data["trajet_domicile_agent"],
        trajet_domicile_etudiant=data["trajet_domicile_etudiant"],
        montant_materiel_specifique=data["montant_materiel_specifique"],
        etudiant_post_bac=data["etudiant_post_bac"]
    )


def compute_aide_handicap_moins_20ans(prestation: Prestation) -> Response[Centimes]:
    """Compute aide handicap for a prestation"""
    data = prestation.calcul_data
    result = get_aide_handicap_moins_20ans(
        annee_demandee=data["annee_demandee"],
        date_naissance=data["date_naissance"],
        date_fin_validite=data["date_fin_validite"],
        pourcentage_incapacite_permanente=data["pourcentage_incapacite_permanente"],
        pourcentage_hors_internat=100-data["pourcentage_en_internat"],
    )
    result.explanation["quotient_familial"] = 0
    return result


def compute_aide_hebergement_sans_sejour(prestation: Prestation) -> Response[Centimes]:
    """Compute aide hebergement sans sejour for a prestation"""
    data = prestation.calcul_data
    result = get_sejour_loisir_sans_hebergement(
        menage=data["menage"],
        date_naissance=data["date_naissance"],
        date_debut_sejour=data["date_debut_sejour"],
        duree_sejour=data["duree_sejour"],
        montant_debourse=data["montant_debourse"],
        montant_pris_en_charge_par_autre_organisme=data.get("montant_pris_en_charge_par_autre_organisme", Centimes.from_euros_int(0)),
        centre_agree=data["centre_agree"]
    )
    return result


def compute_centre_vacances(prestation: Prestation) -> Response[Centimes]:
    """Compute centre vacances for a prestation"""
    data = prestation.calcul_data
    result = get_centre_vacances_avec_hebergement(
        menage=data["menage"],
        date_naissance=data["date_naissance"],
        date_debut_sejour=data["date_debut_sejour"],
        duree_sejour=data["duree_sejour"],
        duree_deja_prise_en_charge=data["duree_deja_prise_en_charge"],
        montant_debourse=data["montant_debourse"],
        montant_pris_en_charge_par_autre_organisme=data["montant_pris_en_charge_par_autre_organisme"],
        centre_agree=data["centre_agree"]
    )
    return result
