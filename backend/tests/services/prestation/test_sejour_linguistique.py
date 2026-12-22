from datetime import date
from app.services.prestations.sejour_linguistique import get_sejour_linguistique
from app.model import Centimes
from tests.test_utils import create_menage_with_quotient


def test_classic():
    """Cas N°1 : sejour linguistique 3 jours classiques"""
    menage = create_menage_with_quotient(600)  # quotient familial = 600€
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=3,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=10,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    # Expected: 78.45€ (3 days * 26.15€ = 78.45€)
    assert str(resultat.value) == '78.45€'
    # Verify quotient familial is correctly set in explanation
    assert str(resultat.explanation["quotient_familial"]) == '600.00€'
    # Verify duree_eligible
    assert resultat.explanation["duree_eligible"] == "3"


def test_trop_age():
    """Cas N°2 : sejour linguistique enfant trop age"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=1992, month=2, day=20),  # 34 years old in 2026
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=3,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=10,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    # Expected: 0.0€ (child is too old)
    assert str(resultat.value) == '0.00€'
    # Verify quotient familial is correctly set in explanation
    assert str(resultat.explanation["quotient_familial"]) == '600.00€'


def test_en_periode_scolaire():
    """Cas N°3 : sejour linguistique en periode scolaire"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_sejour_hors_vacances_scolaire=5,  # More than 3 days outside school holidays
        nb_jours_deja_pris_en_charge_annee_civile=10,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    # Expected: 0.0€ (stay during school period)
    assert str(resultat.value) == '0.00€'
    # Verify ineligibilite contains Sejour_en_periode_scolaire
    assert "Sejour_en_periode_scolaire" in resultat.explanation["ineligibilite"]


def test_sejour_moins_cher():
    """Cas N°4 : sejour linguistique moins cher que l'aide"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=3,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=10,
        montant_debourse=Centimes.from_euros_int(70),  # Very cheap stay
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    # Expected: 70.0€ (aid capped at actual cost)
    assert str(resultat.value) == '70.00€'
    # Verify quotient familial is correctly set in explanation
    assert str(resultat.explanation["quotient_familial"]) == '600.00€'


def test_famille_aisée():
    """Cas N°5 : famille aisée"""
    menage = create_menage_with_quotient(2000)  # High quotient familial
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=3,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=10,
        montant_debourse=Centimes.from_euros_int(70),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    # Expected: 0.0€ (family too wealthy)
    assert str(resultat.value) == '0.00€'
    # Verify quotient familial is correctly set in explanation
    assert str(resultat.explanation["quotient_familial"]) == '2000.00€'


def test_aide_deja_utilisee():
    """Cas N°6 : aide déjà utilisée (18 jours déjà pris en charge)"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=18,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    # Expected: 78.45€ (only 3 days eligible: 21-18=3, rate for QF=600 is 26.15€)
    assert str(resultat.value) == '78.45€'
    # Verify duree_eligible is 3
    assert resultat.explanation["duree_eligible"] == "3"


def test_aide_surutilisee():
    """Cas N°7 : aide sur-utilisée (25 jours déjà pris en charge)"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=25,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    # Expected: 0.0€ (no eligible days: 21-25=-4, min with 0 = 0)
    assert str(resultat.value) == '0.00€'
    # Verify duree_eligible is 0
    assert resultat.explanation["duree_eligible"] == "0"


def test_enfant_18_ans():
    """Cas N°8 : enfant a exactement 18 ans au début du séjour"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2008, month=2, day=20),  # exactly 18 years old
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=10,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    # Expected: 0.0€ (child is exactly 18, considered too old)
    assert str(resultat.value) == '0.00€'
    # Verify ineligibilite contains Enfant_trop_age
    assert "Enfant_trop_age" in resultat.explanation["ineligibilite"]


def test_duree_max():
    """Cas N°9 : durée maximale éligible (21 jours)"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=30,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    # Expected: 549.15€ (21 days * 26.15€ = 549.15€)
    assert str(resultat.value) == '549.15€'
    # Verify duree_eligible is capped at 21
    assert resultat.explanation["duree_eligible"] == "21"


def test_montant_partiellement_pris_en_charge():
    """Cas N°10 : montant partiellement pris en charge par un autre organisme"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=3,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=10,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(500)
    )
    # Expected: 78.45€ (same as classic case)
    assert str(resultat.value) == '78.45€'


def test_montant_entierement_pris_en_charge():
    """Cas N°11 : montant entièrement pris en charge par un autre organisme"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=3,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=10,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(2000)
    )
    # Expected: 0.0€ (fully covered by another organism)
    assert str(resultat.value) == '0.00€'
    # Verify ineligibilite contains Autre_organisme_financeur
    assert "Autre_organisme_financeur" in resultat.explanation["ineligibilite"]


def test_sejour_hors_vacances_3_jours():
    """Cas N°12 : séjour avec 3 jours hors vacances scolaires (autorisé)"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_sejour_hors_vacances_scolaire=3,  # Exactly 3 days outside school holidays (allowed)
        nb_jours_deja_pris_en_charge_annee_civile=10,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    # Expected: 261.50€ (10 days eligible: min(10, 21-10=11) = 10, rate for QF=600 is 26.15€)
    assert str(resultat.value) == '261.50€'
    # Verify duree_eligible is 10
    assert resultat.explanation["duree_eligible"] == "10"
