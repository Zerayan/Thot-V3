import math
from classes import Projet, Compresseur, Cuve, Filtre
from ezdxf.addons.drawing import matplotlib
import ezdxf
from saisie import Saisie
from pick import pick
from blocs import define_blocs
from BDD import get_caisse_info, get_comp_by_marque, get_DN, get_Ouvrage, get_filtres_by_marque_qualite, get_Raccordement
from AC import Calcul_Diam_Int
from log import logger
from declaration import *


# Définition de variable #
doc = ezdxf.new(setup=True)
msp = doc.modelspace()
define_blocs(doc)

projet = Projet()

saisie = Saisie()
cuve = Cuve()
Deb_Comp = [] # liste des débits des compresseurs


#########################################################

def update_preview():
  """Met à jour la prévisualisation du dessin PNG."""
  logger.info("Mise à jour de la prévisualisation...")
  matplotlib.qsave(doc.modelspace(), FICHIER_PNG)
  logger.info("Prévisualisation mise à jour.")
  return FICHIER_PNG




###########################################################

# Debut du questionnaire #
logger.info("Début du script")

projet = Projet()
projet.saisie_manuelle()

print("###    Saisissez les informations du(des) compresseur(s)   ###")
NbComp = saisie.Entier("Nombre de compresseur", 1)




# Proposer une machine connue
logger.info(f"Nombre de compresseur : {NbComp}")
for c in range(NbComp):
    comp = Compresseur()

    while True:
        Mar_Choisie = pick(Choix_Marque, Titre_Marque)
        if Mar_Choisie[1] == 0:
            break

        Res_Mac = get_comp_by_marque(Mar_Choisie[1])
        Choix_Machine = ["Retour au choix de la Marque / Saisie Manuelle"] + [x[1] for x in Res_Mac]
        Mac_Choisie = pick(Choix_Machine, Titre_Machine)
        if Mac_Choisie[1] != 0:
            break

    if Mar_Choisie[1] == 0:
        comp = Compresseur.saisie(c+1)
    else:
        comp.nom = saisie.Defaut("Nom du compresseur", f"C{c+1}")
        comp.options = f"{Res_Mac[Mac_Choisie[1]-1][3]}bar"
        if Res_Mac[Mac_Choisie[1]-1][8]:
            comp.options += " - Variable"
        if Res_Mac[Mac_Choisie[1]-1][9]:
            comp.options += " - Sécheur Intégré"
        if Res_Mac[Mac_Choisie[1]-1][10]:
            comp.options += " - Sur Cuve"
        if Res_Mac[Mac_Choisie[1]-1][11]:
            comp.options += " - Récupération NRJ"

        Res_Cai = get_caisse_info(Res_Mac[Mac_Choisie[1]-1][7])
        
        comp.modele = Res_Mac[Mac_Choisie[1]-1][1]
        comp.debit = f"{Res_Mac[Mac_Choisie[1]-1][4]}"
        comp.elec = f"{Res_Mac[Mac_Choisie[1]-1][5]}kW - {Res_Mac[Mac_Choisie[1]-1][6]}A"
        comp.raccordementAC = str(Res_Cai[0][4])
        comp.dimensions = f"{Res_Cai[0][1]}x{Res_Cai[0][2]}h{Res_Cai[0][3]} - {Res_Mac[Mac_Choisie[1]-1][13]}kg"

    # Ajout à la liste des compresseurs
    Liste_compresseurs.append(comp)
    Deb_Comp.append(float(comp.debit))

    # Ajout au DXF dans le calque compresseurs
    msp.add_blockref(name="Bloc Compresseur", insert=Plac_Comp, dxfattribs={'layer': 'Compresseurs'}).add_auto_attribs(comp.to_dxf_attribs())
    msp.add_blockref(name="Bloc Vanne", insert=(Plac_Comp[0]+55, Plac_Comp[1]+5), dxfattribs={'layer': 'Compresseurs'})
    msp.add_lwpolyline([(Plac_Comp[0]+60, Plac_Comp[1]+5), (Plac_Comp[0]+65, Plac_Comp[1]+5)], dxfattribs={'layer': 'Compresseurs'})
    Plac_Comp = (Plac_Comp[0] + Plac_Comp_Inc_X, Plac_Comp[1] + Plac_Comp_Inc_Y)

logger.info("###    Fin de saisie des informations compresseurs   ###")

# Calcul des débits / diamètres
Deb_Tot_Comp = sum(Deb_Comp)
Deb_Secouru = Deb_Tot_Comp - max(Deb_Comp)
logger.info(f"Débit total : {str(Deb_Tot_Comp)}")
logger.info(f"Débit secouru : {str(Deb_Secouru)}")


if projet.P_Rel_Bar > 11:
   logger.warning(f"Attention, la pression de service ({projet.P_Rel_Bar}bar) du client ne peux pas être traitée en automatique, vérification indispensable avec le BE")
   print(f"######################################################################################################################################")
   print(f"Attention, la pression de service ({projet.P_Rel_Bar}bar) du client ne peux pas être traitée en automatique, vérification indispensable avec le BE")
   print(f"######################################################################################################################################")


Dint_Centrale = Calcul_Diam_Int(Deb_Tot_Comp, 25, projet.Delta_P, projet.P_Rel_Bar+1)
DN_Centrale  = get_DN(Dint_Centrale)[0]

logger.info(f"          -> Diamètre intérieur de tuyauterie nécessaire : {Dint_Centrale:.2f}mm")
logger.info(f"          -> DN de la tuyauterie nécessaire : {DN_Centrale}")


