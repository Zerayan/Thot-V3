import math
from log import logger

def Calcul_Diam_Int(Debit_m3h: float, LgTuy_m: int, DeltaP_b: float, PabsMax_b: float) -> float:
    """
    Calcule le diamètre intérieur de la tuyauterie en fonction des paramètres donnés.

    Paramètres :
    - Debit_m3h : débit en m³/h (doit être un nombre positif)
    - LgTuy_m : Longueur de tuyauterie en mètres (doit être un entier positif)
    - DeltaP_b : Perte de pression tolérée en bar (doit être un nombre positif)
    - PabsMax_b : Pression maximale absolue en bar (doit être un nombre positif)

    Retour :
    - Diamètre intérieur en mm (float)

    Exceptions :
    - ValueError : Si un des paramètres est invalide (négatif ou nul)
    """
    try:
        # Valider les données d'entrée
        if Debit_m3h <= 0:
            raise ValueError("Le débit (Debit_m3h) doit être strictement positif.")
        if LgTuy_m <= 0:
            raise ValueError("La longueur de tuyauterie (LgTuy_m) doit être strictement positive.")
        if DeltaP_b <= 0:
            raise ValueError("La perte de pression (DeltaP_b) doit être strictement positive.")
        if PabsMax_b <= 0:
            raise ValueError("La pression absolue maximale (PabsMax_b) doit être strictement positive.")

        # Calcul
        numerateur = 1.6 * 1000 * ((Debit_m3h / 3600) ** 1.85) * LgTuy_m
        denominateur = (10 ** 10) * DeltaP_b * PabsMax_b
        resultat = ((numerateur / denominateur) ** (1 / 5)) * 1000

        # Log
        logger.debug(f"Calcul du diamètre intérieur avec les paramètres : "
                     f"Debit_m3h={Debit_m3h}, LgTuy_m={LgTuy_m}, DeltaP_b={DeltaP_b}, PabsMax_b={PabsMax_b}")
        logger.debug(f"Résultat du calcul du diamètre intérieur : {resultat:.2f} mm")
        return resultat

    # Gestion des exceptions
    except ValueError as e:
        logger.error(f"Erreur de validation des paramètres : {e}")
        raise

    except Exception as e:
        logger.error(f"Erreur inattendue lors du calcul du diamètre intérieur : {e}")
        raise

def Calcul_Vit_Air(Debit_m3h: float, Prel_b: float, Diam_Int_mm: float) -> float:
    """
    Calcule la vitesse de l'air dans une tuyauterie en fonction des paramètres donnés.

    Paramètres :
    - Debit_m3h : débit en m³/h (doit être un nombre positif)
    - Prel_b : pression relative en bar (doit être un nombre positif)
    - Diam_Int_mm : diamètre intérieur de la tuyauterie en mm (doit être un nombre positif)

    Retour :
    - Vitesse de l'air en m/s (float)

    Exceptions :
    - ValueError : Si un des paramètres est invalide (négatif ou nul)
    """
    try:
        # Valider les données d'entrée
        if Debit_m3h <= 0:
            raise ValueError("Le débit (Debit_m3h) doit être strictement positif.")
        if Prel_b <= 0:
            raise ValueError("La pression relative (Prel_b) doit être strictement positive.")
        if Diam_Int_mm <= 0:
            raise ValueError("Le diamètre intérieur (Diam_Int_mm) doit être strictement positif.")

        # Log des paramètres d'entrée
        logger.debug(f"Calcul de la vitesse de l'air avec les paramètres : "
                     f"Debit_m3h={Debit_m3h}, Prel_b={Prel_b}, Diam_Int_mm={Diam_Int_mm}")

        # Calcul
        Debit_m3s = Debit_m3h / 3600  # Convertir le débit de m³/h en m³/s
        Diam_Int_m = Diam_Int_mm / 1000  # Convertir le diamètre de mm en m
        Aire_m2 = (math.pi * (Diam_Int_m ** 2)) / 4  # Calcul de l'aire de la section en m²
        resultat = Debit_m3s / (Aire_m2 * Prel_b)  # Calcul de la vitesse en m/s

        # Log du résultat
        logger.debug(f"Résultat du calcul de la vitesse de l'air : {resultat:.2f} m/s")
        return resultat

    # Gestion des exceptions
    except ValueError as e:
        logger.error(f"Erreur de validation des paramètres : {e}")
        raise

    except Exception as e:
        logger.error(f"Erreur inattendue lors du calcul de la vitesse de l'air : {e}")
        raise
