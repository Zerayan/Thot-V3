import math
from classes import Projet, Compresseur, Cuve, Filtre
from ezdxf.addons.drawing import matplotlib
import ezdxf
from log import logger
from declaration import *


def update_preview(doc):
  """Met à jour la prévisualisation du dessin PNG."""
  logger.info("Mise à jour de la prévisualisation...")
  matplotlib.qsave(doc.modelspace(), FICHIER_PNG)
  logger.info("Prévisualisation mise à jour.")
  return FICHIER_PNG

def Ajouter_Compresseur(msp ,comp: Compresseur, X: int, Y:int):
    """
    Ajoute un compresseur au dessin aux coordonnées (X, Y).
    """
    logger.info(f"Ajout du compresseur {comp.nom} au dessin aux coordonnées ({X}, {Y})")
    
    msp.add_blockref(name="Bloc Compresseur", insert=(X, Y), dxfattribs={'layer': 'Compresseurs'}).add_auto_attribs(comp.to_dxf_attribs())
    msp.add_blockref(name="Bloc Vanne", insert=(X+55, Y+5), dxfattribs={'layer': 'Compresseurs'})
    msp.add_lwpolyline([(X+60, Y+5), (X+65, Y+5)], dxfattribs={'layer': 'Compresseurs'})
    
    logger.info(f"Compresseur {comp.nom} ajouté au dessin aux coordonnées ({X}, {Y})")
