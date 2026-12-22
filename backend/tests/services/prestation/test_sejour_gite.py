from datetime import date
from app.services.prestations.sejour_gite import get_sejour_gite
from app.model import Centimes
from tests.test_utils import create_menage_with_quotient


def test_classique_pension():
    """Cas N°1 : séjour gîte classique en pension avec quotient familial bas"""
    menage = create_menage_with_quotient(500)
    resultat = get_sejour_gite(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        incapacite_permanente_superieure_50=False,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        en_pension=True
    )
    assert str(resultat.value) == '131.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "13.10€"
    assert resultat.explanation["ineligibilite"] == "[]"


def test_classique_autre():
    """Cas N°2 : séjour gîte classique autre formule (non pension) avec quotient familial bas"""
    menage = create_menage_with_quotient(500)
    resultat = get_sejour_gite(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        incapacite_permanente_superieure_50=False,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        en_pension=False
    )
    assert str(resultat.value) == '127.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "12.70€"
    assert resultat.explanation["ineligibilite"] == "[]"


def test_famille_aisée():
    """Cas N°3 : famille aisée (QF > 1400€)"""
    menage = create_menage_with_quotient(1500)
    resultat = get_sejour_gite(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        incapacite_permanente_superieure_50=False,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        en_pension=True
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "0.00€"
    assert "Quotient_Familial_ineligible" in resultat.explanation["ineligibilite"]


def test_enfant_trop_age():
    """Cas N°4 : enfant trop âgé (18 ans ou plus au début du séjour)"""
    menage = create_menage_with_quotient(500)
    resultat = get_sejour_gite(
        menage=menage,
        date_naissance=date(year=2008, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        incapacite_permanente_superieure_50=False,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        en_pension=True
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "13.10€"
    assert "Enfant_trop_age" in resultat.explanation["ineligibilite"]


def test_enfant_handicape_eligible():
    """Cas N°5 : enfant avec handicap (incapacité > 50%) - éligible jusqu'à 20 ans"""
    menage = create_menage_with_quotient(500)
    resultat = get_sejour_gite(
        menage=menage,
        date_naissance=date(year=2008, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        incapacite_permanente_superieure_50=True,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        en_pension=True
    )
    assert str(resultat.value) == '131.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "13.10€"
    assert resultat.explanation["ineligibilite"] == "[]"


def test_enfant_handicape_trop_age():
    """Cas N°6 : enfant avec handicap trop âgé (20 ans ou plus au début du séjour)"""
    menage = create_menage_with_quotient(500)
    resultat = get_sejour_gite(
        menage=menage,
        date_naissance=date(year=2006, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        incapacite_permanente_superieure_50=True,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        en_pension=True
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "13.10€"
    assert "Enfant_trop_age_malgre_prolongation_handicap" in resultat.explanation["ineligibilite"]


def test_duree_limite_annee():
    """Cas N°7 : durée éligible limitée par le plafond annuel (45 jours)"""
    menage = create_menage_with_quotient(500)
    resultat = get_sejour_gite(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=30,
        incapacite_permanente_superieure_50=False,
        duree_deja_prise_en_charge=20,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        en_pension=True
    )
    assert str(resultat.value) == '327.50€'
    assert resultat.explanation["duree_eligible"] == "25"
    assert resultat.explanation["taux_jour"] == "13.10€"
    assert resultat.explanation["ineligibilite"] == "[]"


def test_duree_max_45_jours():
    """Cas N°8 : durée éligible limitée par la durée du séjour (45 jours max)"""
    menage = create_menage_with_quotient(500)
    resultat = get_sejour_gite(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=60,
        incapacite_permanente_superieure_50=False,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(3000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        en_pension=True
    )
    assert str(resultat.value) == '589.50€'
    assert resultat.explanation["duree_eligible"] == "45"
    assert resultat.explanation["taux_jour"] == "13.10€"
    assert resultat.explanation["ineligibilite"] == "[]"


def test_duree_eligible_nulle():
    """Cas N°9 : durée éligible nulle (trop de jours déjà pris en charge)"""
    menage = create_menage_with_quotient(500)
    resultat = get_sejour_gite(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        incapacite_permanente_superieure_50=False,
        duree_deja_prise_en_charge=50,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        en_pension=True
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "0"
    assert resultat.explanation["taux_jour"] == "13.10€"
    assert resultat.explanation["ineligibilite"] == "[]"


def test_prise_en_charge_partielle():
    """Cas N°10 : prise en charge partielle par un autre organisme"""
    menage = create_menage_with_quotient(500)
    resultat = get_sejour_gite(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        incapacite_permanente_superieure_50=False,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(1900),
        en_pension=True
    )
    assert str(resultat.value) == '100.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "13.10€"
    assert resultat.explanation["ineligibilite"] == "[]"


def test_prise_en_charge_totale():
    """Cas N°11 : prise en charge totale par un autre organisme"""
    menage = create_menage_with_quotient(500)
    resultat = get_sejour_gite(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        incapacite_permanente_superieure_50=False,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(2000),
        en_pension=True
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "13.10€"
    assert "Autre_organisme_financeur" in resultat.explanation["ineligibilite"]


def test_montant_inferieur():
    """Cas N°12 : montant déboursé inférieur à l'aide calculée"""
    menage = create_menage_with_quotient(500)
    resultat = get_sejour_gite(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        incapacite_permanente_superieure_50=False,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(100),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        en_pension=True
    )
    assert str(resultat.value) == '100.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "13.10€"
    assert resultat.explanation["ineligibilite"] == "[]"


def test_combinaison():
    """Cas N°18 : combinaison de durée limitée et prise en charge partielle"""
    menage = create_menage_with_quotient(500)
    resultat = get_sejour_gite(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=30,
        incapacite_permanente_superieure_50=False,
        duree_deja_prise_en_charge=30,
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(300),
        en_pension=True
    )
    assert str(resultat.value) == '196.50€'
    assert resultat.explanation["duree_eligible"] == "15"
    assert resultat.explanation["taux_jour"] == "13.10€"
    assert resultat.explanation["ineligibilite"] == "[]"


def test_enfant_limite_18_ans():
    """Cas N°19 : enfant à la limite des 18 ans (17 ans et 364 jours)"""
    menage = create_menage_with_quotient(500)
    resultat = get_sejour_gite(
        menage=menage,
        date_naissance=date(year=2008, month=2, day=21),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        incapacite_permanente_superieure_50=False,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        en_pension=True
    )
    assert str(resultat.value) == '131.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "13.10€"
    assert resultat.explanation["ineligibilite"] == "[]"


def test_enfant_handicape_limite_20_ans():
    """Cas N°20 : enfant handicapé à la limite des 20 ans (19 ans et 364 jours)"""
    menage = create_menage_with_quotient(500)
    resultat = get_sejour_gite(
        menage=menage,
        date_naissance=date(year=2006, month=2, day=21),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        incapacite_permanente_superieure_50=True,
        duree_deja_prise_en_charge=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        en_pension=True
    )
    assert str(resultat.value) == '131.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "13.10€"
    assert resultat.explanation["ineligibilite"] == "[]"
