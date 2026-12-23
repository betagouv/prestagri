import sentry_sdk
from datetime import  date
from fastapi import APIRouter

from app.services.gps import get_trajet
from app.services.properties import properties
from app.utils import logger
from app.model import Menage, FoyerFiscal, Response, Centimes, Trajet
from app.services.quotient_familial import get_quotient_familial
from app.services.aide_scolarite import get_aide_scolarite
from app.services.prestations.handicap import get_aide_handicap_moins_20ans
from app.services.prestations.sejour_loisir_sans_hebergement import get_sejour_loisir_sans_hebergement
from app.services.prestations.centre_vacances_avec_hebergement import get_centre_vacances_avec_hebergement
from app.services.prestations.sejour_educatif import get_sejour_educatif
from app.services.prestations.sejour_linguistique import get_sejour_linguistique
from app.services.prestations.sejour_specialise import get_sejour_specialise
from app.services.prestations.sejour_gite import get_sejour_gite
from app.services.prestations.trousseau_neige import get_trousseau_neige
from app.services.prestations.sejour_maison_repos import get_sejour_maison_repos

router = APIRouter()

@router.get("/quotient_familial")
def read_quotient_familial(
    foyer_fiscal_agent_revenu: int,
    foyer_fiscal_agent_membres: int,
    foyer_fiscal_conjoint_revenu: int | None = None,
    foyer_fiscal_conjoint_membres: int | None = None,
    foyer_fiscal_etudiant_revenu: int | None = None,
    foyer_fiscal_etudiant_membres: int | None = None,
    beneficiaire_porteur_handicap: bool = False,
    garde_alternee: bool = False,
    parent_isole: bool = False,
    outre_mer: bool = False
    ) -> Response :
    try :
        menage = Menage.create_menage(foyer_fiscal_agent_revenu, foyer_fiscal_agent_membres,
            foyer_fiscal_conjoint_revenu, foyer_fiscal_conjoint_membres,
            foyer_fiscal_etudiant_revenu, foyer_fiscal_etudiant_membres,
            beneficiaire_porteur_handicap, garde_alternee, parent_isole, outre_mer)

        response = get_quotient_familial(menage)
        return Response(value=str(response.value), explanation= response.explanation)
    except Exception as e:
        sentry_sdk.capture_exception(e)
        logger.exception(e)
        return Response(value="Une erreur est survenue", explanation=properties.error_contact)

@router.get("/aide_scolarite/adresse")
def read_quotient_familial_aide_scolarite(
    foyer_fiscal_agent_revenu: int,
    foyer_fiscal_agent_membres: int,
    adresse_agent: str,
    adresse_etablissement: str,
    foyer_fiscal_conjoint_revenu: int | None = None,
    foyer_fiscal_conjoint_membres: int | None = None,
    foyer_fiscal_etudiant_revenu: int | None = None,
    foyer_fiscal_etudiant_membres: int | None = None,
    beneficiaire_porteur_handicap: bool = False,
    garde_alternee: bool = False,
    parent_isole: bool = False,
    outre_mer: bool = False,
    adresse_etudiant: str | None = None,
    montant_materiel_specifique: int | None = None,
    etudiant_post_bac: bool = False,
    ) -> Response:
    try:
        menage = Menage.create_menage(foyer_fiscal_agent_revenu, foyer_fiscal_agent_membres,
                                      foyer_fiscal_conjoint_revenu, foyer_fiscal_conjoint_membres,
                                      None, None,
                                      beneficiaire_porteur_handicap, garde_alternee, parent_isole, outre_mer)
        etudiant_independant = FoyerFiscal(revenu=Centimes.from_euros_int(foyer_fiscal_etudiant_revenu), personnes=foyer_fiscal_etudiant_membres or 0) if foyer_fiscal_etudiant_revenu is not None else None
        trajet_etudiant =  get_trajet(adresse_depart=adresse_etudiant, adresse_arrivee=adresse_etablissement)  if (adresse_etudiant is not None ) else None
        trajet_agent = get_trajet(adresse_depart=adresse_agent, adresse_arrivee=adresse_etablissement)
        montant_materiel = Centimes.from_euros_int(montant_materiel_specifique) if montant_materiel_specifique is not None else None

        response = get_aide_scolarite(menage, etudiant_independant, trajet_agent, trajet_etudiant ,montant_materiel,etudiant_post_bac)
        return Response(value=str(response.value) , explanation=response.explanation)
    except Exception as e:
        sentry_sdk.capture_exception(e)
        logger.exception(e)
        return Response(value="Une erreur est survenue", explanation=properties.error_contact)

