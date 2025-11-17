import sqlite3
from typing import List, Tuple, Optional
from log import logger

MAC_PATH = "./Machines.db"
OUV_PATH = "./Ouvrages.db"

def dict_factory(cursor, row):
    fields = [column[0] for column in cursor.description]
    return {key: value for key, value in zip(fields, row)}



def get_connection(FILE: str) -> Optional[sqlite3.Connection]:
    """
    Crée et retourne une connexion à la base de données SQLite.
    Retourne None en cas d'échec de connexion.
    """
    try:
        # Etablir la connection
        conn = sqlite3.connect(FILE)
        
        # Enable foreign key constraints (important for SQLite)
        conn.execute("PRAGMA foreign_keys = ON;")
        
        # Log successful connection
        logger.debug(f"Connexion réussie à la base de données : {FILE}")
        return conn
    except sqlite3.Error as e:
        # Log the error and return None
        logger.error(f"Erreur de connexion à la base de données : {e}")
        return None


def get_comp_by_marque(marque_id: int) -> List[dict]:
    """
    Récupère toutes les machines associées à une marque de compresseur donnée.
    marque_id = ID de la marque de compresseur
    Retourne une liste de dict contenant les informations des machines.
    """
    try:
        with get_connection(MAC_PATH) as conn:
            if conn is None:
                logger.error("Connexion à la base de données échouée.")
                return []
            conn.row_factory = dict_factory
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM Compresseur WHERE Marque_Id=?", (marque_id,))
            result = cursor.fetchall()
            logger.info(f"{len(result)} machines récupérées pour la marque id {marque_id}.")
            return result
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des machines de la marque id {marque_id}: {e}")
        return []

def get_caisse_info(caisse_id: int) -> Optional[dict]:
    try:
        with get_connection(MAC_PATH) as conn:
            if conn is None:
                return []
            conn.row_factory = dict_factory
            cursor = conn.cursor()
            cursor.execute(f"""
                SELECT *
                FROM Caisse_Comp
                WHERE Caisse_Comp.id = {caisse_id}
            """)
            return cursor.fetchall()[0]
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des infos de la caisse id {caisse_id}: {e}")
        return []

# Test pour la fonction get_caisse_info
#print(get_caisse_info(4))

def get_DN(Dint_mm: float) -> Optional[Tuple]:
    try:
        with get_connection(MAC_PATH) as conn:
            if conn is None:
                return None
            cursor = conn.cursor()
            cursor.execute("""
                SELECT DN, D_Int_mm FROM Taille_Racc
                WHERE D_Int_mm > ?
                ORDER BY D_Int_mm
            """, (Dint_mm,))
            result = cursor.fetchone()
            logger.info(f"DN récupéré pour Dint_mm > {Dint_mm} : {result}")
            return result
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération du DN avec le diamètre {Dint_mm}mm : {e}")
        return None

