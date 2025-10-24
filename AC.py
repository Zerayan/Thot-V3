import math
from log import logger

def Calcul_Diam_Int(Debit_m3h: float, LgTuy_m: int, DeltaP_b: float, PabsMax_b: float):
    """
    Paramètres :
    - Debit_m3h : débit en m³/h
    - LgTuy_m : Longueur de tuyauterie en mètre
    - DeltaP_b : perte de pression tolérée en bar
    - PabsMax_b : pression maximale absolue

    Retour :
    - Résultat final (diamètre intérieur en mm)
    """
    logger.debug(f"Lancement du calcul de diamiètre intérieur avec les paramètres suivants : {Debit_m3h}m3/h, {LgTuy_m}m, {DeltaP_b}b, {PabsMax_b}babs")
    numerateur = 1.6 * 1000 * ((Debit_m3h / 3600) ** 1.85) * LgTuy_m
    denominateur = (10 ** 10) * DeltaP_b * PabsMax_b
    resultat = ((numerateur / denominateur) ** (1/5)) * 1000
    logger.debug(f"Résultat : {resultat}mm")
    return resultat

def Calcul_Vit_Air(Debit_m3h: float, Prel_b: float, Diam_Int_mm: float):
    """
    Paramètres :
    - Debit_m3h : débit en m³/h
    - Diam_Int_mm : Diamètre intérieur de tuyauterie en mm
    - Prel_b : pression relative en bar

    Retour :
    - Résultat final (vitesse d'air en m/s)
    """
    resultat = (Debit_m3h/Prel_b)/((Diam_Int_mm **2)/4*math.pi/100)
    return resultat