@router.get("/aide_scolarite/trajet")
def read_quotient_familial_aide_scolarite(
    foyer_fiscal_agent_revenu: int,
    foyer_fiscal_agent_membres: int,
    trajet_agent_km: int,
    trajet_agent_min: int,
    foyer_fiscal_conjoint_revenu: int | None = None,
    foyer_fiscal_conjoint_membres: int | None = None,
    foyer_fiscal_etudiant_revenu: int | None = None,
    foyer_fiscal_etudiant_membres: int | None = None,
    beneficiaire_porteur_handicap: bool = False,
    garde_alternee: bool = False,
    parent_isole: bool = False,
    outre_mer: bool = False,
    trajet_etudiant_km: int | None = None,
    trajet_etudiant_min: int | None = None,
    montant_materiel_specifique: int | None = None,
    etudiant_post_bac: bool = False,
    ) -> Response:
    try:
        menage = Menage.create_menage(foyer_fiscal_agent_revenu, foyer_fiscal_agent_membres,
                                      foyer_fiscal_conjoint_revenu, foyer_fiscal_conjoint_membres,
                                      None, None,
                                      beneficiaire_porteur_handicap, garde_alternee, parent_isole, outre_mer)
        etudiant_independant = FoyerFiscal(revenu=Centimes.from_euros_int(foyer_fiscal_etudiant_revenu), personnes=foyer_fiscal_etudiant_membres or 0) if foyer_fiscal_etudiant_revenu is not None else None
        trajet_etudiant = Trajet(distance_km=trajet_etudiant_km, duree_minutes=trajet_etudiant_min) if (trajet_etudiant_km is not None and trajet_etudiant_min is not None) else None
        trajet_agent = Trajet(distance_km=trajet_agent_km, duree_minutes=trajet_agent_min)
        montant_materiel = Centimes.from_euros_int(montant_materiel_specifique) if montant_materiel_specifique is not None else None

        response = get_aide_scolarite(menage, etudiant_independant, trajet_agent, trajet_etudiant ,montant_materiel,etudiant_post_bac)
        return Response(value=str(response.value) , explanation=response.formatted_explanation)
    except Exception as e:
        sentry_sdk.capture_exception(e)
        logger.exception(e)
        return Response(value="Une erreur est survenue", explanation=properties.error_contact)

@router.get("/handicap_moins_20ans")
def read_aide_handicap_moins_20ans(
    annee_demandee: int,
    date_naissance_enfant: date,
    date_fin_validite_aeeh: date,
    pourcentage_incapacite_permanente: int,
    pourcentage_temps_hors_internat_avec_prise_en_charge : int = 100,
    ) -> Response :
    try :
        response = get_aide_handicap_moins_20ans(annee_demandee=annee_demandee, date_naissance=date_naissance_enfant,date_fin_validite=date_fin_validite_aeeh, pourcentage_incapacite_permanente=pourcentage_incapacite_permanente, pourcentage_hors_internat=pourcentage_temps_hors_internat_avec_prise_en_charge)
        return Response(value=str(response.value), explanation= response.formatted_explanation)
    except Exception as e:
        sentry_sdk.capture_exception(e)
        logger.exception(e)
        return Response(value="Une erreur est survenue", explanation=properties.error_contact)