def get_DN_id(id: int) -> Optional[dict]:
        try:
            with get_connection(MAC_PATH) as conn:
                if conn is None:
                    return None
            conn.row_factory = dict_factory
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * 
                FROM Taille_Racc
                WHERE id = ?
            """, (id,))
            result = cursor.fetchone()
            logger.info(f"DN récupéré pour id {id} : {result}")
            return result
        except sqlite3.Error as e:
            logger.error(f"Erreur lors de la récupération du DN avec l'id {id}mm : {e}")
            return None

#Test de get_DN_id
#print(get_DN_id(3)["Raccordement"])

def get_Ouvrages(Réseau:str, Fonction: str, DN_Princ: str, DN_Sec: str) -> Optional[dict]:
    """
    Récupère un ouvrage en fonction de sa fonction, du DN principal et du DN secondaire.
    Fonction = Fonction de l'ouvrage (ex: "NPC", "RAC", "VANNE", etc.)
    DN_Princ = DN principal (ex: "DN65", "DN80", etc.)
    DN_Sec = DN secondaire (ex: "2"", "DN80s", etc.)
    Retourne un tuple avec les informations de l'ouvrage ou None si non trouvé.
    """
    try:
        with get_connection(OUV_PATH) as conn:
            if conn is None:
                return None
            cursor = conn.cursor()
            cursor.row_factory = dict_factory
            cursor.execute("""
                SELECT * FROM Generale
                WHERE Réseau = ?
                AND CodeFonction = ?
                AND DN_Principal = ?
                AND DN_Secondaire = ?
                GROUP BY PID
            """, (Réseau, Fonction, DN_Princ, DN_Sec,))
            result = cursor.fetchall()
            if result is None:
                logger.info(f"Aucun ouvrage trouvé pour Fonction={Fonction}, DN_Princ={DN_Princ}, DN_Sec={DN_Sec}")
                return (f"Ouvrage manquant : Réseau={Réseau} Fonction={Fonction} - DN_Prin={DN_Princ} - DN_Sec={DN_Sec}. Merci de consulter le BE.")
            logger.info(f"Ouvrage récupéré pour Réseau={Réseau} Fonction={Fonction}, DN_Princ={DN_Princ}, DN_Sec={DN_Sec} : {result}")
            return result
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des l'ouvrage avec les infos suivante {Réseau} {Fonction}, {DN_Princ}, {DN_Sec} : {e}")
        return None

#Test get_Ouvrages
#print(get_Ouvrages("Centrale AC", "NPC", "DN50 - Serti 54", "1\""))


def get_all_Cuves():
    try:
        with get_connection(MAC_PATH) as conn:
            if conn is None:
                return []
            cursor = conn.cursor()
            cursor.execute("SELECT Marque_id, Orientation, Matière, Volume_L, Ps_bar, Racc_AC_id, id_Cuve FROM Cuve")
            result = cursor.fetchall()
            logger.info(f"{len(result)} cuves récupérées.")

            return result
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des cuves : {e}")
        return []
# Test pour la fonction get_all_Cuves
#print(get_all_Cuves())


def get_cuve_id(cuve_id: int) -> Optional[Tuple]:
    try:
        with get_connection(MAC_PATH) as conn:
            if conn is None:
                return []
            cursor = conn.cursor()
            cursor.execute("""
                SELECT *
                FROM Cuve
                WHERE id_Cuve = ?
            """, (cuve_id,))
            return cursor.fetchall()
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des infos de la cuve id {cuve_id}: {e}")
        return []
    
def get_cuve_volume(volume: int) -> Optional[Tuple]:
    try:
        with get_connection(MAC_PATH) as conn:
            if conn is None:
                return []
            cursor = conn.cursor()
            cursor.execute("""
                SELECT *
                FROM Cuve
                WHERE Volume = ?
            """, (volume,))
            return cursor.fetchall()
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des infos de la cuve volume {volume}: {e}")
        return []
    

def get_filtres_by_marque_qualite(marque_id: int, qualite: str, debit: int, pression: float) -> List[Tuple]:
    try:
        with get_connection(MAC_PATH) as conn:
            if conn is None:
                return []
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_Filtre, Ref_AF, Modèle, Deb_Nom_m3h, Racc_AC_id
                FROM Filtre
                WHERE Deb_Nom_m3h > ? * (
                    SELECT Facteur 
                    FROM Filtre_Facteur 
                    WHERE Famille = (
                        SELECT Famille 
                        FROM Filtre 
                        WHERE Marque_id = ?
                    ) AND Pression = ?
                ) AND Qualité = ?
                LIMIT 3
            """, (debit, marque_id, pression, qualite))
            result = cursor.fetchall()
            logger.info(f"{len(result)} filtres récupérés pour la marque {marque_id}, qualité {qualite}, débit {debit}, et pression {pression}.")
            return result
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des filtres pour la marque {marque_id}, pression {pression}b, débit {debit}m3/h et la qualité {qualite}: {e}")
        return []

# Test pour la fonction get_filtres_by_marque_qualite
#print(get_filtres_by_marque_qualite(14, "Micronique", 110, 8))

def get_filtre_id(filtre_id: int) -> Optional[Tuple]:
    try:
        with get_connection(MAC_PATH) as conn:
            if conn is None:
                return []
            cursor = conn.cursor()
            cursor.execute("""
                SELECT *
                FROM Filtre
                WHERE id = ?
            """, (filtre_id,))
            return cursor.fetchall()
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des infos du filtre id {filtre_id}: {e}")
        return []


