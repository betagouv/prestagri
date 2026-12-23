"""
Models and constants for Demarche Numerique integration
"""
from enum import Enum


MISSING_DATA = "information manquante"


class ChampLabel(Enum):
    """Enum for all field labels in Demarche Numerique"""
    # General fields
    LABEL_SECURITE_SOCIALE = "Numéro de sécurité sociale"
    LABEL_MATRICULE = "Numéro d'immatriculation"
    LABEL_ADDRESS = "Adresse postale personnelle"
    LABEL_BIRTHDATE = "Date de naissance"
    LABEL_CATEGORY = "Quelle est votre catégorie d'agent ?"
    LABEL_AFFECTATION = "Quelle est votre administration d'affectation ?"
    LABEL_INSTRUCTION_REPETABLE = "Instruction de prestation"
    LABEL_PRESTATION_REPETABLE = "Demande de prestation"
    LABEL_TYPE_PRESTATION = "Quelle prestation demandez-vous ?"
    LABEL_ANNOTATION_TYPE_PRESTATION = "Type de prestation demandée (rempli automatiquement, ne pas modifier)"
    LABEL_ENFANT_CONCERNE = "Nom et prénom de l'enfant concerné"
    LABEL_BENEFICIAIRE = "Bénéficiaire (rempli automatiquement, ne pas modifier)"
    LABEL_ASSOCIATED_PRESTATION = "Identifiant de prestation (rempli automatiquement, ne pas modifier)"
    LABEL_SIMULATION_QF = "Quotient familial (rempli automatiquement, ne pas modifier)"
    LABEL_SIMULATION_AMOUNT = "Montant calculé par simulation (rempli automatiquement, ne pas modifier)"
    LABEL_SIMULATION_EXPLANATION = "Explication de la simulation (rempli automatiquement, ne pas modifier)"
    LABEL_QF_RETENU = "Quotient familial retenu"
    LABEL_MONTANT_RETENU = "Montant de l'aide retenu"
    LABEL_ENFANT_PORTEUR_HANDICAP = "L'enfant est-il porteur d'un handicap ?"
    LABEL_ENFANT_GARDE_ALTERNEE = "L'enfant est-il en garde alternée ?"
    LABEL_PARENT_ISOLE = "Êtes-vous un parent isolé ?"
    LABEL_OUTRE_MER = "Résidez vous en Outre-Mer ?"
    LABEL_REVENU_FISCAL = "Revenu fiscal de référence (arrondi à l'euro)"
    LABEL_AVIS_IMPOTS_DEPENDANTS = "Nombre de personnes rattachées à l'avis d'imposition"

    # Prestation Aide scolarité
    LABEL_REVENU_FISCAL_ENFANT = "Revenu fiscal de référence de l'enfant (arrondi à l'euro)"
    LABEL_AVIS_IMPOTS_DEPENDANTS_ENFANT = "Nombre de personnes rattachées à l'avis d'imposition de l'enfant"
    LABEL_DISTANCE_AGENT_ECOLE = "Quelle est la distance entre votre logement et l'établissement scolaire de votre enfant (en km)"
    LABEL_DUREE_AGENT_ECOLE = "Quelle est la durée du trajet entre votre logement et l'établissement scolaire de votre enfant (en min)"
    LABEL_DISTANCE_ENFANT_ECOLE = "Quelle est la distance entre le logement de votre enfant et son établissement scolaire (en km))"
    LABEL_DUREE_ENFANT_ECOLE = "Quelle est la durée du trajet entre le logement de votre enfant et son établissement scolaire (en min)"
    LABEL_MATERIEL_SPECIFIQUE = "Quel est le montant total des factures acquittées ? (arrondi à l'euros près)"
    LABEL_ENFANT_ETUDES_SUPERIEURES = "Votre enfant est-il un étudiant en études supérieures ?"

    # Prestation Handicap
    LABEL_NAISSANCE_ENFANT = "Date de naissance de l'enfant"
    LABEL_ANNEE_DEMANDEE = "Année pour laquelle est faite la demande"
    LABEL_FIN_AEEH = "Quelle est la date de fin de validité de la décision de la CDAPH ?"
    LABEL_POURCENTAGE_INCAPACITE = "Quel est le pourcentage d'incapacité permanente de votre enfant ?"
    LABEL_POURCENTAGE_EN_INTERNAT = "Quel pourcentage de l'année votre enfant est il pris en charge par cet internat ?"

    # Prestation Séjour Loisir Sans Hébergement
    LABEL_DATE_DEBUT_SEJOUR = "Date de début du séjour"
    LABEL_DUREE_SEJOUR = "Durée du séjour (en jours)"
    LABEL_MONTANT_DEBOURSE_SEJOUR = "Montant déboursé pour le séjour (en euros)"
    LABEL_CENTRE_AGREE = "Le centre est-il agréé par le ministère de l'Éducation Nationale ?"

    # Prestation Centre de Vacances avec Hébergement
    LABEL_DUREE_DEJA_PRISE_EN_CHARGE = "Nombre de jours déjà pris en charge cette année civile"
    LABEL_MONTANT_PRISE_EN_CHARGE_AUTRE_ORGANISME = "Montant pris en charge par un autre organisme (en euros)"
