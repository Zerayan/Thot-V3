import sqlite3
from typing import List, Tuple, Optional
from log import logger

DB_PATH = "./Machines.db"

def get_connection() -> Optional[sqlite3.Connection]:
    try:
        return sqlite3.connect(DB_PATH)
    except sqlite3.Error as e:
        logger.error(f"Erreur de connexion à la base de données : {e}")
        return None

def get_marques_comp() -> List[Tuple]:
    """
    Récupère toutes les marques de compresseurs disponibles dans la base de données. 
    Retourne une liste de tuples contenant les informations des marques.
    id = ID de la marque
    Nom = Nom de la marque
    """
    try:
        with sqlite3.connect(DB_PATH) as conn:
            if conn is None:
                return []
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM Marque_Comp")
            result = cursor.fetchall()
            logger.info(f"{len(result)} marques récupérées.")
            return result
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des marques : {e}")
        return []

def get_comp_by_marque(marque_id: int) -> List[Tuple]:
    """
    Récupère toutes les machines associées à une marque de compresseur donnée.
    marque_id = ID de la marque de compresseur
    Retourne une liste de tuples contenant les informations des machines.
    
    """
    try:
        with get_connection() as conn:
            if conn is None:
                logger.error("Connexion à la base de données échouée.")
                return []
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM Compresseur WHERE Marque_Id=?", (marque_id,))
            result = cursor.fetchall()
            logger.info(f"{len(result)} machines récupérées pour la marque id {marque_id}.")
            return result
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des machines de la marque id {marque_id}: {e}")
        return []

def get_caisse_info(caisse_id: int) -> List[Tuple]:
    try:
        with get_connection() as conn:
            if conn is None:
                return []
            cursor = conn.cursor()
            cursor.execute("""
                SELECT Caisse_Comp.Nom, Caisse_Comp.Longeur, Caisse_Comp.Largeur, Caisse_Comp.Hauteur, Taille_Racc.Raccordement
                FROM Caisse_Comp
                INNER JOIN Taille_Racc ON Caisse_Comp.Id_Racc_AC = Taille_Racc.id
                WHERE Caisse_Comp.id = ?
            """, (caisse_id,))
            return cursor.fetchall()
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des infos de la caisse id {caisse_id}: {e}")
        return []

def get_DN(Dint_mm: float) -> Optional[Tuple]:
    try:
        with get_connection() as conn:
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

def get_Ouvrage(Fonction: str, DN_Princ: str, DN_Sec: str) -> Optional[Tuple]:
    """
    Récupère un ouvrage en fonction de sa fonction, du DN principal et du DN secondaire.
    Fonction = Fonction de l'ouvrage (ex: "NPC", "RAC", "VANNE", etc.)
    DN_Princ = DN principal (ex: "DN65", "DN80", etc.)
    DN_Sec = DN secondaire (ex: "2"", "DN80s", etc.)
    Retourne un tuple avec les informations de l'ouvrage ou None si non trouvé.
    """
    try:
        with get_connection() as conn:
            if conn is None:
                return None
            cursor = conn.cursor()
            cursor.execute("""
                SELECT Code FROM Ouvrage_Centrale
                WHERE Fonction = ?
                AND DN_Princ = ?
                AND DN_Sec = ?
            """, (Fonction, DN_Princ, DN_Sec,))
            result = cursor.fetchone()
            if result is None:
                logger.info(f"Aucun ouvrage trouvé pour Fonction={Fonction}, DN_Princ={DN_Princ}, DN_Sec={DN_Sec}")
                return (f"Ouvrage manquant : Fonction={Fonction} - DN_Prin={DN_Princ} - DN_Sec={DN_Sec}. Merci de consulter le BE.")
            logger.info(f"Ouvrage récupéré pour Fonction={Fonction}, DN_Princ={DN_Princ}, DN_Sec={DN_Sec} : {result}")
            return result
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des l'ouvrage avec les infos suivante {Fonction}, {DN_Princ}, {DN_Sec} : {e}")
        return (f"Erreur lors de la récupération des l'ouvrage avec les infos suivante {Fonction}, {DN_Princ}, {DN_Sec} : {e}")