def get_Raccordement(id_racc: int) -> Optional[dict]:
    """ 
    Récupère les infos d'un raccordement par son ID sous forme de dictionnaire. 
    id_racc = ID du raccordement à rechercher
    Renvoie :
    id = ID
    CodeAirflux = Code Airflux
    Raccordement = Nom lisible
    Type = Type de raccordement (ex: "Vissé", "Bride", "Soudé")
    DN = Diamètre nominal (ex: "DN65", "DN80", etc.)
    D_Int_mm = Diamètre intérieur en mm (ex: 50)
    D_Ext_mm = Diamètre extérieur en mm (ex: 54)
    
    Info accessible via le dictionnaire retourné exemple : x["DN"]
    """
    try:
        with get_connection(MAC_PATH) as conn:
            if conn is None:
                return []
            conn.row_factory = dict_factory
            cursor = conn.cursor()
            cursor.execute("""
                SELECT *
                FROM Taille_Racc
                WHERE id = ?
            """, (id_racc,))
            return cursor.fetchone()["Raccordement"]
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des infos du raccordement id {id_racc}: {e}")
        return []

# Test pour la fonction get_Raccordement
#print(get_Raccordement(3))

def get_comp_st(marque_ids, Deb_Min, Deb_Max, Puis_Min, Puis_Max) -> List[Tuple]:
    """
    Récupère toutes les machines associées à la recherche.
    marque_id = ID de la marque de compresseur
    Retourne une liste de tuples contenant les informations des machines.
    
    """
    try:
        with get_connection(MAC_PATH) as conn:
            if conn is None:
                logger.error("Connexion à la base de données échouée.")
                return []
            cursor = conn.cursor()
            cursor.execute(f"""
                           SELECT * 
                           FROM Compresseur 
                           WHERE Marque_Id IN ({marque_ids})
                            AND Deb_Nom_m3h BETWEEN {Deb_Min} AND {Deb_Max}
                            AND Puis_Nom_kW BETWEEN {Puis_Min} AND {Puis_Max}
                           """)
            result = cursor.fetchall()
            logger.info(f"{len(result)} machines récupérées pour les ids = {marque_ids}.")
            return result
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des machines de la marque id {marque_ids}: {e}")
        return []

def get_marques_of(element: str) -> List[dict]:
    """
    Récupère toutes les marques d'un élément donné (Cuve, Filtre, etc.).
    element = "Compresseur", "Sécheur", "Cuve" ou "Filtre"
    Retourne une liste de tuples contenant les informations des marques.
    id = ID de la marque
    Nom = Nom de la marque
    """
    try:
        # Validate if the 'element' column exists in the 'Marque' table
        with sqlite3.connect(MAC_PATH) as conn:
            if conn is None:
                logger.error("Connexion à la base de données échouée.")
                return []
            cursor = conn.cursor()
            
            
            # Check if the 'element' column exists in the 'Marque' table
            cursor.execute("PRAGMA table_info('Marque')")
            columns = [row[1] for row in cursor.fetchall()]  # Get column names
            if element in columns:
                logger.debug(f"La colonne '{element}' existe dans la table 'Marque'.")
            else:
                logger.error(f"La colonne '{element}' n'existe pas dans la table 'Marque'.")
                return []

        # Fetch the marques for the given element
        with sqlite3.connect(MAC_PATH) as conn:
            conn.row_factory = dict_factory
            cursor = conn.cursor()
            cursor.execute(f"""
                SELECT id, Nom
                FROM Marque
                WHERE {element} = 1
            """)
            result = cursor.fetchall()
            logger.info(f"{len(result)} marques récupérées pour l'élément '{element}'.")
            return result

    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des marques pour l'élément '{element}' : {e}")
        return []   

# Test de la fonction get_marques_of
#print(get_marques_of("Filtre"))

def get_comp_id(id: int) -> Optional[dict]:
    """
    Récupère les infos d'un compresseur par son ID.
    id = ID du compresseur à rechercher
    Retourne un dict avec les informations du compresseur ou None si non trouvé.
    """
    try:
        with get_connection(MAC_PATH) as conn:
            if conn is None:
                return []
            conn.row_factory = dict_factory
            cursor = conn.cursor()
            cursor.execute(f"""
                SELECT *
                FROM Compresseur
                WHERE id = {id}
            """)
            return cursor.fetchall()[0]
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des infos du compresseur id {id}: {e}")
        return []
#Test pour la fonction get_comp_id
#print(get_comp_id(4))


#print(get_comp_id(4)["id"])

#print(get_comp_st('1,2', 0, 2000, 0, 1000))
#print(get_filtres_by_marque_qualite("Airflux", "Micronique", 480, 8))


#Utilisation de get_Raccordement :
#racc = get_Raccordement(3)
#for x in racc.keys():
#  print(f"{x} : {racc[x]}")
#print(racc["DN"])

