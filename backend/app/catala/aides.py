from datetime import date

from app.catala.generated.Quotient_familial import CalculQuotientFamilialIn, calcul_quotient_familial
from app.catala.generated.Handicap_moins_20_ans import CalculAideHandicapMoins20AnsIn, calcul_aide_handicap_moins20_ans
from app.catala.generated.Aide_scolarite import CalculQuotientFamilialAideScolariteIn, calcul_quotient_familial_aide_scolarite, CalculPointsAideScolariteIn, calcul_points_aide_scolarite, calcul_aide_scolarite, CalculAideScolariteIn, Integer as CatalaInteger
from app.catala.generated.Sejour_loisir_sans_hebergement import CalculSejourLoisirSansHebergementIn, calcul_sejour_loisir_sans_hebergement
from app.catala.generated.Centre_de_vacances_avec_hebergement import CalculCentreDeVacancesAvecHebergementIn, calcul_centre_de_vacances_avec_hebergement
from app.catala.generated.Sejour_educatif import CalculSejourEducatifIn, calcul_sejour_educatif
from app.catala.generated.Sejour_linguistique import CalculSejourLinguistiqueIn, calcul_sejour_linguistique
from app.catala.generated.Sejour_specialise import CalculSejourSpecialiseIn, calcul_sejour_specialise
from app.catala.generated.Sejour_gite import CalculSejourGiteIn, calcul_sejour_gite
from app.catala.generated.Trousseau_neige import CalculTrousseauNeigeIn, calcul_trousseau_neige
from app.catala.generated.Sejour_maison_repos import CalculSejourReposIn, calcul_sejour_repos
from app.catala.generated.Aide_logement import CalculAideLogementIn, calcul_aide_logement
from app.catala.generated.catala_runtime import Option
from app.model import Menage, FoyerFiscal, Trajet, Response, Centimes
from app.catala.utils import to_menage_cat, to_personne_cat_list, to_money_cat, to_trajet_cat, cat_enum_to_string, to_date_cat, to_date_list_cat, to_integer_cat, from_date_cat, from_versement_cat, to_decimal_cat, to_bool_cat

def get_catala_quotient_familial(menage : Menage) -> Response[Centimes]:
    menage_cat = to_menage_cat(menage)
    result = calcul_quotient_familial(CalculQuotientFamilialIn(menage_in=menage_cat))
    return Response (
        value=Centimes(valeur=result.quotient_familial),
        explanation= {
            "critères_applicables" : str(list(map(cat_enum_to_string, result.criteres_applicables))),
            "calcul" : str(Centimes(valeur=result.revenu_fiscal_reference)) + "/ (12 x (" + str(result.nombre_personnes_vivants_au_foyer) + " + " + str(result.nombre_unites - result.nombre_personnes_vivants_au_foyer) +"))"
        }
    )

def get_catala_aide_scolarite(menage: Menage, etudiants_fiscalement_independants: list[FoyerFiscal], trajet_depuis_domicile_agent: Trajet,
        trajet_depuis_domicile_etudiant: None|Trajet, montant_materiel_specifique: Centimes,
        etudiant_en_filiere_post_bac: bool ) -> Response[Centimes]:

    optionnel_trajet_depuis_domicile_etudiant = Option(to_trajet_cat(trajet_depuis_domicile_etudiant)) if trajet_depuis_domicile_etudiant is not None else Option(None)
    result = calcul_aide_scolarite(CalculAideScolariteIn(
        menage_agent_in= to_menage_cat(menage),
        etudiants_fiscalement_independants_in=to_personne_cat_list(etudiants_fiscalement_independants),
        trajet_depuis_domicile_agent_in=to_trajet_cat(trajet_depuis_domicile_agent),
        trajet_depuis_domicile_etudiant_in=optionnel_trajet_depuis_domicile_etudiant,
        montant_materiel_specifique_in=to_money_cat(montant_materiel_specifique),
        etudiant_en_filiere_post_bac_in=etudiant_en_filiere_post_bac
    ))
    value = Centimes(valeur=result.aide_scolarite)
    raw_explanation = {
        "critères_applicables_quotient_familial": str(list(map(cat_enum_to_string, result.criteres_applicables_quotient_familial))),
        "calcul_quotient_familial": str(Centimes(valeur=result.revenu_fiscal_reference)) + "/ (12 x (" + str(
            result.nombre_personnes_vivants_au_foyer) + " + " + str(
            result.nombre_unites - result.nombre_personnes_vivants_au_foyer) + "))",
        "quotient_familial": float(Centimes(valeur=result.quotient_familial)),
        "revenu_fiscal_reference": float(Centimes(valeur=result.revenu_fiscal_reference)),
        "critères_applicables_aide_scolarité": str(list(map(cat_enum_to_string, result.criteres_applicables))),
        "valeur_point": str(Centimes(valeur=result.valeur_point)),
        "calcul_aide_scolarité": str(Centimes(valeur=result.valeur_point)) + " x " + str(result.nb_points) + " = " + str(value)
    }


    return Response(
        value=value,
        explanation= raw_explanation
    )