def get_all_Cuves():
    try:
        with get_connection() as conn:
            if conn is None:
                return []
            cursor = conn.cursor()
            cursor.execute("SELECT id_Marque, Orientation, Matière, Volume_L, Ps_bar, Id_Racc, id_Cuve FROM Cuve")
            result = cursor.fetchall()
            logger.info(f"{len(result)} cuves récupérées.")

            return result
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des cuves : {e}")
        return []

def get_cuve_id(cuve_id: int) -> Optional[Tuple]:
    try:
        with get_connection() as conn:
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
        with get_connection() as conn:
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
    
def get_marques_cuve(marque: str) -> Optional[Tuple]:
    try:
        with get_connection() as conn:
            if conn is None:
                return []
            cursor = conn.cursor()
            cursor.execute("""
                SELECT *
                FROM Cuve
                WHERE Marque = ?
            """, (marque,))
            return cursor.fetchall()
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des infos de la cuve marque {marque}: {e}")
        return []

def get_marques_filtre() -> List[Tuple]:
    try:
        with get_connection() as conn:
            if conn is None:
                return []
            cursor = conn.cursor()
            cursor.execute("SELECT Marque FROM Filtre GROUP BY Marque")
            result = cursor.fetchall()
            logger.info(f"{len(result)} marques de filtres récupérées.")
            return result
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des marques de filtres : {e}")
        return []

def get_filtres_by_marque_qualite(marque: str, qualite: str, debit: int, pression: float) -> List[Tuple]:
    try:
        with get_connection() as conn:
            if conn is None:
                return []
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_Filtre, Code_Divalto, Modèle, Deb_Nom_m3h, id_Racc
                FROM Filtre
                WHERE Deb_Nom_m3h > ? *(SELECT Facteur FROM Facteur_Filtre WHERE Famille = (SELECT Famille FROM Marque_Filtre WHERE Nom = ?) AND Pression = ?) AND Qualité = ?
                LIMIT 3;
            """, (debit, marque, pression, qualite))
            result = cursor.fetchall()
            logger.info(f"{len(result)} filtres récupérés pour la marque {marque} et la qualité {qualite} avec un débit {debit}.")
            return result
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des filtres pour la marque {marque} et la qualité {qualite}: {e}")
        return []

def get_filtre_id(filtre_id: int) -> Optional[Tuple]:
    try:
        with get_connection() as conn:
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

""" A voir si besoin plus tard et comment ca marche
def dict_factory(cursor, row):
    fields = [column[0] for column in cursor.description]
    return {key: value for key, value in zip(fields, row)}
"""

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
        with get_connection() as conn:
            if conn is None:
                return []
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT *
                FROM Taille_Racc
                WHERE id = ?
            """, (id_racc,))
            return cursor.fetchone()
    except sqlite3.Error as e:
        logger.error(f"Erreur lors de la récupération des infos du raccordement id {id_racc}: {e}")
        return []


def get_comp_st(marque_ids, Deb_Min, Deb_Max, Puis_Min, Puis_Max) -> List[Tuple]:
    """
    Récupère toutes les machines associées à la recherche.
    marque_id = ID de la marque de compresseur
    Retourne une liste de tuples contenant les informations des machines.
    
    """
    try:
        with get_connection() as conn:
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



#print(get_comp_st('1,2', 0, 2000, 0, 1000))
#print(get_filtres_by_marque_qualite("Airflux", "Micronique", 480, 8))


#Utilisation de get_Raccordement :
#racc = get_Raccordement(3)
#for x in racc.keys():
#  print(f"{x} : {racc[x]}")
#print(racc["DN"])