@router.get("/error-simulator")
async def trigger_error():
    logger.info('This will be sent to Sentry')
    try:
        division_by_zero = 1 / 0
    except Exception as e:
        sentry_sdk.capture_exception(e)
        logger.exception(e)
        return Response(value="Une erreur est survenue", explanation=properties.error_contact)


@router.get("/centre_vacances_avec_hebergement")
def read_centre_vacances_avec_hebergement(
    foyer_fiscal_agent_revenu: int,
    foyer_fiscal_agent_membres: int,
    date_naissance: date,
    date_debut_sejour: date,
    duree_sejour: int,
    duree_deja_prise_en_charge: int,
    montant_debourse: int,
    centre_agree: bool = True,
    montant_pris_en_charge_par_autre_organisme: int = 0,
    foyer_fiscal_conjoint_revenu: int | None = None,
    foyer_fiscal_conjoint_membres: int | None = None,
    beneficiaire_porteur_handicap: bool = False,
    garde_alternee: bool = False,
    parent_isole: bool = False,
    outre_mer: bool = False
) -> Response:
    try:
        menage = Menage.create_menage(
            foyer_fiscal_agent_revenu, foyer_fiscal_agent_membres,
            foyer_fiscal_conjoint_revenu, foyer_fiscal_conjoint_membres,
            None, None,
            beneficiaire_porteur_handicap, garde_alternee, parent_isole, outre_mer
        )
        response = get_centre_vacances_avec_hebergement(
            menage=menage,
            date_naissance=date_naissance,
            date_debut_sejour=date_debut_sejour,
            duree_sejour=duree_sejour,
            duree_deja_prise_en_charge=duree_deja_prise_en_charge,
            montant_debourse=Centimes.from_euros_int(montant_debourse),
            montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(montant_pris_en_charge_par_autre_organisme),
            centre_agree=centre_agree
        )
        return Response(value=str(response.value), explanation=response.explanation, formatted_explanation=response.formatted_explanation)
    except Exception as e:
        sentry_sdk.capture_exception(e)
        logger.exception(e)
        return Response(value="Une erreur est survenue", explanation=properties.error_contact)


@router.get("/sejour_loisir_sans_hebergement")
def read_sejour_loisir_sans_hebergement(
    foyer_fiscal_agent_revenu: int,
    foyer_fiscal_agent_membres: int,
    date_naissance: date,
    date_debut_sejour: date,
    duree_sejour: float,
    montant_debourse: int,
    centre_agree: bool = True,
    montant_pris_en_charge_par_autre_organisme: int = 0,
    foyer_fiscal_conjoint_revenu: int | None = None,
    foyer_fiscal_conjoint_membres: int | None = None,
    beneficiaire_porteur_handicap: bool = False,
    garde_alternee: bool = False,
    parent_isole: bool = False,
    outre_mer: bool = False
) -> Response:
    try:
        menage = Menage.create_menage(
            foyer_fiscal_agent_revenu, foyer_fiscal_agent_membres,
            foyer_fiscal_conjoint_revenu, foyer_fiscal_conjoint_membres,
            None, None,
            beneficiaire_porteur_handicap, garde_alternee, parent_isole, outre_mer
        )
        response = get_sejour_loisir_sans_hebergement(
            menage=menage,
            date_naissance=date_naissance,
            date_debut_sejour=date_debut_sejour,
            duree_sejour=duree_sejour,
            montant_debourse=Centimes.from_euros_int(montant_debourse),
            montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(montant_pris_en_charge_par_autre_organisme),
            centre_agree=centre_agree
        )
        return Response(value=str(response.value), explanation=response.explanation, formatted_explanation=response.formatted_explanation)
    except Exception as e:
        sentry_sdk.capture_exception(e)
        logger.exception(e)
        return Response(value="Une erreur est survenue", explanation=properties.error_contact)


