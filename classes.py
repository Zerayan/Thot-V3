# Définition des classes machine
from saisie import Saisie
from BDD import get_cuve_id, get_filtre_id
from log import logger
from declaration import *
from AC import Calcul_Diam_Int

class Projet:
    """
    Représente un projet avec ses caractéristiques principales.

    Attributs :
    - nom_projet : Nom du projet (str)
    - client : Nom du client (str)
    - version : Version du projet (float)
    - P_Rel_Bar : Pression relative requise en bar (float)
    - Debit_m3h : Débit souhaité en m3/h (float)
    - Delta_P : Delta P autorisé sur la tuyauterie de la centrale en bar (float)
    - Temp_Amb_C : Température ambiante maximale de la centrale en °C (int)
    - Liste_compresseurs = [] : Contient la liste des compresseurs du dessin
    - Liste_cuves = [] : Contient la liste des cuves du dessin
    - Liste_secheurs = [] : Contient la liste des sécheurs du dessin
    - Liste_filtres = [] : Contient la liste des filtres du dessin
    - Liste_ouvrages = [] : Contient la liste des ouvrages nécessaires au chantier
    - Liste_Debits = [] : Contient la liste des débits des compresseurs

    Méthodes :
    - __init__ : Initialise un projet avec les attributs donnés.
    - __str__ : Retourne une représentation textuelle du projet.
    - Getters et Setters pour les attributs avec validation.
    """

    def __init__(self, nom_projet="Projet", client: str = "Client", version: int = 1, P_Rel_Bar: float = 7, Debit_m3h: float = 100, Delta_P: float = 0.1, _Temp_Amb_C: int = 35):
        
        # Initialize attributes with default values
        self.nom_projet = nom_projet
        self.client = client
        self.version = version
        self._P_Rel_Bar = P_Rel_Bar
        self._Debit_m3h = Debit_m3h
        self._Delta_P = Delta_P
        self._Temp_Amb_C = _Temp_Amb_C
        self.Liste_compresseurs = []
        self.Liste_cuves = []
        self.Liste_secheurs = []
        self.Liste_filtres = []
        self.Liste_ouvrages = []
        self.Liste_Debits = []

    def saisie_manuelle(self):
        # Use Saisie to get user input
        self.client = saisie.Defaut("Nom du client", "Client")
        self.nom_projet = saisie.Defaut("Nom du projet", "Projet Centrale")
        self.version = saisie.Nb("Version du projet", 1)

        # Use property setters for validation
        self.P_Rel_Bar = saisie.Nb("Pression relative requise en bar", 7)
        self.Debit_m3h = saisie.Nb("Débit souhaité en m3/h", 100)
        self.Delta_P = saisie.Nb("Delta P autorisé sur la tuyauterie de la centrale en bar", 0.1)
        self.Temp_Amb_C = saisie.Nb("Température ambiante maximale de la centrale en °C", 35)

    def __str__(self):
        return f"Projet {self.nom_projet} chez {self.client} \n Version : {self.version} \n Pression requise : {self.P_Rel_Bar} bar \n Débit souhaité : {self.Debit_m3h} m3/h"

    @property
    def P_Rel_Bar(self):
        return self._P_Rel_Bar

    @P_Rel_Bar.setter
    def P_Rel_Bar(self, value):
        if value < 0:
            raise ValueError("La pression relative ne peut pas être négative.")
        self._P_Rel_Bar = value

    @property
    def Debit_m3h(self):
        return self._Debit_m3h

    @Debit_m3h.setter
    def Debit_m3h(self, value):
        if value < 0:
            raise ValueError("Le débit ne peut pas être négatif.")
        self._Debit_m3h = value

    @property
    def Delta_P(self):
        return self._Delta_P

    @Delta_P.setter
    def Delta_P(self, value):
        if value < 0:
            raise ValueError("Le delta P ne peut pas être négatif.")
        elif value > 0.3:
            logger.warning("Un delta P supérieur à 0.3 bar est inhabituel pour une centrale d'air comprimé.")
        self._Delta_P = value

    @property
    def Temp_Amb_C(self):
        return self._Temp_Amb_C

    @Temp_Amb_C.setter
    def Temp_Amb_C(self, value):
        if value < 20 or value > 45:
            logger.warning("La température ambiante saisie est hors des plages habituelles (20°C à 45°C).")
        self._Temp_Amb_C = value

    def Debit_total(self) -> float:
        """
        Calcule et retourne le débit total des compresseurs en m3/h.
        Retourne toujours un float.
        """
        somme = sum(float(comp.debit) for comp in self.Liste_compresseurs)
        return somme
    
    def Debit_secouru(self) -> float:
        """
        Calcule et retourne le débit secouru des compresseurs en m3/h.
        Le débit secouru est le débit total des compresseurs moins le débit du plus grand compresseur.
        Retourne 0 si aucun ou un seul compresseur est présent.
        """
        if len(self.Liste_compresseurs) <= 1:
            return 0.0  # Return 0 if there are no compresseurs or only one

        total_debit = self.Debit_total()
        max_debit = max(float(comp.debit) for comp in self.Liste_compresseurs)
        debit_secouru = total_debit - max_debit

        return debit_secouru

    def Dint_Centrale(self) -> float:
        """
        Calcule et retourne le diamètre intérieur de la tuyauterie nécessaire en mm.
        Utilise la fonction Calcul_Diam_Int pour déterminer le diamètre intérieur.
        Retourne un float représentant le diamètre intérieur en mm.
        """
        diametre_interieur = Calcul_Diam_Int(self.Debit_total(), 25, self.Delta_P, self.P_Rel_Bar + 1)
        return diametre_interieur

    def DN_Centrale(self) -> str:
        """
        Calcule et retourne le DN de la tuyauterie nécessaire en fonction du débit total.
        Utilise la fonction get_DN pour déterminer le DN.
        Retourne une chaîne de caractères représentant le DN.
        """
        diametre_interieur = Calcul_Diam_Int(self.Debit_total(), 25, self.Delta_P, self.P_Rel_Bar + 1)
        dn_tuyauterie = get_DN(diametre_interieur)[0]
        return dn_tuyauterie

