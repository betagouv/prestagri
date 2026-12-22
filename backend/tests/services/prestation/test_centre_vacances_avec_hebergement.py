from datetime import date
from app.services.prestations.centre_vacances_avec_hebergement import get_centre_vacances_avec_hebergement
from app.model import Centimes
from tests.test_utils import create_menage_with_quotient


def test_classic():
    """Cas N°1 : séjour 3 jours classiques"""
    menage = create_menage_with_quotient(600)  # quotient familial = 600€
    resultat = get_centre_vacances_avec_hebergement(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=3,
        duree_deja_prise_en_charge=20,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        centre_agree=True
    )
    # Expected: 78.60€ (from Catala test)
    assert str(resultat.value) == '78.60€'
    # Verify quotient familial is correctly set in explanation
    assert str(resultat.explanation["quotient_familial"]) == '600.00€'
    # Verify duree_eligible
    assert resultat.explanation["duree_eligible"] == "3"


def test_trop_age():
    """Cas N°2 : séjour enfant trop âgé"""
    menage = create_menage_with_quotient(600)
    resultat = get_centre_vacances_avec_hebergement(
        menage=menage,
        date_naissance=date(year=1992, month=2, day=20),  # 34 years old in 2026
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=3,
        duree_deja_prise_en_charge=20,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        centre_agree=True
    )
    # Expected: 0.0€ (child is too old)
    assert str(resultat.value) == '0.00€'
    # Verify quotient familial is correctly set in explanation
    assert str(resultat.explanation["quotient_familial"]) == '600.00€'


def test_centre_non_agree():
    """Cas N°3 : séjour centre non agréé"""
    menage = create_menage_with_quotient(600)
    resultat = get_centre_vacances_avec_hebergement(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=3,
        duree_deja_prise_en_charge=20,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        centre_agree=False
    )
    # Expected: 0.0€ (center not approved)
    assert str(resultat.value) == '0.00€'
    # Verify quotient familial is correctly set in explanation
    assert str(resultat.explanation["quotient_familial"]) == '600.00€'


def test_sejour_moins_cher():
    """Cas N°4 : séjour moins cher que l'aide"""
    menage = create_menage_with_quotient(600)
    resultat = get_centre_vacances_avec_hebergement(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=3,
        duree_deja_prise_en_charge=20,
        montant_debourse=Centimes.from_euros_int(70),  # Very cheap stay
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        centre_agree=True
    )
    # Expected: 70.0€ (aid capped at actual cost)
    assert str(resultat.value) == '70.00€'
    # Verify quotient familial is correctly set in explanation
    assert str(resultat.explanation["quotient_familial"]) == '600.00€'


def test_famille_aisée():
    """Cas N°5 : famille aisée"""
    menage = create_menage_with_quotient(2000)  # High quotient familial
    resultat = get_centre_vacances_avec_hebergement(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=3,
        duree_deja_prise_en_charge=20,
        montant_debourse=Centimes.from_euros_int(70),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        centre_agree=True
    )
    # Expected: 0.0€ (family too wealthy)
    assert str(resultat.value) == '0.00€'
    # Verify quotient familial is correctly set in explanation
    assert str(resultat.explanation["quotient_familial"]) == '2000.00€'


def test_aide_deja_utilisee():
    """Cas N°6 : aide déjà utilisée (44 jours déjà pris en charge)"""
    menage = create_menage_with_quotient(600)
    resultat = get_centre_vacances_avec_hebergement(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=3,
        duree_deja_prise_en_charge=44,
        montant_debourse=Centimes.from_euros_int(70),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        centre_agree=True
    )
    # Expected: 26.20€ (only 1 day eligible: 45-44=1, rate for QF=600 is 26.20€)
    assert str(resultat.value) == '26.20€'
    # Verify duree_eligible is 1
    assert resultat.explanation["duree_eligible"] == "1"


