import math
from classes import Projet, Compresseur, Cuve, Filtre
from ezdxf.addons.drawing import matplotlib
import ezdxf
from saisie import Saisie
from pick import pick
from blocs import define_blocs
from BDD import get_caisse_info, get_comp_by_marque, get_DN, get_filtres_by_marque_qualite, get_Raccordement
from AC import Calcul_Diam_Int
from log import logger
from Dessin import Ajouter_Compresseur
from declaration import *


# Définition de variable #
doc = ezdxf.new(setup=True)
msp = doc.modelspace()
define_blocs(doc)

projet = Projet()

saisie = Saisie()
cuve = Cuve()

###########################################################

# Debut du questionnaire #
logger.info("Début du script")
print("#######################################")
print("           Début du script")
print("#######################################")

projet = Projet()
projet.saisie_manuelle()

print("###    Saisissez les informations du(des) compresseur(s)   ###")
NbComp = saisie.Entier("Nombre de compresseur", 1)

# Proposer une machine connue
logger.info(f"Nombre de compresseur : {NbComp}")
for c in range(NbComp):
    comp = Compresseur()

    comp_id = get_choix_compresseur()

    if comp_id == -1: # Si la saisie manuelle a été choisie
        comp = Compresseur.saisie(c+1)
    else: # On importe le compresseur choisi depuis la BDD
        comp = comp.import_db(comp_id)
        comp.nom = saisie.Defaut("Nom du compresseur", f"C{c+1}")
        
    # Ajout à la liste des compresseurs
    logger.info(f"Compresseur ajouté : {comp}")
    projet.Liste_compresseurs.append(comp)

    # Ajout au DXF dans le calque compresseurs
    Ajouter_Compresseur(msp, comp, Plac_Comp[0], Plac_Comp[1])
    Plac_Comp = (Plac_Comp[0] + Plac_Comp_Inc_X, Plac_Comp[1] + Plac_Comp_Inc_Y)

logger.info("###    Fin de saisie des informations compresseurs   ###")

# Calcul des débits / diamètres
logger.info(f"Débit total : {projet.Debit_total()} m³/h")
logger.info(f"Débit secouru : {projet.Debit_secouru()} m³/h")


if projet.P_Rel_Bar > 11:
   logger.warning(f"Attention, la pression de service ({projet.P_Rel_Bar}bar) du client ne peux pas être traitée en automatique, vérification indispensable avec le BE")
   print(f"######################################################################################################################################")
   print(f"Attention, la pression de service ({projet.P_Rel_Bar}bar) du client ne peux pas être traitée en automatique, vérification indispensable avec le BE")
   print(f"######################################################################################################################################")


logger.info(f"          -> Diamètre intérieur de tuyauterie nécessaire : {projet.Dint_Centrale():.2f}mm")
logger.info(f"          -> DN de la tuyauterie nécessaire : {projet.DN_Centrale()}")


# Proposition des ouvrages
TypeOuvrage = "NPC"
for comp in projet.Liste_compresseurs:
  ouv = get_choix_Ouvrage("Centrale AC", TypeOuvrage, projet.DN_Centrale(), comp.raccordementAC)
  projet.Liste_ouvrages.append(ouv)
  TypeOuvrage = "RAC"

# Nourrice
Nourrice = msp.add_lwpolyline([(65,5),(65,Plac_Comp[1]-35)])

if saisie.Bool("Faut-il ajouter une vanne en fin de ligne pour un compresseur de secours", "Oui"):
  msp.add_lwpolyline([(65,Plac_Comp[1]-35),(65,Plac_Comp[1]-30)], dxfattribs={'layer': 'VanneNourrice'})
  msp.add_blockref(name="Bloc Vanne NF", insert=(65,Plac_Comp[1]-30),dxfattribs={'layer': 'VanneNourrice', 'rotation': 90 })