class Equipement:
    """
    Classe de base pour les équipements.
    Attributs :
    - nom : Nom de l'équipement (str)
    - modele : Modèle de l'équipement (str)
    - ref_AF : Référence Airflux (str)
    - type_Equipement : Type d'équipement (str) (Compresseur, Cuve, Filtre, Sécheur)
    - marque_id : Marque de l'équipement (int)
    - racc_AC_id : Index du raccordement air comprimé (int)
    """
    def __init__(self, nom: str="Nom", modele: str="Modèle", ref_AF: str="Réf AF", marque_id: int=0, racc_AC_id: int=0):
        self.nom = nom
        self.modele = modele
        self.ref_AF = ref_AF
        self.marque_id = marque_id
        self.racc_AC_id = racc_AC_id
    
    def __str__(self):
        return f"Équipement {self.nom} : {self.modele} - Réf AF : {self.ref_AF} - Marque ID : {self.marque_id} - Raccord AC ID : {self.racc_AC_id}"
    
    def __repr__(self):
        return f"Equipement(nom:{self.nom}, modele:{self.modele}, ref_AF:{self.ref_AF}, marque_id:{self.marque_id}, racc_AC_id:{self.racc_AC_id})"
    

class Compresseur(Equipement):
    """
    Représente un compresseur avec ses caractéristiques principales.
    Attributs :
    - nom : Nom du compresseur (str)
    - modele : Modèle du compresseur (str)
    - options : Options du compresseur (str)
    - debit : Débit en m³/h (float)
    - elec : Données électriques (str)
    - raccordementAC : Type de raccordement (str)
    """
    
    def __init__(self, nom: str="Nom", modele: str="Modèle", options: str="Sans", debit: float="0.0", elec: str="Inconnu", raccordementAC: str="Inconnu", dimensions: str="Sans"):
        """
        Initialise un compresseur.
        :param nom: Nom du compresseur
        :param modele: Modèle du compresseur
        :param options: Options du compresseur
        :param debit: Débit en m³/h
        :param elec: Données électriques
        :param raccordementAC: Type de raccordement
        :param dimensions: Dimensions et poids
        """
        self.nom = nom
        self.modele = modele
        self.options = options
        self.debit = debit
        self.elec = elec
        self.raccordementAC = raccordementAC
        self.dimensions = dimensions

    def __str__(self):
        return f"Compresseur {self.nom} : \n {self.modele} - {self.options} \n {self.debit}m3/h \n {self.elec} \n Racc {self.raccordementAC} \n {self.dimensions}"

    @classmethod
    def saisie(cls, index: int):
        saisie = Saisie()
        print(f"\n--- Saisie du compresseur {index} ---")
        nom = saisie.Defaut("Nom du compresseur", f"C{index}")
        modele = input(f"Modèle du compresseur {index} : ")
        options = input(f"Options du compresseur {index} : ")
        debit = saisie.Nb(f"Débit du compresseur {index} en m3/h: ", "200")
        elec = input(f"Données électriques du compresseur {index} : ")
        raccordementAC = input(f"Raccordement du compresseur {index} (Exemple : 2\" ou DN65): ")
        dimensions = input(f"Dimensions - Poids du compresseur {index} : ")
        return cls(nom, modele, options, debit, elec, raccordementAC, dimensions)

    def to_dxf_attribs(self):
        return {
            'Nom': self.nom,
            'Mod': self.modele,
            'Opt': self.options,
            'Débit': f"{self.debit}m3/h",
            'Elec': self.elec,
            'Racc': self.raccordementAC,
            'Dim': self.dimensions,
        }

    def import_db(self, id_compresseur: int):
        """
        Importe les données d'un compresseur depuis la base de données en utilisant son ID.
        :param id_compresseur: ID du compresseur à importer.
        :return: True si l'importation réussit, False sinon.
        """
        if id_compresseur is None:
            logger.error("Aucun ID de compresseur fourni pour la recherche.")
            return False

        try:
            comp = get_comp_id(id_compresseur)
            if not comp:
                logger.error(f"Aucun compresseur trouvé avec l'ID {id_compresseur}.")
                return False
            
            logger.info(f"Compresseur récupéré depuis la BDD : {comp}")
            self.modele = comp["Nom"]
            self.options = "Variable" if comp["Variable"] else ""
            self.debit = comp["Deb_Nom_m3h"]
            self.elec = f"{comp['Puis_Nom_kW']}kW - {comp['Imax_Amp']}A"
            
            caisse = get_caisse_info(comp["Caisse_id"])
            if not caisse:
                logger.error(f"Aucune caisse trouvée avec l'ID {comp["Caisse_id"]}.")
                return False
            logger.info(f"Caisse récupérée depuis la BDD : {caisse}")
            self.raccordementAC = f"{get_Raccordement(caisse["Racc_AC_id"])} AC - {get_Raccordement(caisse["Racc_AC_id"])} Recup - {get_Raccordement(caisse["Racc_Cond_Id"])} Cond."
            self.dimensions = f"{caisse["Largeur_mm"]}x{caisse["Longueur_mm"]}h{caisse["Hauteur_mm"]}mm - {comp['Poids']}kgs"
            return self
        
        except Exception as e:
            logger.error(f"Erreur lors de l'importation du compresseur : {e}")
            return False

