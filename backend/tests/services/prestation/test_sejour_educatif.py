from datetime import date
from app.services.prestations.sejour_educatif import get_sejour_educatif
from app.model import Centimes
from tests.test_utils import create_menage_with_quotient


def test_classique():
    """Cas N°1 : séjour éducatif classique"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    assert str(resultat.value) == '261.50€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "26.15€"


def test_enfant_trop_age():
    """Cas N°2 : enfant trop âgé"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=1992, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert "Enfant_trop_age" in resultat.explanation["ineligibilite"]


def test_enfant_non_scolarise():
    """Cas N°3 : enfant non scolarisé (16-18 ans)"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2009, month=8, day=31),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=False,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert "Enfant_non_scolarise" in resultat.explanation["ineligibilite"]


def test_hors_periode_scolaire():
    """Cas N°4 : séjour hors période scolaire"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        au_moins_partiellement_en_periode_scolaire=False,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert "Sejour_hors_periode_scolaire" in resultat.explanation["ineligibilite"]


def test_trop_court():
    """Cas N°5 : séjour trop court"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=3,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "3"
    assert "Sejour_trop_court" in resultat.explanation["ineligibilite"]


def test_classe_non_agreee():
    """Cas N°6 : classe non agréée"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=False
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert "Classe_non_agreee" in resultat.explanation["ineligibilite"]


def test_max_annee_scolaire():
    """Cas N°7 : maximum voyages par année scolaire atteint"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=1,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert "Maximum_voyages_par_annee_scolaire_atteint" in resultat.explanation["ineligibilite"]


def test_max_annee_civile():
    """Cas N°8 : maximum voyages par année civile atteint"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=2,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert "Maximum_voyages_par_annee_civile_atteint" in resultat.explanation["ineligibilite"]


def test_montant_inferieur():
    """Cas N°9 : montant déboursé inférieur à l'aide calculée"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(100),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    assert str(resultat.value) == '100.00€'
    assert resultat.explanation["duree_eligible"] == "10"


def test_famille_aisée():
    """Cas N°10 : famille aisée (QF > 1400€)"""
    menage = create_menage_with_quotient(2000)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "0.00€"


def test_duree_limite_annee_civile():
    """Cas N°11 : durée éligible limitée par le plafond annuel civil (21 jours)"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=30,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=10,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    assert str(resultat.value) == '287.65€'
    assert resultat.explanation["duree_eligible"] == "11"


def test_duree_max_21_jours():
    """Cas N°12 : durée éligible limitée par la durée du séjour (21 jours max)"""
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
    assert str(resultat.value) == '549.15€'
    assert resultat.explanation["duree_eligible"] == "21"


def test_enfant_18_ans():
    """Cas N°13 : enfant a exactement 18 ans au début de l'année"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2007, month=9, day=1),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=True
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert "Enfant_trop_age" in resultat.explanation["ineligibilite"]


def test_taux_qf_621_780():
    """Cas N°14 : test des différents taux selon le quotient familial"""
    menage = create_menage_with_quotient(700)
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
    assert resultat.explanation["taux_jour"] == "23.65€"
    assert str(resultat.value) == '118.25€'


def test_taux_qf_781_930():
    """Cas N°15 : test des différents taux selon le quotient familial (781-930)"""
    menage = create_menage_with_quotient(850)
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
    assert resultat.explanation["taux_jour"] == "21.20€"
    assert str(resultat.value) == '106.00€'


def test_exceptions_multiples():
    """Cas N°16 : exceptions multiples"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=1992, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=3,
        au_moins_partiellement_en_periode_scolaire=False,
        voyages_deja_pris_en_charge_annee_civile=2,
        voyages_deja_pris_en_charge_annee_scolaire=1,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=False,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        classe_agreee=False
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "3"
    assert "Enfant_trop_age" in resultat.explanation["ineligibilite"]
    assert "Enfant_non_scolarise" in resultat.explanation["ineligibilite"]
    assert "Sejour_trop_court" in resultat.explanation["ineligibilite"]
    assert "Sejour_hors_periode_scolaire" in resultat.explanation["ineligibilite"]
    assert "Classe_non_agreee" in resultat.explanation["ineligibilite"]
    assert "Maximum_voyages_par_annee_scolaire_atteint" in resultat.explanation["ineligibilite"]
    assert "Maximum_voyages_par_annee_civile_atteint" in resultat.explanation["ineligibilite"]


def test_montant_pris_en_charge():
    """Cas N°17 : montant partiellement pris en charge par un autre organisme"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(1800),
        classe_agreee=True
    )
    assert str(resultat.value) == '200.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "26.15€"


def test_montant_entierement_pris_en_charge():
    """Cas N°18 : montant entièrement pris en charge par un autre organisme"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_educatif(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        au_moins_partiellement_en_periode_scolaire=True,
        voyages_deja_pris_en_charge_annee_civile=0,
        voyages_deja_pris_en_charge_annee_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        enfant_scolarise=True,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(2000),
        classe_agreee=True
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert "Autre_organisme_financeur" in resultat.explanation["ineligibilite"]