#Sauvegarde de l'image avant modification
matplotlib.qsave(doc.modelspace(), FICHIER_PNG)

Pro_Accro = (65,5)
#msp.add_circle(center=Pro_Accro,radius=1,dxfattribs={'color': 1})

choix = [1,1]
while choix[1] != 0 :
  choix = pick(Choix_Ajout_Element, Titre_Ajout_Element)
  logger.info(f"Choix fait :{Choix_Ajout_Element[choix[1]]}")

  #Sauvegarde de l'image avant modification
  matplotlib.qsave(doc.modelspace(), FICHIER_PNG)

  if choix[1] == 2:  # Ajouter une cuve

    # Récupération des infos de la cuve
    logger.info("Ajout d'une cuve")
    cuve_choisie = pick(Choix_Cuve, get_titre_choix_marque("Cuve"))
    logger.info(f"Cuve choisie est : Ligne {cuve_choisie[1]-1} : {cuve_choisie[0]}")
    logger.info(f"Cuve choisie à pour id : {Res_Cuve[cuve_choisie[1]-1][6]}")
    cuve.import_db(Res_Cuve[cuve_choisie[1]-1][6])

    # Traitement de la cuve
    projet.Liste_cuves.append(cuve)
    logger.info(f"Cuve ajoutée : {cuve}")
    if saisie.Defaut("Voulez-vous ajouter le raccordement vous raccoder à la cuve en entrée ?", "Oui"):
      ouv = get_choix_Ouvrage("Centrale AC","RESC", DN_Centrale, cuve.racc)
      projet.Liste_ouvrages.append(ouv)
    if saisie.Defaut("Voulez-vous ajouter le raccordement vous raccoder à la cuve en sortie ?", "Oui"):
      ouv = get_choix_Ouvrage("Centrale AC","RESC", DN_Centrale, cuve.racc)
      projet.Liste_ouvrages.append(ouv)
    if saisie.Defaut("Voulez-vous ajouter la préparation de la cuve", "Oui"):
      ouv = get_choix_Ouvrage("Centrale AC","EQT", cuve.volume, cuve.racc)
      projet.Liste_ouvrages.append(ouv)
    
    # Ajout de la cuve au DXF
    Element = msp.add_lwpolyline([Pro_Accro,(Pro_Accro[0]+5,Pro_Accro[1])], dxfattribs={'layer': 'Temp'})
    Element = msp.add_blockref(name="Bloc Cuve", insert=(Pro_Accro), dxfattribs={'layer': 'Temp'})
    Element.add_auto_attribs(cuve.to_dxf_attribs())
    if saisie.Bool("Faut-il un by-pass sur la cuve humide", "Oui"):
      BP_CH = msp.add_blockref(name="By-Pass Cuve", insert=(Pro_Accro), dxfattribs={'layer': 'Temp'})
    Pro_Accro = (Pro_Accro[0]+60,Pro_Accro[1]+35)
    msp.add_circle(center=Pro_Accro,radius=1)

    # Mise à jour du calque du dernier élément
    Calque_Dernier_Element = "Cuve"
    matplotlib.qsave(doc.modelspace(), FICHIER_PNG)
    

  elif choix[1] == 3:  # Ajouter un filtre réseau
    filtre = Filtre()
    logger.info("Ajout d'un filtre réseau")
    marque_choisie = pick(get_marques_of("Filtre"), get_titre_choix_marque("Filtre"))
    logger.info(f"Marque choisie est : Ligne {marque_choisie[1]} : {marque_choisie[0]}")

    if marque_choisie[1] == 0:
      filtre = filtre.saisie_manuelle(len(projet.Liste_filtres)+1)
    
    else:
      qualite_choisie = pick(ChoixQualite_Filtre, TitreQualite_Filtre)
      logger.info(f"Qualité choisie est : Ligne {qualite_choisie[1]} : {qualite_choisie[0]}")
      choix_filtre = get_filtres_by_marque_qualite(marque_choisie[0], qualite_choisie[0], projet.Debit_total(), projet.P_Rel_Bar)
      filtre_choisi = pick(choix_filtre, Titre_Filtre)
      filtre = filtre.import_db(choix_filtre[filtre_choisi[1]][0])
      logger.info(f"Le filtre choisi est : Ligne {filtre_choisi[1]} : {filtre_choisi[0]}")

    # Traitement du filtre
    ouv = get_choix_Ouvrage("Centrale AC","RAS", DN_Centrale, get_Raccordement(filtre.id_Racc)["DN"])
    projet.Liste_ouvrages.append(ouv)
    projet.Liste_filtres.append(filtre)


    # Ajout de l'élément au DXF
    Element = msp.add_blockref(name="Bloc Filtre", insert=(Pro_Accro), dxfattribs={'layer': 'Temp'})
    Pro_Accro = (Pro_Accro[0]+20,Pro_Accro[1]+0)
    msp.add_circle(center=Pro_Accro,radius=1)
    
    Calque_Dernier_Element = "Traitement"
    matplotlib.qsave(doc.modelspace(), FICHIER_PNG)

  elif choix[1] == 6:  # Supprimer le dernier élément ajouté
    logger.info(f"Suppression du dernier élément ajouté : {Calque_Dernier_Element}")
    if Calque_Dernier_Element == "Cuve":
      projet.Liste_cuves.pop()
      if BP_CH:
        BP_CH.destroy()
      Element.destroy()
      Pro_Accro = (Pro_Accro[0]-60,Pro_Accro[1]-35)
      msp.add_circle(center=Pro_Accro,radius=1)
      matplotlib.qsave(doc.modelspace(), FICHIER_PNG)

    elif Calque_Dernier_Element == "Traitement":
      projet.Liste_filtres.pop()
      Element.destroy()
      Pro_Accro = (Pro_Accro[0]-20,Pro_Accro[1]-0)
      msp.add_circle(center=Pro_Accro,radius=1)
      matplotlib.qsave(doc.modelspace(), FICHIER_PNG)

    else:
      print("Aucun élément à supprimer")
      logger.info("Aucun élément à supprimer")
    




