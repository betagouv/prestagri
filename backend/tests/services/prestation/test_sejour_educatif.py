from datetime import date
from app.services.prestations.sejour_educatif import get_sejour_educatif
from app.model import Centimes
from tests.test_utils import create_menage_with_quotient


def test_classic():
    """Cas N°1 : sejour educatif classique"""
    menage = create_menage_with_quotient(600)  # quotient familial = 600€
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    # Verify quotient familial is correctly set in explanation
    assert str(resultat.explanation["quotient_familial"]) == '600.00€'
    # Verify duree_eligible
    assert resultat.explanation["duree_eligible"] == "5"


def test_trop_age():
    """Cas N°2 : enfant trop age"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=1992, month=2, day=20),  # 34 years old in 2026
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    # Expected: 0.0€ (child is too old)
    assert str(resultat.value) == '0.00€'
    # Verify quotient familial is correctly set in explanation
    assert str(resultat.explanation["quotient_familial"]) == '600.00€'


def test_famille_aisée():
    """Cas N°3 : famille aisée"""
    menage = create_menage_with_quotient(2000)  # High quotient familial
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    # Expected: 0.0€ (family too wealthy)
    assert str(resultat.value) == '0.00€'
    # Verify quotient familial is correctly set in explanation
    assert str(resultat.explanation["quotient_familial"]) == '2000.00€'


def test_sejour_trop_court():
    """Cas N°4 : sejour trop court"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=4,  # Less than 5 days
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    # Expected: 0.0€ (stay too short)
    assert str(resultat.value) == '0.00€'
    # Verify ineligibilite contains Sejour_trop_court
    assert "Sejour_trop_court" in resultat.explanation["ineligibilite"]


def test_hors_periode_scolaire():
    """Cas N°5 : sejour hors periode scolaire"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        au_moins_partiellement_en_periode_scolaire=False,  # Not in school period
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    # Expected: 0.0€ (not in school period)
    assert str(resultat.value) == '0.00€'
    # Verify ineligibilite contains Sejour_hors_periode_scolaire
    assert "Sejour_hors_periode_scolaire" in resultat.explanation["ineligibilite"]


def test_classe_non_agreee():
    """Cas N°6 : classe non agreee"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=False  # Class not approved
    )
    # Expected: 0.0€ (class not approved)
    assert str(resultat.value) == '0.00€'
    # Verify ineligibilite contains Classe_non_agreee
    assert "Classe_non_agreee" in resultat.explanation["ineligibilite"]


def test_maximum_voyages_annee_scolaire():
    """Cas N°7 : maximum voyages par annee scolaire atteint"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=1,  # Already 1 trip this school year
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    # Expected: 0.0€ (maximum trips per school year reached)
    assert str(resultat.value) == '0.00€'
    # Verify ineligibilite contains Maximum_voyages_par_annee_scolaire_atteint
    assert "Maximum_voyages_par_annee_scolaire_atteint" in resultat.explanation["ineligibilite"]


def test_maximum_voyages_annee_civile():
    """Cas N°8 : maximum voyages par annee civile atteint"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=2,  # Already 2 trips this civil year
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    # Expected: 0.0€ (maximum trips per civil year reached)
    assert str(resultat.value) == '0.00€'
    # Verify ineligibilite contains Maximum_voyages_par_annee_civile_atteint
    assert "Maximum_voyages_par_annee_civile_atteint" in resultat.explanation["ineligibilite"]


def test_enfant_non_scolarise():
    """Cas N°9 : enfant non scolarise et age >= 16 ans"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2009, month=2, day=20),  # 17 years old in 2026
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=False,  # Child not in school
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    # Expected: 0.0€ (child not in school and >= 16)
    assert str(resultat.value) == '0.00€'
    # Verify ineligibilite contains Enfant_non_scolarise
    assert "Enfant_non_scolarise" in resultat.explanation["ineligibilite"]


def test_autre_organisme_financeur():
    """Cas N°10 : montant entièrement pris en charge par un autre organisme"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(2000),
        classe_agreee=True
    )
    # Expected: 0.0€ (fully covered by another organism)
    assert str(resultat.value) == '0.00€'
    # Verify ineligibilite contains Autre_organisme_financeur
    assert "Autre_organisme_financeur" in resultat.explanation["ineligibilite"]


def test_jours_deja_pris_en_charge():
    """Cas N°11 : jours déjà pris en charge cette année civile"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=15,  # 15 days already covered
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    # Expected: 6 days eligible (21 - 15 = 6, min with 10 = 6)
    assert resultat.explanation["duree_eligible"] == "6"


def test_duree_max():
    """Cas N°12 : durée maximale éligible (21 jours)"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=30,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    # Expected: 21 days eligible (max per civil year)
    assert resultat.explanation["duree_eligible"] == "21"