# Test de la fonction import_db
comp_test = Compresseur()
#print(comp_test.nom)
#comp_test.import_db(1)
#print(comp_test)

class Cuve:
    
    def __init__(self, nom=None, id_cuve=None, code_divalto=None, marque=None, orientation=None, volume:int=None, pression_service=None,
                 matiere=None, diam=None, hauteur=None, poids=None, racc=None, nb_racc=None,
                 racc_sup=None, racc_drain=None, visite=None, datemaj=None):
        self.nom = nom
        self.id_cuve = id_cuve
        self.code_divalto = code_divalto
        self.marque = marque
        self.orientation = orientation
        self.volume = volume
        self.pression_service = pression_service
        self.matiere = matiere
        self.diam = diam
        self.hauteur = hauteur
        self.poids = poids
        self.racc = racc
        self.nb_racc = nb_racc
        self.racc_sup = racc_sup
        self.racc_drain = racc_drain
        self.visite = visite
        self.datemaj = datemaj

    def __str__(self):
        return f"Cuve {self.nom} :\n {self.marque} - {self.orientation} \n {self.code_divalto} \n {self.volume}L - {self.pression_service}bar \n {self.matiere}"
    
    def __repr__(self):
        return f"Cuve(nom:{self.nom}, id:{self.id_cuve}, divalto:{self.code_divalto} marque:{self.marque}, orientation:{self.orientation}, volume:{self.volume}L, PS:{self.pression_service}bar, matière:{self.matiere}, d{self.diam}h{self.hauteur}, {self.poids}kg, raccords:{self.nb_racc}x{self.racc}, supérieur:{self.racc_sup}, purge:{self.racc_drain}, visite:{self.visite}, datemaj:{self.datemaj})"

    def est_verticale(self):
        """
        Retourne True si la cuve est verticale, False sinon.
        """
        return self.orientation.lower() == "verticale"
    
    def to_dxf_attribs(self):
        """
        Retourne un dictionnaire des attributs pour l'insertion dans le DXF.
        """
        return {
            'Mod': f"{self.volume}L - {self.pression_service}bar",
            'Mat': self.matiere,
            'Racc': f"{self.nb_racc} x {self.racc}",
            'Dim': f"D {self.diam} h {self.hauteur} - {self.poids}kg",
            'Autre': ""
        }
    
    def saisie_manuelle(cls, index: int):
        saisie = Saisie()
        print(f"\n--- Saisie de la Cuve {index} ---")
        nom_s = saisie.Defaut("Nom de la cuve", f"Cuve{index}")
        volume_s = saisie.Nb(f"Volume  de la cuve {index} : (en L)", 900)
        pression_service_s = saisie.Nb(f"Pression de service de la cuve {index} : (en bar) ", 11)
        matiere_s = saisie.Defaut(f"Matière de la cuve {index} : ", "Galva")
        racc_s = saisie.Defaut(f"Raccordement de la cuve {index} (Exemple : 2"" ou DN65): ", "2\"")
        nb_racc_s = saisie.Nb(f"Nombre de entrée/sortie de la cuve {index} :", 4)
        diam_s = input(f"Diamètre de la cuve {index} : ")
        hauteur_s = input(f"Hauteur de la cuve {index} : ")
        poids_s = input(f"Hauteur de la cuve {index} : ")
        return cls(nom=nom_s, volume=volume_s, pression_service=pression_service_s, matiere=matiere_s, racc=racc_s, diam=diam_s, hauteur=hauteur_s, poids=poids_s, nb_racc=nb_racc_s)

    def import_db(self, id_cuve: int):
        saisie = Saisie()
        if id_cuve is None:
            print("Aucun ID de cuve fourni pour la recherche.")
            logger.info("Aucun ID de cuve fourni pour la recherche.")
            return False
        try:
            data = get_cuve_id(id_cuve)
            if not data:
                logger.info(f"Aucune cuve trouvée avec l'ID {self.id_cuve}.")
                return False
            logger.info(f"Cuve récupérée depuis la BDD : {data}")
            print(data[0][0])
            self.nom = saisie.Defaut(question="Nom de la cuve", defaut="Cuve")
            self.id_cuve = data[0][0]
            self.code_divalto = data[0][1]
            self.marque = data[0][2]
            self.orientation = data[0][3]
            self.volume = data[0][4]
            self.pression_service = data[0][5]
            self.matiere = data[0][6]
            self.diam =  data[0][7]
            self.hauteur = data[0][8]
            self.poids = data[0][9]
            self.racc = data[0][10]
            self.nb_racc = data[0][11]
            self.racc_sup = data[0][12]
            self.racc_drain = data[0][13]
            self.visite = data[0][14]
            self.datemaj = data[0][15]
        except Exception as e:
            print(f"Erreur lors de l'importation de la cuve : {e}")
        return True
    
