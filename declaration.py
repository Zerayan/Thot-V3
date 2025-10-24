from BDD import *
from log import logger
from saisie import Saisie


saisie = Saisie()

# Définition des constantes #
FICHIER_DXF = "./ezpdf - exemple.dxf"
FICHIER_PNG = "./ezpdf - exemple.png"



Pro_Accro = (0,0)
Plac_Comp = Pro_Accro
Plac_Comp_Inc_X = 0
Plac_Comp_Inc_Y = 40

Deb_Tot_Comp: float = 0

Dint_Centrale: float = 0 # Diamètre intérieur de la tuyauterie nécessaire
DN_Centrale: str  = "" # DN de la tuyauterie choisie
Lg_Centrale: int = 25 # longueure estimée de la centrale

# Déclaration des listes
Liste_compresseurs = [] # Contient la liste des compresseurs du dessin
Liste_cuves = [] # Contient la liste des cuves du dessin
Liste_secheurs = [] # Contient la liste des sécheurs du dessin
Liste_filtres = [] # Contient la liste des filtres du dessin
Liste_ouvrages = [] # Contient la liste des ouvrages nécessaires au chantier

# Préprarer la requète Marque
Res_Marque_Comp = get_marques_comp()
Res_Cuve = get_all_Cuves()
Res_Marque_Filtre = get_marques_filtre()
Titre_Marque = "Voulez-vous choisir une machine connue ou saisir manuellement ?"
Choix_Marque = ["Saisie manuelle"] + [x[1] for x in Res_Marque_Comp]

# Préparer la requète Compresseur
Titre_Machine = "Choisir le compresseur"


# Préparer la requète de la cuve
Titre_Cuve = "Voulez-vous choisir une cuve connue ou saisir manuellement ?"
Choix_Cuve = ["Saisie manuelle"] + [x[0]+" "+x[1]+" "+x[2]+" "+str(x[3])+"L "+str(x[4])+"bar "+x[5] for x in Res_Cuve]

# Préparer le question suite
Titre_Ajout_Element = "Que voulez-vous faire maintenant ?"
Choix_Ajout_Element = ["Arreter le dessin", "Commencer un by-pass", "Ajouter une cuve", "Ajouter un filtre", "Ajouter un sécheur", "Fermer un by-pass", "Supprimer le dernier élément positionné"]

# Preparer la question pour les filtres
TitreQualite_Filtre = "Quel type de filtre voulez-vous ajouter ?"
ChoixQualite_Filtre = ["Micronique", "Sub-Micronique", "Charbon"]
TitreMarque_Filtre = "Voulez-vous choisir une marque connue ou saisir manuellement ?"
ChoixMarque_Filtre = ["Saisie manuelle"] + [x[0] for x in Res_Marque_Filtre]
Titre_Filtre = "Voulez-vous choisir un filtre connu ou saisir manuellement ?"


def get_context():
    saisie = Saisie()
    global P_REL, P_ABS, DELTA_P
    P_ABS = saisie.Nb("Quelle est la pression de service en bar du client ?", P_ABS)
    DELTA_P = saisie.Nb("Quelle est la perte de pression autorisée sur la centrale (hors traitement) en bar du client ?", DELTA_P)