# Proposition des ouvrages
TypeOuvrage = "NPC"
for comp in Liste_compresseurs:
  ouv = get_Ouvrage(TypeOuvrage, DN_Centrale, comp.raccordementAC)
  Liste_ouvrages.append(ouv)
  TypeOuvrage = "RAC"

# Nourrice
Nourrice = msp.add_lwpolyline([(65,5),(65,Plac_Comp[1]-35)])

if saisie.Bool("Faut-il ajouter une vanne en fin de ligne pour un compresseur de secours", "Oui"):
  msp.add_lwpolyline([(65,Plac_Comp[1]-35),(65,Plac_Comp[1]-30)], dxfattribs={'layer': 'VanneNourrice'})
  msp.add_blockref(name="Bloc Vanne NF", insert=(65,Plac_Comp[1]-30),dxfattribs={'layer': 'VanneNourrice', 'rotation': 90 })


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
    cuve_choisie = pick(Choix_Cuve, Titre_Cuve)
    logger.info(f"Cuve choisie est : Ligne {cuve_choisie[1]-1} : {cuve_choisie[0]}")
    logger.info(f"Cuve choisie à pour id : {Res_Cuve[cuve_choisie[1]-1][6]}")
    cuve.import_db(Res_Cuve[cuve_choisie[1]-1][6])

    # Traitement de la cuve
    Liste_cuves.append(cuve)
    logger.info(f"Cuve ajoutée : {cuve}")
    if saisie.Defaut("Voulez-vous ajouter le raccordement vous raccoder à la cuve en entrée ?", "Oui"):
      ouv = get_Ouvrage("RESC", DN_Centrale, cuve.racc)
      Liste_ouvrages.append(ouv)
    if saisie.Defaut("Voulez-vous ajouter le raccordement vous raccoder à la cuve en sortie ?", "Oui"):
      ouv = get_Ouvrage("RESC", DN_Centrale, cuve.racc)
      Liste_ouvrages.append(ouv)
    if saisie.Defaut("Voulez-vous ajouter la préparation de la cuve", "Oui"):
      ouv = get_Ouvrage("EQT", cuve.volume, cuve.racc)
      Liste_ouvrages.append(ouv)
    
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
    logger.info("Ajout d'un filtre à air")
    marque_choisie = pick(ChoixMarque_Filtre, TitreMarque_Filtre)
    logger.info(f"Marque choisie est : Ligne {marque_choisie[1]} : {marque_choisie[0]}")

    if marque_choisie[1] == 0:
      filtre = filtre.saisie_manuelle(len(Liste_filtres)+1)
    
    else:
      qualite_choisie = pick(ChoixQualite_Filtre, TitreQualite_Filtre)
      logger.info(f"Qualité choisie est : Ligne {qualite_choisie[1]} : {qualite_choisie[0]}")
      choix_filtre = get_filtres_by_marque_qualite(marque_choisie[0], qualite_choisie[0], Deb_Tot_Comp, projet.P_Rel_Bar)
      filtre_choisi = pick(choix_filtre, Titre_Filtre)
      filtre = filtre.import_db(choix_filtre[filtre_choisi[1]][0])
      logger.info(f"Le filtre choisi est : Ligne {filtre_choisi[1]} : {filtre_choisi[0]}")

    # Traitement du filtre
    ouv = get_Ouvrage("RAS", DN_Centrale, get_Raccordement(filtre.id_Racc)["DN"])
    Liste_ouvrages.append(ouv)
    Liste_filtres.append(filtre)


    # Ajout de l'élément au DXF
    Element = msp.add_blockref(name="Bloc Filtre", insert=(Pro_Accro), dxfattribs={'layer': 'Temp'})
    Pro_Accro = (Pro_Accro[0]+20,Pro_Accro[1]+0)
    msp.add_circle(center=Pro_Accro,radius=1)
    
    Calque_Dernier_Element = "Traitement"
    matplotlib.qsave(doc.modelspace(), FICHIER_PNG)

  elif choix[1] == 6:  # Supprimer le dernier élément ajouté
    logger.info(f"Suppression du dernier élément ajouté : {Calque_Dernier_Element}")
    if Calque_Dernier_Element == "Cuve":
      Liste_cuves.pop()
      if BP_CH:
        BP_CH.destroy()
      Element.destroy()
      Pro_Accro = (Pro_Accro[0]-60,Pro_Accro[1]-35)
      msp.add_circle(center=Pro_Accro,radius=1)
      matplotlib.qsave(doc.modelspace(), FICHIER_PNG)

    elif Calque_Dernier_Element == "Traitement":
      Liste_filtres.pop()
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
print(f"Débit total productible       : {Deb_Tot_Comp:.2f} m³/h")
print(f"Débit secouru                 : {Deb_Secouru:.2f} m³/h")
print(f"Diamètre intérieur tuyauterie : {Dint_Centrale:.2f} mm")
print(f"Diamètre nominal (DN)         : {DN_Centrale}")
print(f"Pression de service           : {projet.P_Rel_Bar} bar")
print(f"Delta P autorisé              : {projet.Delta_P} bar")
print(f"Longueur estimée              : {Lg_Centrale} m")


print("###   Liste des compresseurs   ### \n")
for comp in Liste_compresseurs:
  print(comp)
print()

print("###   Liste des cuves   ### \n")
for cuve in Liste_cuves:
  print(cuve)
print()

print("###   Liste des filtres   ### \n")
for filtre in Liste_filtres:
  print(filtre)
print()

print("###   Liste des ouvrages   ### \n")
for ouv in Liste_ouvrages:
  if ouv is not None:
    print(f" - {ouv}")
  elif ouv is None:
    print("Attention - Aucun ouvrage trouvé, vérifier dans le BE")
print()

logger.info("Fin du script")
print("###    Fin du script   ###")