class Filtre:
    
    def __init__(self, id=None, Modele=None, Marque=None, Débit_Nom_m3h:int=None, Qualite=None, Debit_Max_m3h:int=None, id_Racc:int=None, id_Racc_Purge:int=None, PN_bar:int=None, Poids_kg:int=None):
        self.id = id
        self.Modele = Modele
        self.Marque = Marque
        self.Débit_Nom_m3h = Débit_Nom_m3h
        self.Qualite = Qualite
        self.Debit_Max_m3h = Debit_Max_m3h
        self.id_Racc = id_Racc
        self.id_Racc_Purge = id_Racc_Purge
        self.PN_bar = PN_bar
        self.Poids_kg = Poids_kg

    def saisie_manuelle(self, index: int):
        saisie = Saisie()
        print(f"\n--- Saisie du filtre {index} ---")
        self.id = "Manuel"
        self.Modele = saisie.Defaut(f"Modèle du filtre {index} : ", "Filtre")
        self.Marque = saisie.Defaut(f"Marque du filtre {index} : ", "Marque")
        self.Débit_Nom_m3h = saisie.Nb(f"Débit nominal du filtre {index} (en m3/h) : ", 200)
        self.Debit_Max_m3h = self.Débit_Nom_m3h
        self.Qualite = saisie.Defaut(f"Qualité du filtre {index} : ", "Micronique")
        self.id_Racc = saisie.Nb(f"Raccordement du filtre {index} (en mm) : ", "2\"")
        self.id_Racc_Purge = None
        self.PN_bar = saisie.Nb(f"Pression nominale du filtre {index} (en bar) : ", 16)
        self.Poids_kg = None

    def __str__(self):
        return f"Filtre {self.Marque} {self.Modele} \n {self.Débit_Nom_m3h}m3/h ({self.Debit_Max_m3h} max) PN{self.PN_bar} \n {self.Qualite} - {self.Poids_kg}kg \n Racc {self.id_Racc} - Purge {self.id_Racc_Purge}"
    
    def __repr__(self):
        return f"Filtre {self.Marque} {self.Modele} \n {self.Débit_Nom_m3h}m3/h ({self.Debit_Max_m3h} max) PN{self.PN_bar} \n {self.Qualite} - {self.Poids_kg}kg \n Racc {self.id_Racc} - Purge {self.id_Racc_Purge}"

    def to_dxf_attribs(self):
        return {
            'Modele': f"{self.Modele} {self.Marque} {self.Débit_Nom_m3h}m3/h",
            'Qualite': f"{self.Qualite}",
            'Racc': f"Racc {self.id_Racc} - Purge {self.id_Racc_Purge}",
            'Purge': f"PN{self.id_Racc_Purge}",
            'Autre': ""
        }
    
    def import_db(self, id_filtre: int):
        if id_filtre is None:
            print("Aucun ID de filtre fourni pour la recherche.")
            return False
        data = get_filtre_id(id_filtre)
        if not data:
            print(f"Aucun filtre trouvé avec l'ID {id_filtre}.")
            return False
        print(f"Filtre récupéré depuis la BDD : {data}")
        self.id = data[0][0]
        self.Modele = data[0][1]
        self.Marque = data[0][2]
        self.Débit_Nom_m3h = data[0][3]
        self.Qualite = data[0][4]
        self.Debit_Max_m3h = data[0][5]
        self.id_Racc = data[0][6]
        self.id_Racc_Purge = data[0][7]
        self.PN_bar = data[0][8]
        self.Poids_kg = data[0][9]
        return True