def get_catala_quotient_familial_aide_scolarite(menage: Menage, etudiants_fiscalement_independants: list[FoyerFiscal]) -> Response[Centimes]:
    menage_cat = to_menage_cat(menage)
    etudiants_cat = to_personne_cat_list(etudiants_fiscalement_independants)
    result = calcul_quotient_familial_aide_scolarite(CalculQuotientFamilialAideScolariteIn(menage_agent_in=menage_cat, etudiants_fiscalement_independants_in=etudiants_cat))
    value = Centimes(valeur=result.quotient_familial)
    return Response (
        value=value,
        explanation= {
            "critères_applicables": str(list(map(cat_enum_to_string, result.criteres_applicables))),
            "calcul" :str(Centimes(valeur=result.revenu_fiscal_reference)) + "/ (12 x (" + str(result.nombre_personnes_vivants_au_foyer) + " + " + str(result.nombre_unites - result.nombre_personnes_vivants_au_foyer) +"))"
        }
    )

def get_catala_aide_handicap_moins_20ans(annee_demandee: int, date_naissance: date, date_fin_validite: date, pourcentage_incapacite_permanente: int, pourcentage_hors_internat: int) -> Response[Centimes]:
    result = calcul_aide_handicap_moins20_ans(
        CalculAideHandicapMoins20AnsIn(
            annee_demandee_in= to_integer_cat(annee_demandee),
            date_naissance_enfant_in= to_date_cat(date_naissance),
            date_fin_validite_AEEH_in= to_date_cat(date_fin_validite),
            pourcentage_incapacite_permanente_in= to_integer_cat(pourcentage_incapacite_permanente),
            pourcentage_temps_hors_internat_avec_prise_en_charge_in= to_integer_cat(pourcentage_hors_internat)
        )
    )
    value = Centimes(valeur=result.aide_handicap)
    return Response (
        value= value,
        explanation= {
            "versements": [from_versement_cat(v) for v in result.versements],
            "alerte_derniere_annee": bool(result.alerte_derniere_annee.value)
        }
    )

def get_catala_sejour_loisir_sans_hebergement(date_naissance: date, date_debut_sejour: date, duree_sejour: float, montant_debourse: Centimes, montant_pris_en_charge_par_autre_organisme: Centimes, quotient_familial: Centimes, centre_agree: bool) -> Response[Centimes]:
    result = calcul_sejour_loisir_sans_hebergement(
        CalculSejourLoisirSansHebergementIn(
            date_naissance_in=to_date_cat(date_naissance),
            date_debut_sejour_in=to_date_cat(date_debut_sejour),
            duree_sejour_in=to_decimal_cat(duree_sejour),
            montant_debourse_in=to_money_cat(montant_debourse),
            montant_pris_en_charge_par_autre_organisme_in=to_money_cat(montant_pris_en_charge_par_autre_organisme),
            quotient_familial_in=to_money_cat(quotient_familial),
            centre_agree_in=to_bool_cat(centre_agree)
        )
    )
    value = Centimes(valeur=result.aide)
    return Response(
        value=value,
        explanation={
            "taux_jour": str(Centimes(valeur=result.taux_jour)),
            "taux_demi_jour": str(Centimes(valeur=result.taux_demi_jour)),
            "duree_sejour" : str(duree_sejour),
            "aide": str(value)
        }
    )