def test_aide_surutilisee():
    """Cas N°7 : aide sur-utilisée (47 jours déjà pris en charge)"""
    menage = create_menage_with_quotient(600)
    resultat = get_centre_vacances_avec_hebergement(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=3,
        duree_deja_prise_en_charge=47,
        montant_debourse=Centimes.from_euros_int(70),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        centre_agree=True
    )
    # Expected: 0.0€ (no eligible days: 45-47=-2, min with 0 = 0)
    assert str(resultat.value) == '0.00€'
    # Verify duree_eligible is 0
    assert resultat.explanation["duree_eligible"] == "0"


def test_enfant_trop_jeune():
    """Cas N°8 : enfant trop jeune"""
    menage = create_menage_with_quotient(600)
    resultat = get_centre_vacances_avec_hebergement(
        menage=menage,
        date_naissance=date(year=2025, month=1, day=1),  # 1 year old in 2026
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        duree_deja_prise_en_charge=20,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        centre_agree=True
    )
    # Expected: 0.0€ (child is too young)
    assert str(resultat.value) == '0.00€'
    # Verify ineligibilite contains Enfant_trop_jeune
    assert "Enfant_trop_jeune" in resultat.explanation["ineligibilite"]


def test_duree_max():
    """Cas N°9 : durée maximale éligible (45 jours)"""
    menage = create_menage_with_quotient(600)
    resultat = get_centre_vacances_avec_hebergement(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=50,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        centre_agree=True
    )
    # Expected: 1179.00€ (45 days * 26.20€ = 1179€)
    assert str(resultat.value) == '1179.00€'
    # Verify duree_eligible is capped at 45
    assert resultat.explanation["duree_eligible"] == "45"


def test_enfant_18_ans():
    """Cas N°10 : enfant a exactement 18 ans au début du séjour"""
    menage = create_menage_with_quotient(600)
    resultat = get_centre_vacances_avec_hebergement(
        menage=menage,
        date_naissance=date(year=2008, month=2, day=20),  # exactly 18 years old
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        duree_deja_prise_en_charge=20,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        centre_agree=True
    )
    # Expected: 0.0€ (child is exactly 18, considered too old)
    assert str(resultat.value) == '0.00€'
    # Verify ineligibilite contains Enfant_trop_agé
    assert "Enfant_trop_age" in resultat.explanation["ineligibilite"]


def test_enfant_4_ans():
    """Cas N°11 : enfant a exactement 4 ans au début du séjour"""
    menage = create_menage_with_quotient(600)
    resultat = get_centre_vacances_avec_hebergement(
        menage=menage,
        date_naissance=date(year=2022, month=2, day=20),  # exactly 4 years old
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        duree_deja_prise_en_charge=20,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        centre_agree=True
    )
    # Expected: 0.0€ (child is exactly 4, considered too young)
    assert str(resultat.value) == '0.00€'
    # Verify ineligibilite contains Enfant_trop_jeune
    assert "Enfant_trop_jeune" in resultat.explanation["ineligibilite"]


def test_montant_partiellement_pris_en_charge():
    """Cas N°12 : montant partiellement pris en charge par un autre organisme"""
    menage = create_menage_with_quotient(600)
    resultat = get_centre_vacances_avec_hebergement(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=3,
        duree_deja_prise_en_charge=20,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(500),
        centre_agree=True
    )
    # Expected: 78.60€ (same as classic case)
    assert str(resultat.value) == '78.60€'


def test_montant_entierement_pris_en_charge():
    """Cas N°13 : montant entièrement pris en charge par un autre organisme"""
    menage = create_menage_with_quotient(600)
    resultat = get_centre_vacances_avec_hebergement(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=3,
        duree_deja_prise_en_charge=20,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(2000),
        centre_agree=True
    )
    # Expected: 0.0€ (fully covered by another organism)
    assert str(resultat.value) == '0.00€'
    # Verify ineligibilite contains Autre_organisme_financeur
    assert "Autre_organisme_financeur" in resultat.explanation["ineligibilite"]
