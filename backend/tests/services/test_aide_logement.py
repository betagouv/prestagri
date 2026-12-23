from datetime import date
from app.services.aide_logement import get_aide_logement
from app.model import Centimes


def test_personne_seule_100():
    """Cas N°1 : personne seule avec revenu bas - taux 100%"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=1,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(20000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["pourcentage"] == "100"
    assert str(resultat.value) == '950.00€'


def test_personne_seule_75():
    """Cas N°2 : personne seule avec revenu dans tranche 75%"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=1,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(25000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["pourcentage"] == "75"
    assert str(resultat.value) == '750.00€'


def test_personne_seule_50():
    """Cas N°3 : personne seule avec revenu dans tranche 50%"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=1,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(30000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["pourcentage"] == "50"
    assert str(resultat.value) == '500.00€'


def test_personne_seule_25():
    """Cas N°4 : personne seule avec revenu dans tranche 25%"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=1,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(40000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["pourcentage"] == "25"
    assert str(resultat.value) == '250.00€'


def test_personne_seule_0():
    """Cas N°5 : personne seule avec revenu trop élevé - 0%"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=1,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(50000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["pourcentage"] == "0"
    assert str(resultat.value) == '0.00€'


def test_2_personnes_100():
    """Cas N°6 : 2 personnes sans personne a charge - tranche 100%"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=2,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(30000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["pourcentage"] == "100"
    assert str(resultat.value) == '950.00€'


def test_2_personnes_1_charge_75():
    """Cas N°7 : 2 personnes avec 1 personne a charge - tranche 75%"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=2,
        dont_personnes_a_charge=1,
        revenu_fiscal_reference=Centimes.from_euros_int(45000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["pourcentage"] == "75"
    assert str(resultat.value) == '750.00€'


def test_jeune_menage_50():
    """Cas N°8 : jeune menage sans personne a charge - tranche 50%"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=True,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=2,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(55000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["pourcentage"] == "50"
    assert str(resultat.value) == '500.00€'


def test_handicap_100():
    """Cas N°9 : personne en situation de handicap - tranche 100%"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=True,
        nb_membres_du_foyer=1,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(25000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["pourcentage"] == "100"
    assert str(resultat.value) == '950.00€'


def test_demande_tardive():
    """Cas N°10 : demande tardive (plus de 3 mois apres demenagement)"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=6, day=1),
        date_demenagement=date(year=2026, month=2, day=1),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=1,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(20000)
    )
    assert "Demande_tardive" in resultat.explanation["ineligibilite"]
    assert str(resultat.value) == '0.00€'


def test_deja_percu():
    """Cas N°11 : deja percu dans les 2 dernieres annees"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=date(year=2025, month=1, day=1),
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=1,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(20000)
    )
    assert "Deja_percu" in resultat.explanation["ineligibilite"]
    assert str(resultat.value) == '0.00€'


def test_prise_en_charge_partielle():
    """Cas N°12 : montant debourse partiellement pris en charge par autre organisme"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(300),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=1,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(20000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["pourcentage"] == "100"
    assert str(resultat.value) == '700.00€'


def test_prise_en_charge_totale():
    """Cas N°13 : montant debourse entierement pris en charge par autre organisme"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(1000),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=1,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(20000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["pourcentage"] == "100"
    assert str(resultat.value) == '0.00€'


def test_montant_superieur_plafond():
    """Cas N°14 : montant debourse superieur au plafond"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=1,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(20000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["pourcentage"] == "100"
    assert str(resultat.value) == '950.00€'


def test_3_personnes_2_charges_25():
    """Cas N°15 : 3 personnes avec 2 personnes a charge - tranche 25%"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=3,
        dont_personnes_a_charge=2,
        revenu_fiscal_reference=Centimes.from_euros_int(82000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["pourcentage"] == "25"
    assert str(resultat.value) == '250.00€'


def test_4_personnes_100():
    """Cas N°16 : 4 personnes sans personne a charge - tranche 100%"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=4,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(40000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["pourcentage"] == "100"
    assert str(resultat.value) == '950.00€'


def test_5_personnes_handicap_75():
    """Cas N°17 : 5 personnes avec personne en situation de handicap - tranche 75%"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=True,
        nb_membres_du_foyer=5,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(70000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["pourcentage"] == "75"
    assert str(resultat.value) == '750.00€'


def test_7_personnes_50():
    """Cas N°18 : 7 personnes (foyer nombreux) - tranche 50%"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=7,
        dont_personnes_a_charge=4,
        revenu_fiscal_reference=Centimes.from_euros_int(100000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["pourcentage"] == "50"
    assert str(resultat.value) == '500.00€'


def test_demande_limite_3_mois():
    """Cas N°19 : demande exactement 3 mois apres demenagement - eligible"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=5, day=1),
        date_demenagement=date(year=2026, month=2, day=1),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=1,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(20000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert str(resultat.value) == '950.00€'


def test_deja_percu_limite():
    """Cas N°20 : demande le jour de la limite des 2 ans - eligible"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=date(year=2024, month=2, day=1),
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=1,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(20000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert str(resultat.value) == '950.00€'


def test_2_personnes_handicap_100():
    """Cas N°21 : 2 personnes avec personne en situation de handicap - tranche 100%"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(1000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=True,
        nb_membres_du_foyer=2,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(30000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["pourcentage"] == "100"
    assert str(resultat.value) == '950.00€'


def test_montant_faible():
    """Cas N°22 : montant debourse faible avec taux eleve"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(100),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(0),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=1,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(20000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["pourcentage"] == "100"
    assert str(resultat.value) == '100.00€'


def test_combinaison_prise_en_charge_plafond():
    """Cas N°23 : combinaison de prise en charge partielle et plafond"""
    resultat = get_aide_logement(
        date_demande=date(year=2026, month=2, day=1),
        date_demenagement=date(year=2026, month=1, day=15),
        date_demande_precedente=None,
        montant_debourse=Centimes.from_euros_int(2000),
        montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(500),
        jeune_menage=False,
        inclus_personne_en_situation_de_handicap=False,
        nb_membres_du_foyer=1,
        dont_personnes_a_charge=0,
        revenu_fiscal_reference=Centimes.from_euros_int(20000)
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["pourcentage"] == "100"
    assert str(resultat.value) == '950.00€'