# Enregistrer l'image et le DXF

matplotlib.qsave(doc.modelspace(), FICHIER_PNG)
#doc.saveas(Fichier)

print("###    Enregistrement du fichier DXF   ###")
logger.info("###    Enregistrement du fichier DXF   ###")

logger.info("###   Affichage des résultats   ###")

print("###   Affichage des résultats   ### \n \n")


print("###   Informations sur la centrale   ###\n")
print(f"Débit total productible                 : {projet.Debit_total():.1f} m³/h")
print(f"Débit secouru                           : {projet.Debit_secouru():.1f} m³/h")
print(f"Diamètre intérieur tuyauterie           : {projet.Dint_Centrale():.2f} mm")
print(f"Diamètre nominal (DN)                   : {projet.DN_Centrale()}")
print(f"Pression de service                     : {projet.P_Rel_Bar} bar")
print(f"Delta P autorisé sur la centrale        : {projet.Delta_P} bar")
print(f"Longueur de tuyauterie centrale estimée : {Lg_Centrale} m")


print("###   Liste des compresseurs   ### \n")
for comp in projet.Liste_compresseurs:
  print(comp)
print()

print("###   Liste des cuves   ### \n")
for cuve in projet.Liste_cuves:
  print(cuve)
print()

print("###   Liste des filtres   ### \n")
for filtre in projet.Liste_filtres:
  print(filtre)
print()

print("###   Liste des ouvrages   ### \n")
for ouv in projet.Liste_ouvrages:
  if ouv is not None:
    print(f" - {ouv}")
  elif ouv is None:
    print("Attention - Aucun ouvrage trouvé, vérifier dans le BE")
print()

logger.info("Fin du script")
print("###    Fin du script   ###")