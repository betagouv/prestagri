from datetime import date
from app.services.prestations.sejour_specialise import get_sejour_specialise
from app.model import Centimes


def test_classique():
    """Cas N°1 : séjour spécialisé classique"""
    resultat = get_sejour_specialise(
        date_fin_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    # Expected: 239.60€ (10 days * 23.96€ = 239.60€)
    assert str(resultat.value) == '239.60€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "23.96€"
    assert resultat.explanation["allocation_differentielle_possible"] == "false"


def test_prise_en_charge_partielle():
    """Cas N°2 : séjour avec prise en charge partielle par un autre organisme"""
    resultat = get_sejour_specialise(
        date_fin_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(1900)
    )
    # Expected: 100.00€ (2000 - 1900 = 100, capped at 100)
    assert str(resultat.value) == '100.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "23.96€"
    assert resultat.explanation["allocation_differentielle_possible"] == "true"


def test_prise_en_charge_totale():
    """Cas N°3 : séjour entièrement pris en charge par un autre organisme"""
    resultat = get_sejour_specialise(
        date_fin_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(2000)
    )
    # Expected: 0.0€ (fully covered by another organism)
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "23.96€"
    assert "Autre_organisme_financeur" in resultat.explanation["ineligibilite"]
    assert resultat.explanation["allocation_differentielle_possible"] == "true"


def test_duree_limite_annee():
    """Cas N°4 : durée éligible limitée par le plafond annuel (45 jours)"""
    resultat = get_sejour_specialise(
        date_fin_sejour=date(year=2026, month=2, day=20),
        duree_sejour=30,
        duree_deja_prise_en_charge=20,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    # Expected: 599.00€ (25 days * 23.96€ = 599.00€)
    assert str(resultat.value) == '599.00€'
    assert resultat.explanation["duree_eligible"] == "25"
    assert resultat.explanation["taux_jour"] == "23.96€"


def test_duree_max_45_jours():
    """Cas N°5 : durée éligible limitée par la durée du séjour (45 jours max)"""
    resultat = get_sejour_specialise(
        date_fin_sejour=date(year=2026, month=2, day=20),
        duree_sejour=60,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(3000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    # Expected: 1078.20€ (45 days * 23.96€ = 1078.20€)
    assert str(resultat.value) == '1078.20€'
    assert resultat.explanation["duree_eligible"] == "45"
    assert resultat.explanation["taux_jour"] == "23.96€"


def test_duree_eligible_nulle():
    """Cas N°6 : durée éligible nulle (trop de jours déjà pris en charge)"""
    resultat = get_sejour_specialise(
        date_fin_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_deja_prise_en_charge=50,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    # Expected: 0.0€ (no eligible days: 45-50=-5, min with 0 = 0)
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "0"
    assert resultat.explanation["taux_jour"] == "23.96€"


def test_montant_inferieur():
    """Cas N°7 : montant déboursé inférieur à l'aide calculée"""
    resultat = get_sejour_specialise(
        date_fin_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(100),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    # Expected: 100.00€ (capped at actual cost)
    assert str(resultat.value) == '100.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "23.96€"


def test_allocation_differentielle():
    """Cas N°8 : allocation différentielle possible (montant pris en charge partiel)"""
    resultat = get_sejour_specialise(
        date_fin_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_deja_prise_en_charge=40,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(500)
    )
    # Expected: 119.80€ (5 days * 23.96€ = 119.80€)
    assert str(resultat.value) == '119.80€'
    assert resultat.explanation["duree_eligible"] == "5"
    assert resultat.explanation["taux_jour"] == "23.96€"
    assert resultat.explanation["allocation_differentielle_possible"] == "true"


def test_pas_allocation_differentielle():
    """Cas N°9 : allocation différentielle non nécessaire (pas de prise en charge externe)"""
    resultat = get_sejour_specialise(
        date_fin_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    # Expected: 239.60€ (10 days * 23.96€ = 239.60€)
    assert str(resultat.value) == '239.60€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "23.96€"
    assert resultat.explanation["allocation_differentielle_possible"] == "false"


def test_prise_en_charge_partielle_faible_montant():
    """Cas N°10 : prise en charge partielle avec montant déboursé faible"""
    resultat = get_sejour_specialise(
        date_fin_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(100),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(50)
    )
    # Expected: 50.00€ (100 - 50 = 50, capped at 50)
    assert str(resultat.value) == '50.00€'
    assert resultat.explanation["duree_eligible"] == "5"
    assert resultat.explanation["taux_jour"] == "23.96€"
    assert resultat.explanation["allocation_differentielle_possible"] == "true"


def test_prise_en_charge_depassant_montant():
    """Cas N°11 : prise en charge partielle dépassant le montant déboursé"""
    resultat = get_sejour_specialise(
        date_fin_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(2500)
    )
    # Expected: 0.0€ (fully covered by another organism)
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "23.96€"
    assert "Autre_organisme_financeur" in resultat.explanation["ineligibilite"]
    assert resultat.explanation["allocation_differentielle_possible"] == "true"


def test_duree_limite_45():
    """Cas N°12 : durée déjà prise en charge à la limite (45 jours)"""
    resultat = get_sejour_specialise(
        date_fin_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_deja_prise_en_charge=45,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    # Expected: 0.0€ (no eligible days: 45-45=0)
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "0"
    assert resultat.explanation["taux_jour"] == "23.96€"
    assert resultat.explanation["allocation_differentielle_possible"] == "true"


def test_combinaison():
    """Cas N°13 : prise en charge partielle avec durée limitée"""
    resultat = get_sejour_specialise(
        date_fin_sejour=date(year=2026, month=2, day=20),
        duree_sejour=30,
        duree_deja_prise_en_charge=20,
        montant_debourse=Centimes.from_euros_int(1500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(300)
    )
    # Expected: 599.00€ (25 days * 23.96€ = 599.00€)
    assert str(resultat.value) == '599.00€'
    assert resultat.explanation["duree_eligible"] == "25"
    assert resultat.explanation["taux_jour"] == "23.96€"
    assert resultat.explanation["allocation_differentielle_possible"] == "true"