@router.get("/sejour_educatif")
def read_sejour_educatif(
    foyer_fiscal_agent_revenu: int,
    foyer_fiscal_agent_membres: int,
    date_naissance: date,
    date_debut_sejour: date,
    duree_sejour: int,
    au_moins_partiellement_en_periode_scolaire: bool = True,
    voyages_deja_pris_en_charge_annee_civile: int = 0,
    voyages_deja_pris_en_charge_annee_scolaire: int = 0,
    nb_jours_deja_pris_en_charge_annee_civile: int = 0,
    enfant_scolarise: bool = True,
    montant_debourse: int = 0,
    classe_agreee: bool = True,
    montant_pris_en_charge_par_autre_organisme: int = 0,
    foyer_fiscal_conjoint_revenu: int | None = None,
    foyer_fiscal_conjoint_membres: int | None = None,
    beneficiaire_porteur_handicap: bool = False,
    garde_alternee: bool = False,
    parent_isole: bool = False,
    outre_mer: bool = False
) -> Response:
    try:
        menage = Menage.create_menage(
            foyer_fiscal_agent_revenu, foyer_fiscal_agent_membres,
            foyer_fiscal_conjoint_revenu, foyer_fiscal_conjoint_membres,
            None, None,
            beneficiaire_porteur_handicap, garde_alternee, parent_isole, outre_mer
        )
        response = get_sejour_educatif(
            menage=menage,
            date_naissance=date_naissance,
            date_debut_sejour=date_debut_sejour,
            duree_sejour=duree_sejour,
            au_moins_partiellement_en_periode_scolaire=au_moins_partiellement_en_periode_scolaire,
            voyages_deja_pris_en_charge_annee_civile=voyages_deja_pris_en_charge_annee_civile,
            voyages_deja_pris_en_charge_annee_scolaire=voyages_deja_pris_en_charge_annee_scolaire,
            nb_jours_deja_pris_en_charge_annee_civile=nb_jours_deja_pris_en_charge_annee_civile,
            enfant_scolarise=enfant_scolarise,
            montant_debourse=Centimes.from_euros_int(montant_debourse),
            montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(montant_pris_en_charge_par_autre_organisme),
            classe_agreee=classe_agreee
        )
        return Response(value=str(response.value), explanation=response.explanation, formatted_explanation=response.formatted_explanation)
    except Exception as e:
        sentry_sdk.capture_exception(e)
        logger.exception(e)
        return Response(value="Une erreur est survenue", explanation=properties.error_contact)


@router.get("/sejour_linguistique")
def read_sejour_linguistique(
    foyer_fiscal_agent_revenu: int,
    foyer_fiscal_agent_membres: int,
    date_naissance: date,
    date_debut_sejour: date,
    duree_sejour: int,
    duree_sejour_hors_vacances_scolaire: int,
    nb_jours_deja_pris_en_charge_annee_civile: int,
    montant_debourse: int,
    montant_pris_en_charge_par_autre_organisme: int = 0,
    foyer_fiscal_conjoint_revenu: int | None = None,
    foyer_fiscal_conjoint_membres: int | None = None,
    beneficiaire_porteur_handicap: bool = False,
    garde_alternee: bool = False,
    parent_isole: bool = False,
    outre_mer: bool = False
) -> Response:
    try:
        menage = Menage.create_menage(
            foyer_fiscal_agent_revenu, foyer_fiscal_agent_membres,
            foyer_fiscal_conjoint_revenu, foyer_fiscal_conjoint_membres,
            None, None,
            beneficiaire_porteur_handicap, garde_alternee, parent_isole, outre_mer
        )
        response = get_sejour_linguistique(
            menage=menage,
            date_naissance=date_naissance,
            date_debut_sejour=date_debut_sejour,
            duree_sejour=duree_sejour,
            duree_sejour_hors_vacances_scolaire=duree_sejour_hors_vacances_scolaire,
            nb_jours_deja_pris_en_charge_annee_civile=nb_jours_deja_pris_en_charge_annee_civile,
            montant_debourse=Centimes.from_euros_int(montant_debourse),
            montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(montant_pris_en_charge_par_autre_organisme)
        )
        return Response(value=str(response.value), explanation=response.explanation, formatted_explanation=response.formatted_explanation)
    except Exception as e:
        sentry_sdk.capture_exception(e)
        logger.exception(e)
        return Response(value="Une erreur est survenue", explanation=properties.error_contact)


