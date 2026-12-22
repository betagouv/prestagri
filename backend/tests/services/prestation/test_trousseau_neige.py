from datetime import date
from app.services.prestations.trousseau_neige import get_trousseau_neige
from app.model import Centimes
from tests.test_utils import create_menage_with_quotient


def test_QF_bas():
    """Cas N°1 : enfant éligible avec quotient familial bas (QF < 621€)"""
    menage = create_menage_with_quotient(500)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=True
    )
    assert str(resultat.value) == '150.20€'
    assert resultat.explanation["ineligibilite"] == "[]"


def test_QF_tranche2():
    """Cas N°2 : enfant éligible avec quotient familial dans tranche 2 (621-780€)"""
    menage = create_menage_with_quotient(700)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=True
    )
    assert str(resultat.value) == '125.00€'
    assert resultat.explanation["ineligibilite"] == "[]"


def test_QF_tranche3():
    """Cas N°3 : enfant éligible avec quotient familial dans tranche 3 (781-930€)"""
    menage = create_menage_with_quotient(850)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=True
    )
    assert str(resultat.value) == '100.95€'
    assert resultat.explanation["ineligibilite"] == "[]"


def test_famille_aisée():
    """Cas N°4 : famille aisée (QF > 1400€) - inéligible"""
    menage = create_menage_with_quotient(1500)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=True
    )
    assert str(resultat.value) == '0.00€'
    assert "Quotient_Familial_ineligible" in resultat.explanation["ineligibilite"]


def test_enfant_trop_age():
    """Cas N°5 : enfant trop âgé (plus de 18 ans au début du séjour)"""
    menage = create_menage_with_quotient(500)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2000, month=1, day=31),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=True
    )
    assert str(resultat.value) == '0.00€'
    assert "Enfant_trop_age" in resultat.explanation["ineligibilite"]


def test_enfant_trop_jeune():
    """Cas N°6 : enfant trop jeune (moins de 4 ans au début du séjour)"""
    menage = create_menage_with_quotient(500)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2022, month=2, day=2),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=True
    )
    assert str(resultat.value) == '0.00€'
    assert "Enfant_trop_jeune" in resultat.explanation["ineligibilite"]


def test_deja_percu():
    """Cas N°7 : déjà perçu cette année scolaire"""
    menage = create_menage_with_quotient(500)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        deja_percu_cette_annee_scolaire=True,
        centre_agree=True
    )
    assert str(resultat.value) == '0.00€'
    assert "Deja_percu" in resultat.explanation["ineligibilite"]


def test_centre_non_agree():
    """Cas N°8 : centre non agréé"""
    menage = create_menage_with_quotient(500)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=False
    )
    assert str(resultat.value) == '0.00€'
    assert "Centre_non_agree" in resultat.explanation["ineligibilite"]


def test_prise_en_charge_totale():
    """Cas N°9 : prise en charge totale par un autre organisme"""
    menage = create_menage_with_quotient(500)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(500),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=True
    )
    assert str(resultat.value) == '0.00€'
    assert "Autre_organisme_financeur" in resultat.explanation["ineligibilite"]


def test_prise_en_charge_partielle():
    """Cas N°10 : prise en charge partielle par un autre organisme"""
    menage = create_menage_with_quotient(500)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(200),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=True
    )
    assert str(resultat.value) == '150.20€'
    assert resultat.explanation["ineligibilite"] == "[]"


def test_montant_inferieur():
    """Cas N°11 : montant déboursé inférieur à l'aide calculée"""
    menage = create_menage_with_quotient(500)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(100),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=True
    )
    assert str(resultat.value) == '100.00€'
    assert resultat.explanation["ineligibilite"] == "[]"


def test_QF_tranche4():
    """Cas N°12 : quotient familial dans tranche 4 (931-1090€)"""
    menage = create_menage_with_quotient(1000)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=True
    )
    assert str(resultat.value) == '89.45€'
    assert resultat.explanation["ineligibilite"] == "[]"


def test_QF_tranche5():
    """Cas N°13 : quotient familial dans tranche 5 (1091-1250€)"""
    menage = create_menage_with_quotient(1100)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=True
    )
    assert str(resultat.value) == '79.15€'
    assert resultat.explanation["ineligibilite"] == "[]"


def test_QF_tranche6():
    """Cas N°14 : quotient familial dans tranche 6 (1251-1400€)"""
    menage = create_menage_with_quotient(1300)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=True
    )
    assert str(resultat.value) == '65.45€'
    assert resultat.explanation["ineligibilite"] == "[]"


def test_enfant_limite_18_ans():
    """Cas N°15 : enfant à la limite des 18 ans (17 ans et 364 jours) - éligible"""
    menage = create_menage_with_quotient(500)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2008, month=2, day=21),
        date_debut_sejour=date(year=2026, month=2, day=20),
        date_fin_sejour=date(year=2026, month=2, day=20),
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=True
    )
    assert str(resultat.value) == '150.20€'
    assert resultat.explanation["ineligibilite"] == "[]"


def test_enfant_limite_4_ans():
    """Cas N°16 : enfant à la limite des 4 ans (4 ans exactement au début de l'année scolaire) - éligible"""
    menage = create_menage_with_quotient(500)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2021, month=9, day=1),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=True
    )
    assert str(resultat.value) == '150.20€'
    assert resultat.explanation["ineligibilite"] == "[]"


def test_combinaison():
    """Cas N°17 : combinaison de prise en charge partielle et montant déboursé limité"""
    menage = create_menage_with_quotient(700)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(200),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(100),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=True
    )
    assert str(resultat.value) == '100.00€'
    assert resultat.explanation["ineligibilite"] == "[]"


def test_QF_limite_tranche1():
    """Cas N°18 : quotient familial à la limite supérieure de la tranche 1 (620€)"""
    menage = create_menage_with_quotient(620)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=True
    )
    assert str(resultat.value) == '150.20€'
    assert resultat.explanation["ineligibilite"] == "[]"


def test_QF_limite_tranche2():
    """Cas N°19 : quotient familial à la limite inférieure de la tranche 2 (621€)"""
    menage = create_menage_with_quotient(621)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=True
    )
    assert str(resultat.value) == '125.00€'
    assert resultat.explanation["ineligibilite"] == "[]"


def test_QF_limite_1400():
    """Cas N°20 : quotient familial à 1400€ (limite supérieure éligible)"""
    menage = create_menage_with_quotient(1400)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=True
    )
    assert str(resultat.value) == '65.45€'
    assert resultat.explanation["ineligibilite"] == "[]"


def test_QF_limite_1401():
    """Cas N°21 : quotient familial à 1401€ (premier inéligible)"""
    menage = create_menage_with_quotient(1401)
    resultat = get_trousseau_neige(
        menage=menage,
        date_naissance=date(year=2015, month=1, day=1),
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_fin_sejour=date(year=2026, month=2, day=28),
        montant_debourse=Centimes.from_euros_int(500),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        deja_percu_cette_annee_scolaire=False,
        centre_agree=True
    )
    assert str(resultat.value) == '0.00€'
    assert "Quotient_Familial_ineligible" in resultat.explanation["ineligibilite"]