def get_catala_centre_vacances_avec_hebergement(date_naissance: date, date_debut_sejour: date, duree_sejour: int, duree_deja_prise_en_charge: int, montant_debourse: Centimes, montant_pris_en_charge_par_autre_organisme: Centimes, quotient_familial: Centimes, centre_agree: bool) -> Response[Centimes]:
    result = calcul_centre_de_vacances_avec_hebergement(
        CalculCentreDeVacancesAvecHebergementIn(
            date_naissance_in=to_date_cat(date_naissance),
            date_debut_sejour_in=to_date_cat(date_debut_sejour),
            duree_sejour_in=CatalaInteger(duree_sejour),
            duree_deja_prise_en_charge_in=CatalaInteger(duree_deja_prise_en_charge),
            montant_debourse_in=to_money_cat(montant_debourse),
            montant_pris_en_charge_par_autre_organisme_in=to_money_cat(montant_pris_en_charge_par_autre_organisme),
            quotient_familial_in=to_money_cat(quotient_familial),
            centre_agree_in=to_bool_cat(centre_agree)
        )
    )
    value = Centimes(valeur=result.aide)
    return Response(
        value=value,
        explanation={
            "ineligibilite": str(list(map(cat_enum_to_string, result.ineligibilite))),
            "duree_eligible": str(result.duree_eligible),
            "taux_jour": str(Centimes(valeur=result.taux_jour)),
            "duree_sejour": str(duree_sejour),
            "duree_deja_prise_en_charge": str(duree_deja_prise_en_charge),
            "aide": str(value)
        }
    )

def get_catala_sejour_educatif(date_naissance: date, date_debut_sejour: date, duree_sejour: int, au_moins_partiellement_en_periode_scolaire: bool, voyages_deja_pris_en_charge_annee_civile: int, voyages_deja_pris_en_charge_annee_scolaire: int, nb_jours_deja_pris_en_charge_annee_civile: int, enfant_scolarise: bool, montant_debourse: Centimes, montant_pris_en_charge_par_autre_organisme: Centimes, quotient_familial: Centimes, classe_agreee: bool) -> Response[Centimes]:
    result = calcul_sejour_educatif(
        CalculSejourEducatifIn(
            date_naissance_in=to_date_cat(date_naissance),
            date_debut_sejour_in=to_date_cat(date_debut_sejour),
            duree_sejour_in=to_integer_cat(duree_sejour),
            au_moins_partiellement_en_periode_scolaire_in=to_bool_cat(au_moins_partiellement_en_periode_scolaire),
            voyages_deja_pris_en_charge_annee_civile_in=to_integer_cat(voyages_deja_pris_en_charge_annee_civile),
            voyages_deja_pris_en_charge_annee_scolaire_in=to_integer_cat(voyages_deja_pris_en_charge_annee_scolaire),
            nb_jours_deja_pris_en_charge_annee_civile_in=to_integer_cat(nb_jours_deja_pris_en_charge_annee_civile),
            enfant_scolarise_in=to_bool_cat(enfant_scolarise),
            montant_debourse_in=to_money_cat(montant_debourse),
            montant_pris_en_charge_par_autre_organisme_in=to_money_cat(montant_pris_en_charge_par_autre_organisme),
            quotient_familial_in=to_money_cat(quotient_familial),
            classe_agreee_in=to_bool_cat(classe_agreee)
        )
    )
    value = Centimes(valeur=result.aide)
    return Response(
        value=value,
        explanation={
            "ineligibilite": str(list(map(cat_enum_to_string, result.ineligibilite))),
            "duree_eligible": str(result.duree_eligible),
            "taux_jour": str(Centimes(valeur=result.taux_jour)),
            "duree_sejour": str(duree_sejour),
            "nb_jours_deja_pris_en_charge_annee_civile": str(nb_jours_deja_pris_en_charge_annee_civile),
            "aide": str(value)
        }
    )

