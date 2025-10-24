import math
from classes import Projet, Compresseur, Cuve, Filtre
from ezdxf.addons.drawing import matplotlib
import ezdxf
from saisie import Saisie
from pick import pick
from blocs import define_blocs
from BDD import get_caisse_info, get_machines_by_marque, get_DN, get_Ouvrage, get_filtres_by_marque_qualite, get_Raccordement
from AC import Calcul_Diam_Int
from log import logger
from declaration import *
from nicegui import ui

import matplotlib.pyplot as plt
from PIL import Image, ImageDraw

import ezdxf
from ezdxf.math import Matrix44
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend


# Définition de variable #
doc = ezdxf.new(setup=True)
msp = doc.modelspace()
define_blocs(doc)

# Define the PNG file path
FICHIER_PNG = "output.png"

# Save the DXF content as a PNG file
matplotlib.qsave(doc.modelspace(), FICHIER_PNG)

# Create a matplotlib figure and draw the DXF entities into it
fig: plt.Figure = plt.figure()
ax: plt.Axes = fig.add_axes([0, 0, 1, 1])
ctx = RenderContext(doc)
out = MatplotlibBackend(ax)
Frontend(ctx, out).draw_layout(msp, finalize=True)

# Save the figure as an image file
image_path = "cad.png"
fig.savefig(image_path)  # Save the figure as a PNG file
plt.close(fig)  # Close the figure to free resources

# Reload the pixel image using Pillow (PIL)
img = Image.open(image_path)
draw = ImageDraw.Draw(img)

# Initialize the project
projet = Projet()
saisie = Saisie()
cuve = Cuve()
Deb_Comp = []  # Liste des débits des compresseurs

Affaire = Projet(nom_projet="Projet", client="Client", version=1, P_Rel_Bar=7, Debit_m3h=100, Delta_P=0.1, Temp_C=35)

Titre = ui.markdown("## Bienvenue dans l'application de gestion de projet PID.")

# Create a UI splitter
with ui.splitter() as splitter:
    with splitter.before:
        with ui.expansion('Définition du projet', icon='work').classes('w-full'):
            Chapitre = ui.label("Veuillez saisir les informations de votre projet ci-dessous.")
            
            Texte_Projet = ui.restructured_text(f"""
                Voici les détails de votre projet :
                - Nom du projet : {Affaire.nom_projet}
                - Client : {Affaire.client}
                """)


            # Project Name Section
            ui.input(
                label='Nom du projet :',
                placeholder='Nom du projet',
                on_change=lambda e: (
                    setattr(Affaire, 'nom_projet', e.value),  # Update the project name
                    setattr(Texte_Projet, 'content', f"""
                        Voici les détails de votre projet :
                        - Nom du projet : {Affaire.nom_projet}
                        - Client : {Affaire.client}
                    """)  # Update the restructured text content
                )
            )
            
            # Client Name Section
            ui.input(
                label='Nom du client :',
                placeholder='Nom du client',
                on_change=lambda e: (
                    setattr(Affaire, 'client', e.value),  # Update the client name
                    setattr(Texte_Projet, 'content', f"""
                        Voici les détails de votre projet :
                        - Nom du projet : {Affaire.nom_projet}
                        - Client : {Affaire.client}
                    """)  # Update the restructured text content
                )
            )
            
    with splitter.after:
        # Pass the saved image path to ui.image()
        img = ui.image(image_path)
        ui.button('Force reload', on_click=img.force_reload)

# Run the NiceGUI app
ui.run(port=5000)