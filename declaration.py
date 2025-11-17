from BDD import *
from log import logger
from saisie import Saisie
from pick import pick

saisie = Saisie()

# Définition des constantes #
FICHIER_DXF = "./ezpdf - exemple.dxf"
FICHIER_PNG = "./ezpdf - exemple.png"

Pro_Accro = (0,0)
Plac_Comp = Pro_Accro
Plac_Comp_Inc_X = 0
Plac_Comp_Inc_Y = 40


Dint_Centrale: float = 0 # Diamètre intérieur de la tuyauterie nécessaire
DN_Centrale: str  = "" # DN de la tuyauterie choisie
Lg_Centrale: int = 25 # longueure estimée de la centrale


def get_choix_marque(equipement:str) -> dict:
    """
    Retourne la liste des choix de marques de l'équipement souhaité
    Ajoute une option de saisie manuelle au début de la liste
    type_element: Type d'équipement ("Compresseur", "Cuve", "Filtre", "Sécheur")
    Retourne une liste de dictionnaires avec les clés 'id' et 'Nom'
    """
    Res_Marque = get_marques_of(equipement)
    Dico = [{'id': -1, 'Nom': 'Saisie Manuelle'}] + Res_Marque
    #Choix_Marque = [dico["Nom"] for dico in [{'id': -1, 'Nom': 'Saisie Manuelle'}] + Res_Marque]
    logger.debug(f"Choix de la marque est : {Dico}")
    return Dico

#Test de get_choix_marque





def get_titre_choix_marque(equipement:str) -> str:
    """
    Retourne le titre de la question pour le choix de marque de l'équipement souhaité
    type_element: Type d'équipement ("Compresseur", "Cuve", "Filtre", "Sécheur")
    Retourne une chaîne de caractères
    """
    return f"Voulez-vous choisir une {equipement} connu(e) ou saisir manuellement ?"

# Exemple d'utilisation de la fonction get_marque_of et pick
#test = pick(get_choix_marque("Compresseur"), get_titre_choix_marque("Compresseur"))
#print(f"Vous avez choisi : {test[0]['Nom']} (ID: {test[0]['id']})")

# Préprarer la requète pour les cuves
Res_Cuve = get_all_Cuves()
Choix_Cuve = ["Saisie manuelle"] + [x[0]+" "+x[1]+" "+x[2]+" "+str(x[3])+"L "+str(x[4])+"bar "+x[5] for x in Res_Cuve]

# Préparer le question suite
Titre_Ajout_Element = "Que voulez-vous faire maintenant ?"
Choix_Ajout_Element = ["Arreter le dessin", "Commencer un by-pass", "Ajouter une cuve", "Ajouter un filtre", "Ajouter un sécheur", "Fermer un by-pass", "Supprimer le dernier élément positionné"]

# Preparer la question pour les filtres
TitreQualite_Filtre = "Quel type de filtre voulez-vous ajouter ?"
ChoixQualite_Filtre = ["Micronique", "Sub-Micronique", "Charbon"]
TitreMarque_Filtre = "Voulez-vous choisir une marque connue ou saisir manuellement ?"
Titre_Filtre = "Voulez-vous choisir un filtre connu ou saisir manuellement ?"

def get_choix_compresseur() -> int:
    """
    Retourne l'id de l'équipement choisi dans la liste, sinon -1 pour une saisie manuelle.
    """
    while True:  # Tant que le compresseur ou saisie manuelle n'a pas été choisi
        try:
            # On récupère et prépare la liste des marques
            Marques = get_choix_marque("Compresseur")
            liste_marques = [x["Nom"] for x in Marques]

            # On propose le choix de la marque
            MarqueChoisie = pick(liste_marques, get_titre_choix_marque("Compresseur"))

            # On récupère l'id de la marque
            id_marque_choisie = next((x["id"] for x in Marques if MarqueChoisie[0] == x["Nom"]), None)
            if id_marque_choisie is None:
                logger.error("Erreur : Impossible de trouver l'ID de la marque choisie.")
                continue

            logger.info(f"La marque choisie est : {MarqueChoisie[0]} (ID: {id_marque_choisie})")

            # Si la marque choisie est saisie manuelle, on arrête et renvoie -1
            if id_marque_choisie == -1:
                logger.info("La sélection manuelle a été choisie.")
                return -1

            # Sinon, on propose les machines connues de la marque
            Machines = get_comp_by_marque(id_marque_choisie)
            if not Machines:
                Liste_Machines = ["Aucune machine connue pour cette marque - Retour au choix de la marque"]
                logger.warning(f"Aucune machine trouvée pour la marque ID {id_marque_choisie}.")
            else:
                Liste_Machines = ["Retour au choix de la marque"] + [
                    f"{x['Ref_AF']} : {x['Nom']} ({x['Puis_Nom_kW']}kW) - Pmax {x['Pres_Max_bar']}b"
                    for x in Machines
                ]

            Mac_Choisie = pick(Liste_Machines, "Choisir le compresseur")
            logger.info(f"Machine choisie : {Mac_Choisie[0]} (id: {Mac_Choisie[1]})")

            # Si l'utilisateur choisit "Retour au choix de la marque"
            if Mac_Choisie[1] == 0:
                logger.info("Retour au choix de la marque.")
                continue

            # Sinon, on retourne l'ID de la machine choisie
            machine_id = Machines[Mac_Choisie[1] - 1]["id"]
            logger.info(f"Machine choisie à pour ID : {machine_id}")
            return machine_id

        except Exception as e:
            logger.error(f"Une erreur inattendue s'est produite : {e}")
            continue
    
#Test de get_choix_compresseur
#print(get_choix_compresseur())

def get_choix_Ouvrage(Type: str, Racine: str, Taille1: str, Taille2: str) -> str:
    """
    Fonction permettant à l'utilisateur de choisur l'ouvrage qu'il souhaite.
    """
    while True: # Tant que le compresseur ou saisie manuelle n'a pas été choisi
        try:
            # Récupérer les ouvrages
            Liste_Ouvrage = get_Ouvrages(Type, Racine, Taille1, Taille2)
            
            if Liste_Ouvrage is None:
                return None

            # Définir la mise en forme
            Long_PID = max(len(o["PID"]) for o in Liste_Ouvrage) + 3
            Long_Fonction = max(len(o["Fonction"]) for o in Liste_Ouvrage) + 3
            Long_Options = max(len(o["Options"]) for o in Liste_Ouvrage) + 3

            # Préparation des choix
            Choix_Ouvrage = [f"{"PID":<{Long_PID}} {"Fonction":<{Long_Fonction}} {"Options":<{Long_Options}}"]
            Choix_Ouvrage.append(f"{"Autre":<{Long_PID}} {"A definir avec le BE":<{Long_Fonction}} {"":<{Long_Options}}")
            for o in Liste_Ouvrage:
                Choix_Ouvrage.append(f"{o["PID"]:<{Long_PID}} {o["Fonction"]:<{Long_Fonction}} {o["Options"]:<{Long_Options}}")

            ouvrage = pick(Choix_Ouvrage, "Veuillez choisir l'ouvrage souhaité :", default_index=1)

            if ouvrage[1] == 0:
                continue
            elif ouvrage[1] == 1:
                return None
            else:
                Code_Ouvrage = Liste_Ouvrage[ouvrage[1] - 2]["PID"]
                return Code_Ouvrage

        except Exception as e:
            logger.error(f"Une erreur inattendue s'est produite : {e}")
            return None



#Test de get_choix_ouvrage
#print(get_choix_Ouvrage("Centrale AC", "NPC", "DN50 - Serti 54", "1\""))