def get_catala_sejour_linguistique(date_naissance: date, date_debut_sejour: date, duree_sejour: int, duree_sejour_hors_vacances_scolaire: int, nb_jours_deja_pris_en_charge_annee_civile: int, montant_debourse: Centimes, montant_pris_en_charge_par_autre_organisme: Centimes, quotient_familial: Centimes) -> Response[Centimes]:
    result = calcul_sejour_linguistique(
        CalculSejourLinguistiqueIn(
            date_naissance_in=to_date_cat(date_naissance),
            date_debut_sejour_in=to_date_cat(date_debut_sejour),
            duree_sejour_in=to_integer_cat(duree_sejour),
            duree_sejour_hors_vacances_scolaire_in=to_integer_cat(duree_sejour_hors_vacances_scolaire),
            nb_jours_deja_pris_en_charge_annee_civile_in=to_integer_cat(nb_jours_deja_pris_en_charge_annee_civile),
            montant_debourse_in=to_money_cat(montant_debourse),
            montant_pris_en_charge_par_autre_organisme_in=to_money_cat(montant_pris_en_charge_par_autre_organisme),
            quotient_familial_in=to_money_cat(quotient_familial)
        )
    )
    value = Centimes(valeur=result.aide)
    return Response(
        value=value,
        explanation={
            "ineligibilite": str(list(map(cat_enum_to_string, result.ineligibilite))),
            "duree_eligible": str(result.duree_eligible),
            "taux_jour": str(Centimes(valeur=result.taux_jour)),
            "duree_sejour": str(duree_sejour),
            "duree_sejour_hors_vacances_scolaire": str(duree_sejour_hors_vacances_scolaire),
            "nb_jours_deja_pris_en_charge_annee_civile": str(nb_jours_deja_pris_en_charge_annee_civile),
            "aide": str(value)
        }
    )

def get_catala_sejour_specialise(date_fin_sejour: date, duree_sejour: int, duree_deja_prise_en_charge: int, montant_debourse: Centimes, montant_pris_en_charge_par_autre_organisme: Centimes) -> Response[Centimes]:
    result = calcul_sejour_specialise(
        CalculSejourSpecialiseIn(
            date_fin_sejour_in=to_date_cat(date_fin_sejour),
            duree_sejour_in=to_integer_cat(duree_sejour),
            duree_deja_prise_en_charge_in=to_integer_cat(duree_deja_prise_en_charge),
            montant_debourse_in=to_money_cat(montant_debourse),
            montant_pris_en_charge_par_autre_organisme_in=to_money_cat(montant_pris_en_charge_par_autre_organisme)
        )
    )
    value = Centimes(valeur=result.aide)
    return Response(
        value=value,
        explanation={
            "ineligibilite": str(list(map(cat_enum_to_string, result.ineligibilite))),
            "duree_eligible": str(result.duree_eligible),
            "allocation_differentielle_possible": str(result.allocation_differentielle_possible),
            "taux_jour": str(Centimes(valeur=result.taux_jour)),
            "duree_sejour": str(duree_sejour),
            "duree_deja_prise_en_charge": str(duree_deja_prise_en_charge),
            "aide": str(value),
            "versement_pas_avant": str(result.versement_pas_avant)
        }
    )

def get_catala_sejour_gite(date_naissance: date, date_debut_sejour: date, duree_sejour: int, incapacite_permanente_superieure_50: bool, duree_deja_prise_en_charge: int, montant_debourse: Centimes, montant_pris_en_charge_par_autre_organisme: Centimes, quotient_familial: Centimes, en_pension: bool) -> Response[Centimes]:
    result = calcul_sejour_gite(
        CalculSejourGiteIn(
            date_naissance_in=to_date_cat(date_naissance),
            date_debut_sejour_in=to_date_cat(date_debut_sejour),
            duree_sejour_in=to_integer_cat(duree_sejour),
            incapacite_permanente_superieure_50_in=to_bool_cat(incapacite_permanente_superieure_50),
            duree_deja_prise_en_charge_in=to_integer_cat(duree_deja_prise_en_charge),
            montant_debourse_in=to_money_cat(montant_debourse),
            montant_pris_en_charge_par_autre_organisme_in=to_money_cat(montant_pris_en_charge_par_autre_organisme),
            quotient_familial_in=to_money_cat(quotient_familial),
            en_pension_in=to_bool_cat(en_pension)
        )
    )
    value = Centimes(valeur=result.aide)
    return Response(
        value=value,
        explanation={
            "ineligibilite": str(list(map(cat_enum_to_string, result.ineligibilite))),
            "duree_eligible": str(result.duree_eligible),
            "taux_jour": str(Centimes(valeur=result.taux_jour)),
            "duree_sejour": str(duree_sejour),
            "duree_deja_prise_en_charge": str(duree_deja_prise_en_charge),
            "aide": str(value)
        }
    )