@router.get("/sejour_specialise")
def read_sejour_specialise(
    date_fin_sejour: date,
    duree_sejour: int,
    duree_deja_prise_en_charge: int,
    montant_debourse: int,
    montant_pris_en_charge_par_autre_organisme: int = 0
) -> Response:
    try:
        response = get_sejour_specialise(
            date_fin_sejour=date_fin_sejour,
            duree_sejour=duree_sejour,
            duree_deja_prise_en_charge=duree_deja_prise_en_charge,
            montant_debourse=Centimes.from_euros_int(montant_debourse),
            montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(montant_pris_en_charge_par_autre_organisme)
        )
        return Response(value=str(response.value), explanation=response.explanation, formatted_explanation=response.formatted_explanation)
    except Exception as e:
        sentry_sdk.capture_exception(e)
        logger.exception(e)
        return Response(value="Une erreur est survenue", explanation=properties.error_contact)


@router.get("/sejour_gite")
def read_sejour_gite(
    foyer_fiscal_agent_revenu: int,
    foyer_fiscal_agent_membres: int,
    date_naissance: date,
    date_debut_sejour: date,
    duree_sejour: int,
    incapacite_permanente_superieure_50: bool,
    duree_deja_prise_en_charge: int,
    montant_debourse: int,
    en_pension: bool,
    montant_pris_en_charge_par_autre_organisme: int = 0,
    foyer_fiscal_conjoint_revenu: int | None = None,
    foyer_fiscal_conjoint_membres: int | None = None,
    beneficiaire_porteur_handicap: bool = False,
    garde_alternee: bool = False,
    parent_isole: bool = False,
    outre_mer: bool = False
) -> Response:
    try:
        menage = Menage.create_menage(
            foyer_fiscal_agent_revenu, foyer_fiscal_agent_membres,
            foyer_fiscal_conjoint_revenu, foyer_fiscal_conjoint_membres,
            None, None,
            beneficiaire_porteur_handicap, garde_alternee, parent_isole, outre_mer
        )
        response = get_sejour_gite(
            menage=menage,
            date_naissance=date_naissance,
            date_debut_sejour=date_debut_sejour,
            duree_sejour=duree_sejour,
            incapacite_permanente_superieure_50=incapacite_permanente_superieure_50,
            duree_deja_prise_en_charge=duree_deja_prise_en_charge,
            montant_debourse=Centimes.from_euros_int(montant_debourse),
            montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(montant_pris_en_charge_par_autre_organisme),
            en_pension=en_pension
        )
        return Response(value=str(response.value), explanation=response.explanation, formatted_explanation=response.formatted_explanation)
    except Exception as e:
        sentry_sdk.capture_exception(e)
        logger.exception(e)
        return Response(value="Une erreur est survenue", explanation=properties.error_contact)


