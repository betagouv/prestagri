from datetime import date
from app.services.prestations.sejour_maison_repos import get_sejour_maison_repos
from app.model import Centimes


def test_un_enfant():
    """Cas N°1 : séjour en maison de repos éligible - un enfant"""
    resultat = get_sejour_maison_repos(
        prescription_medicale=True,
        etablissement_agree=True,
        duree_sejour=10,
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_naissance_enfants=[date(year=2024, month=1, day=1)],
        nb_jours_deja_pris_en_charge_annee_civile=0
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["duree_eligible"] == "10"
    assert resultat.explanation["enfants_eligibles"] == [date(year=2024, month=1, day=1)]
    assert resultat.explanation["taux_jour"] == "26.16€"
    assert str(resultat.value) == '261.60€'


def test_plusieurs_enfants():
    """Cas N°2 : séjour éligible - plusieurs enfants"""
    resultat = get_sejour_maison_repos(
        prescription_medicale=True,
        etablissement_agree=True,
        duree_sejour=10,
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_naissance_enfants=[date(year=2024, month=1, day=1), date(year=2023, month=5, day=15), date(year=2022, month=12, day=1)],
        nb_jours_deja_pris_en_charge_annee_civile=0
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["duree_eligible"] == "10"
    assert len(resultat.explanation["enfants_eligibles"]) == 3
    assert date(year=2024, month=1, day=1) in resultat.explanation["enfants_eligibles"]
    assert date(year=2023, month=5, day=15) in resultat.explanation["enfants_eligibles"]
    assert date(year=2022, month=12, day=1) in resultat.explanation["enfants_eligibles"]
    assert resultat.explanation["taux_jour"] == "26.16€"
    assert str(resultat.value) == '784.80€'


def test_prescription_manquante():
    """Cas N°3 : prescription médicale manquante"""
    resultat = get_sejour_maison_repos(
        prescription_medicale=False,
        etablissement_agree=True,
        duree_sejour=10,
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_naissance_enfants=[date(year=2024, month=1, day=1)],
        nb_jours_deja_pris_en_charge_annee_civile=0
    )
    assert date(year=2024, month=1, day=1) in resultat.explanation["enfants_eligibles"]
    assert "Prescription_medicale_manquante" in resultat.explanation["ineligibilite"]
    assert str(resultat.value) == '0.00€'


def test_etablissement_non_agree():
    """Cas N°4 : établissement non agréé"""
    resultat = get_sejour_maison_repos(
        prescription_medicale=True,
        etablissement_agree=False,
        duree_sejour=10,
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_naissance_enfants=[date(year=2024, month=1, day=1)],
        nb_jours_deja_pris_en_charge_annee_civile=0
    )
    assert "Etablissement_non_agree" in resultat.explanation["ineligibilite"]
    assert str(resultat.value) == '0.00€'


def test_enfant_trop_age():
    """Cas N°5 : enfant trop âgé (5 ans ou plus)"""
    resultat = get_sejour_maison_repos(
        prescription_medicale=True,
        etablissement_agree=True,
        duree_sejour=10,
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_naissance_enfants=[date(year=2021, month=1, day=1)],
        nb_jours_deja_pris_en_charge_annee_civile=0
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["enfants_eligibles"] == []
    assert str(resultat.value) == '0.00€'


def test_enfant_5_ans():
    """Cas N°6 : enfant exactement 5 ans au début du séjour"""
    resultat = get_sejour_maison_repos(
        prescription_medicale=True,
        etablissement_agree=True,
        duree_sejour=10,
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_naissance_enfants=[date(year=2021, month=2, day=1)],
        nb_jours_deja_pris_en_charge_annee_civile=0
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["enfants_eligibles"] == [date(year=2021, month=2, day=1)]
    assert resultat.explanation["taux_jour"] == "26.16€"
    assert str(resultat.value) == '261.60€'


def test_maximum_annee_civile():
    """Cas N°7 : maximum année civile atteint"""
    resultat = get_sejour_maison_repos(
        prescription_medicale=True,
        etablissement_agree=True,
        duree_sejour=10,
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_naissance_enfants=[date(year=2024, month=1, day=1)],
        nb_jours_deja_pris_en_charge_annee_civile=35
    )
    assert "Deja_percu" in resultat.explanation["ineligibilite"]
    assert resultat.explanation["duree_eligible"] == "0"
    assert str(resultat.value) == '0.00€'


def test_duree_partielle():
    """Cas N°8 : durée partielle éligible (maximum année civile partiellement atteint)"""
    resultat = get_sejour_maison_repos(
        prescription_medicale=True,
        etablissement_agree=True,
        duree_sejour=20,
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_naissance_enfants=[date(year=2024, month=1, day=1)],
        nb_jours_deja_pris_en_charge_annee_civile=20
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["duree_eligible"] == "15"
    assert str(resultat.value) == '392.40€'


def test_duree_superieure_maximum():
    """Cas N°9 : durée de séjour supérieure au maximum restant"""
    resultat = get_sejour_maison_repos(
        prescription_medicale=True,
        etablissement_agree=True,
        duree_sejour=50,
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_naissance_enfants=[date(year=2024, month=1, day=1)],
        nb_jours_deja_pris_en_charge_annee_civile=10
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["duree_eligible"] == "25"
    assert str(resultat.value) == '654.00€'


def test_enfants_mix():
    """Cas N°10 : mélange d'enfants éligibles et non éligibles"""
    resultat = get_sejour_maison_repos(
        prescription_medicale=True,
        etablissement_agree=True,
        duree_sejour=10,
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_naissance_enfants=[date(year=2024, month=1, day=1), date(year=2021, month=1, day=1), date(year=2023, month=6, day=15)],
        nb_jours_deja_pris_en_charge_annee_civile=0
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert len(resultat.explanation["enfants_eligibles"]) == 2
    assert date(year=2024, month=1, day=1) in resultat.explanation["enfants_eligibles"]
    assert date(year=2023, month=6, day=15) in resultat.explanation["enfants_eligibles"]
    assert str(resultat.value) == '523.20€'


def test_aucun_enfant_eligible():
    """Cas N°11 : aucun enfant éligible"""
    resultat = get_sejour_maison_repos(
        prescription_medicale=True,
        etablissement_agree=True,
        duree_sejour=10,
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_naissance_enfants=[date(year=2020, month=1, day=1), date(year=2019, month=5, day=15)],
        nb_jours_deja_pris_en_charge_annee_civile=0
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["enfants_eligibles"] == []
    assert str(resultat.value) == '0.00€'


def test_plusieurs_ineligibilites():
    """Cas N°12 : plusieurs inéligibilités combinées"""
    resultat = get_sejour_maison_repos(
        prescription_medicale=False,
        etablissement_agree=False,
        duree_sejour=10,
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_naissance_enfants=[date(year=2024, month=1, day=1)],
        nb_jours_deja_pris_en_charge_annee_civile=35
    )
    assert "Etablissement_non_agree" in resultat.explanation["ineligibilite"]
    assert "Prescription_medicale_manquante" in resultat.explanation["ineligibilite"]
    assert "Deja_percu" in resultat.explanation["ineligibilite"]
    assert str(resultat.value) == '0.00€'


def test_duree_zero():
    """Cas N°13 : séjour de 0 jour"""
    resultat = get_sejour_maison_repos(
        prescription_medicale=True,
        etablissement_agree=True,
        duree_sejour=0,
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_naissance_enfants=[date(year=2024, month=1, day=1)],
        nb_jours_deja_pris_en_charge_annee_civile=0
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["duree_eligible"] == "0"
    assert str(resultat.value) == '0.00€'


def test_aucun_enfant():
    """Cas N°14 : liste vide d'enfants"""
    resultat = get_sejour_maison_repos(
        prescription_medicale=True,
        etablissement_agree=True,
        duree_sejour=10,
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_naissance_enfants=[],
        nb_jours_deja_pris_en_charge_annee_civile=0
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["enfants_eligibles"] == []
    assert str(resultat.value) == '0.00€'


def test_maximum_exact():
    """Cas N°15 : maximum année civile exactement atteint"""
    resultat = get_sejour_maison_repos(
        prescription_medicale=True,
        etablissement_agree=True,
        duree_sejour=35,
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_naissance_enfants=[date(year=2024, month=1, day=1)],
        nb_jours_deja_pris_en_charge_annee_civile=0
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["duree_eligible"] == "35"
    assert resultat.explanation["enfants_eligibles"] == [date(year=2024, month=1, day=1)]
    assert str(resultat.value) == '915.60€'


def test_enfant_ne_au_debut():
    """Cas N°16 : enfant né le jour du début du séjour - éligible"""
    resultat = get_sejour_maison_repos(
        prescription_medicale=True,
        etablissement_agree=True,
        duree_sejour=10,
        date_debut_sejour=date(year=2026, month=2, day=1),
        date_naissance_enfants=[date(year=2026, month=2, day=1)],
        nb_jours_deja_pris_en_charge_annee_civile=0
    )
    assert resultat.explanation["ineligibilite"] == "[]"
    assert resultat.explanation["enfants_eligibles"] == [date(year=2026, month=2, day=1)]
    assert str(resultat.value) == '261.60€'