def get_catala_trousseau_neige(date_naissance: date, date_debut_sejour: date, date_fin_sejour: date, montant_debourse: Centimes, montant_pris_en_charge_par_autre_organisme: Centimes, deja_percu_cette_annee_scolaire: bool, quotient_familial: Centimes, centre_agree: bool) -> Response[Centimes]:
    result = calcul_trousseau_neige(
        CalculTrousseauNeigeIn(
            date_naissance_in=to_date_cat(date_naissance),
            date_debut_sejour_in=to_date_cat(date_debut_sejour),
            date_fin_sejour_in=to_date_cat(date_fin_sejour),
            montant_debourse_in=to_money_cat(montant_debourse),
            montant_pris_en_charge_par_autre_organisme_in=to_money_cat(montant_pris_en_charge_par_autre_organisme),
            deja_percu_cette_annee_scolaire_in=to_bool_cat(deja_percu_cette_annee_scolaire),
            quotient_familial_in=to_money_cat(quotient_familial),
            centre_agree_in=to_bool_cat(centre_agree)
        )
    )
    value = Centimes(valeur=result.aide)
    return Response(
        value=value,
        explanation={
            "ineligibilite": str(list(map(cat_enum_to_string, result.ineligibilite))),
            "aide": str(value)
        }
    )

def get_catala_sejour_maison_repos(prescription_medicale: bool, etablissement_agree: bool, duree_sejour: int, date_debut_sejour: date, date_naissance_enfants: list[date], nb_jours_deja_pris_en_charge_annee_civile: int) -> Response[Centimes]:
    result = calcul_sejour_repos(
        CalculSejourReposIn(
            prescription_medicale_in=to_bool_cat(prescription_medicale),
            etablissement_agree_in=to_bool_cat(etablissement_agree),
            duree_sejour_in=to_integer_cat(duree_sejour),
            date_debut_sejour_in=to_date_cat(date_debut_sejour),
            date_naissance_enfants_in=to_date_list_cat(date_naissance_enfants),
            nb_jours_deja_pris_en_charge_annee_civile_in=to_integer_cat(nb_jours_deja_pris_en_charge_annee_civile)
        )
    )
    value = Centimes(valeur=result.aide)
    return Response(
        value=value,
        explanation={
            "ineligibilite": str(list(map(cat_enum_to_string, result.ineligibilite))),
            "duree_eligible": str(result.duree_eligible),
            "enfants_eligibles": [from_date_cat(d) for d in result.enfants_eligibles],
            "taux_jour": str(Centimes(valeur=result.taux_jour)),
            "aide": str(value)
        }
    )

def get_catala_aide_logement(date_demande: date, date_demenagement: date, date_demande_precedente: date | None, montant_debourse: Centimes, montant_pris_en_charge_par_autre_organisme: Centimes, jeune_menage: bool, inclus_personne_en_situation_de_handicap: bool, nb_membres_du_foyer: int, dont_personnes_a_charge: int, revenu_fiscal_reference: Centimes) -> Response[Centimes]:
    from app.catala.generated.catala_runtime import Option

    date_demande_precedente_in = Option(to_date_cat(date_demande_precedente)) if date_demande_precedente else Option(None)

    result = calcul_aide_logement(
        CalculAideLogementIn(
            date_demande_in=to_date_cat(date_demande),
            date_demenagement_in=to_date_cat(date_demenagement),
            date_demande_precedente_in=date_demande_precedente_in,
            montant_debourse_in=to_money_cat(montant_debourse),
            montant_pris_en_charge_par_autre_organisme_in=to_money_cat(montant_pris_en_charge_par_autre_organisme),
            jeune_menage_in=to_bool_cat(jeune_menage),
            inclus_personne_en_situation_de_handicap_in=to_bool_cat(inclus_personne_en_situation_de_handicap),
            nb_membres_du_foyer_in=to_integer_cat(nb_membres_du_foyer),
            dont_personnes_a_charge_in=to_integer_cat(dont_personnes_a_charge),
            revenu_fiscal_reference_in=to_money_cat(revenu_fiscal_reference)
        )
    )
    value = Centimes(valeur=result.aide)
    return Response(
        value=value,
        explanation={
            "ineligibilite": str(list(map(cat_enum_to_string, result.ineligibilite))),
            "pourcentage": str(result.pourcentage),
            "aide": str(value)
        }
    )