@router.get("/trousseau_neige")
def read_trousseau_neige(
    foyer_fiscal_agent_revenu: int,
    foyer_fiscal_agent_membres: int,
    date_naissance: date,
    date_debut_sejour: date,
    date_fin_sejour: date,
    montant_debourse: int,
    deja_percu_cette_annee_scolaire: bool,
    centre_agree: bool,
    montant_pris_en_charge_par_autre_organisme: int = 0,
    foyer_fiscal_conjoint_revenu: int | None = None,
    foyer_fiscal_conjoint_membres: int | None = None,
    beneficiaire_porteur_handicap: bool = False,
    garde_alternee: bool = False,
    parent_isole: bool = False,
    outre_mer: bool = False
) -> Response:
    try:
        menage = Menage.create_menage(
            foyer_fiscal_agent_revenu, foyer_fiscal_agent_membres,
            foyer_fiscal_conjoint_revenu, foyer_fiscal_conjoint_membres,
            None, None,
            beneficiaire_porteur_handicap, garde_alternee, parent_isole, outre_mer
        )
        response = get_trousseau_neige(
            menage=menage,
            date_naissance=date_naissance,
            date_debut_sejour=date_debut_sejour,
            date_fin_sejour=date_fin_sejour,
            montant_debourse=Centimes.from_euros_int(montant_debourse),
            montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(montant_pris_en_charge_par_autre_organisme),
            deja_percu_cette_annee_scolaire=deja_percu_cette_annee_scolaire,
            centre_agree=centre_agree
        )
        return Response(value=str(response.value), explanation=response.explanation, formatted_explanation=response.formatted_explanation)
    except Exception as e:
        sentry_sdk.capture_exception(e)
        logger.exception(e)
        return Response(value="Une erreur est survenue", explanation=properties.error_contact)


@router.get("/sejour_maison_repos")
def read_sejour_maison_repos(
    prescription_medicale: bool,
    etablissement_agree: bool,
    duree_sejour: int,
    date_debut_sejour: date,
    nb_jours_deja_pris_en_charge_annee_civile: int,
    date_naissance_enfants: str = ""
) -> Response:
    try:
        # Parse the comma-separated list of dates
        if date_naissance_enfants:
            date_list = [date.fromisoformat(d.strip()) for d in date_naissance_enfants.split(",") if d.strip()]
        else:
            date_list = []

        response = get_sejour_maison_repos(
            prescription_medicale=prescription_medicale,
            etablissement_agree=etablissement_agree,
            duree_sejour=duree_sejour,
            date_debut_sejour=date_debut_sejour,
            date_naissance_enfants=date_list,
            nb_jours_deja_pris_en_charge_annee_civile=nb_jours_deja_pris_en_charge_annee_civile
        )
        return Response(value=str(response.value), explanation=response.explanation, formatted_explanation=response.formatted_explanation)
    except Exception as e:
        sentry_sdk.capture_exception(e)
        logger.exception(e)
        return Response(value="Une erreur est survenue", explanation=properties.error_contact)


@router.get("/aide_logement")
def read_aide_logement(
    date_demande: date,
    date_demenagement: date,
    montant_debourse: int,
    jeune_menage: bool,
    inclus_personne_en_situation_de_handicap: bool,
    nb_membres_du_foyer: int,
    dont_personnes_a_charge: int,
    revenu_fiscal_reference: int,
    date_demande_precedente: date | None = None,
    montant_pris_en_charge_par_autre_organisme: int = 0
) -> Response:
    try:
        response = get_aide_logement(
            date_demande=date_demande,
            date_demenagement=date_demenagement,
            date_demande_precedente=date_demande_precedente,
            montant_debourse=Centimes.from_euros_int(montant_debourse),
            montant_pris_en_charge_par_autre_organisme=Centimes.from_euros_int(montant_pris_en_charge_par_autre_organisme),
            jeune_menage=jeune_menage,
            inclus_personne_en_situation_de_handicap=inclus_personne_en_situation_de_handicap,
            nb_membres_du_foyer=nb_membres_du_foyer,
            dont_personnes_a_charge=dont_personnes_a_charge,
            revenu_fiscal_reference=Centimes.from_euros_int(revenu_fiscal_reference)
        )
        return Response(value=str(response.value), explanation=response.explanation, formatted_explanation=response.formatted_explanation)
    except Exception as e:
        sentry_sdk.capture_exception(e)
        logger.exception(e)
        return Response(value="Une erreur est survenue", explanation=properties.error_contact)
