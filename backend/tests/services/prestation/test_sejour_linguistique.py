from datetime import date
from app.services.prestations.sejour_linguistique import get_sejour_linguistique
from app.model import Centimes
from tests.test_utils import create_menage_with_quotient


def test_classique():
    """Cas N°1 : séjour linguistique classique"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    assert str(resultat.value) == '261.50€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "26.15€"


def test_enfant_trop_age():
    """Cas N°2 : enfant trop âgé (18 ans ou plus au début du séjour)"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=1992, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert "Enfant_trop_age" in resultat.explanation["ineligibilite"]


def test_en_periode_scolaire():
    """Cas N°3 : séjour en période scolaire (plus de 3 jours hors vacances)"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_sejour_hors_vacances_scolaire=5,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert "Sejour_en_periode_scolaire" in resultat.explanation["ineligibilite"]


def test_limite_hors_vacances():
    """Cas N°4 : séjour avec 3 jours hors vacances scolaires (limite autorisée)"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_sejour_hors_vacances_scolaire=3,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    assert str(resultat.value) == '261.50€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "26.15€"


def test_famille_aisée():
    """Cas N°5 : famille aisée (QF > 1400€)"""
    menage = create_menage_with_quotient(2000)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "0.00€"
    assert "Quotient_Familial_ineligible" in resultat.explanation["ineligibilite"]


def test_duree_limite_annee_civile():
    """Cas N°6 : durée éligible limitée par le plafond annuel civil (21 jours)"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=30,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=10,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    assert str(resultat.value) == '287.65€'
    assert resultat.explanation["duree_eligible"] == "11"


def test_duree_max_21_jours():
    """Cas N°7 : durée éligible limitée par la durée du séjour (21 jours max)"""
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
    assert str(resultat.value) == '549.15€'
    assert resultat.explanation["duree_eligible"] == "21"


def test_enfant_18_ans():
    """Cas N°8 : enfant a exactement 18 ans au début du séjour"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2008, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert "Enfant_trop_age" in resultat.explanation["ineligibilite"]


def test_taux_qf_621_780():
    """Cas N°9 : test des différents taux selon le quotient familial (621-780)"""
    menage = create_menage_with_quotient(700)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    assert resultat.explanation["taux_jour"] == "23.65€"
    assert str(resultat.value) == '118.25€'


def test_taux_qf_781_930():
    """Cas N°10 : test des différents taux selon le quotient familial (781-930)"""
    menage = create_menage_with_quotient(850)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    assert resultat.explanation["taux_jour"] == "21.20€"
    assert str(resultat.value) == '106.00€'


def test_taux_qf_931_1090():
    """Cas N°11 : test des différents taux selon le quotient familial (931-1090)"""
    menage = create_menage_with_quotient(1000)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    assert resultat.explanation["taux_jour"] == "15.75€"
    assert str(resultat.value) == '78.75€'


def test_taux_qf_1091_1250():
    """Cas N°12 : test des différents taux selon le quotient familial (1091-1250)"""
    menage = create_menage_with_quotient(1150)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    assert resultat.explanation["taux_jour"] == "10.85€"
    assert str(resultat.value) == '54.25€'


def test_taux_qf_1251_1400():
    """Cas N°13 : test des différents taux selon le quotient familial (1251-1400)"""
    menage = create_menage_with_quotient(1300)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    assert resultat.explanation["taux_jour"] == "8.15€"
    assert str(resultat.value) == '40.75€'


def test_montant_inferieur():
    """Cas N°14 : montant déboursé inférieur à l'aide calculée"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        montant_debourse=Centimes.from_euros_int(100),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    assert str(resultat.value) == '100.00€'
    assert resultat.explanation["duree_eligible"] == "10"


def test_exceptions_multiples():
    """Cas N°15 : exceptions multiples"""
    menage = create_menage_with_quotient(2000)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=1992, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_sejour_hors_vacances_scolaire=5,
        nb_jours_deja_pris_en_charge_annee_civile=25,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "0"
    assert "Quotient_Familial_ineligible" in resultat.explanation["ineligibilite"]
    assert "Enfant_trop_age" in resultat.explanation["ineligibilite"]
    assert "Sejour_en_periode_scolaire" in resultat.explanation["ineligibilite"]


def test_duree_eligible_nulle():
    """Cas N°16 : durée éligible nulle (trop de jours déjà pris en charge)"""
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
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "0"
    # No ineligibility in this case, just duration limit
    assert resultat.explanation["ineligibilite"] == "[]"


def test_qf_limite_621():
    """Cas N°17 : quotient familial à la limite inférieure (621€)"""
    menage = create_menage_with_quotient(621)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    assert resultat.explanation["taux_jour"] == "23.65€"
    assert str(resultat.value) == '118.25€'


def test_qf_limite_1400():
    """Cas N°18 : quotient familial à la limite supérieure (1400€)"""
    menage = create_menage_with_quotient(1400)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    assert resultat.explanation["taux_jour"] == "8.15€"
    assert str(resultat.value) == '40.75€'


def test_qf_limite_1401():
    """Cas N°19 : quotient familial juste au-dessus de 1400€ (1401€)"""
    menage = create_menage_with_quotient(1401)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=5,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0)
    )
    assert resultat.explanation["taux_jour"] == "0.00€"
    assert str(resultat.value) == '0.00€'
    assert "Quotient_Familial_ineligible" in resultat.explanation["ineligibilite"]


def test_montant_pris_en_charge():
    """Cas N°20 : montant partiellement pris en charge par un autre organisme"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(1800)
    )
    assert str(resultat.value) == '200.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["taux_jour"] == "26.15€"


def test_montant_entierement_pris_en_charge():
    """Cas N°21 : montant entièrement pris en charge par un autre organisme"""
    menage = create_menage_with_quotient(600)
    resultat = get_sejour_linguistique(
        menage=menage,
        date_naissance=date(year=2020, month=2, day=20),
        date_debut_sejour=date(year=2026, month=2, day=20),
        duree_sejour=10,
        duree_sejour_hors_vacances_scolaire=0,
        nb_jours_deja_pris_en_charge_annee_civile=0,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(2000)
    )
    assert str(resultat.value) == '0.00€'
    assert resultat.explanation["duree_eligible"] == "10"
    assert "Autre_organisme_financeur" in resultat.explanation["ineligibilite"]
