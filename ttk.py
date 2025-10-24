import tkinter as tk
from tkinter import ttk, messagebox
from classes import Compresseur, Cuve, Filtre
from saisie import Saisie
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from BDD import get_all_marques, get_all_Cuves, get_filtre_marques, get_DN, get_Ouvrage
from AC import Calcul_Diam_Int
from log import logger

import math
from ezdxf.addons.drawing import matplotlib
import ezdxf
from pick import pick
from blocs import define_blocs
from BDD import get_all_marques, get_caisse_info, get_machines_by_marque, get_DN, get_Ouvrage, get_all_Cuves, get_cuve_id, get_filtres_by_marque_qualite, get_Raccordement
from declaration import *


class App:
    def __init__(self, root):
        self.root = root
        self.compresseurs = []
        self.cuves = []
        self.filtres = []
        self.secheurs = []
        self.ouvrages = []
        self.debit_total = 0
        self.debit_secouru = 0
        self.diametre_interieur = 0
        self.dn_tuyauterie = ""
    

        # Layout principal : deux frames côte à côte
        self.info_frame = ttk.Frame(root, width=600)
        self.info_frame.pack(side="left", fill="y", padx=10, pady=10)
        self.preview_frame = ttk.Frame(root, width=600)
        self.preview_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        self.log_frame = ttk.Frame(root, height=200, relief=tk.RIDGE, borderwidth =1)  # Frame pour les logs
        self.log_frame.pack(side="bottom", fill="x", padx=10, pady=10)

        # Ajout de la zone de log scrollable
        self.add_log_zone()

        # Bouton pour ouvrir la fenêtre de saisie
        ttk.Button(root, text="Ajouter un élément", command=self.open_saisie_window).pack(pady=20)

        # Prévisualisation initiale
        self.update_preview()

    def add_log_zone(self):
        """Ajoute une zone de log scrollable dans log_frame."""
        log_label = ttk.Label(self.log_frame, text="Logs", font=("Arial", 12, "bold"))
        log_label.pack(anchor="w", pady=5)

        self.log_text = tk.Text(self.log_frame, wrap="word", height=10, state="disabled")
        self.log_text.pack(side="left", fill="both", expand=True, padx=5, pady=5)

        scrollbar = ttk.Scrollbar(self.log_frame, orient="vertical", command=self.log_text.yview)
        scrollbar.pack(side="right", fill="y")
        self.log_text.configure(yscrollcommand=scrollbar.set)

    def log_message(self, message):
        """Ajoute un message dans la zone de log."""
        self.log_text.configure(state="normal")
        self.log_text.insert("end", message + "\n")
        self.log_text.configure(state="disabled")
        self.log_text.see("end")

    def open_saisie_window_compresseur(self):
        """Ouvre une fenêtre pour ajouter un élément."""
        saisie_window = tk.Toplevel(self.root)
        saisie_window.title("Ajouter un compresseur")
        saisie_window.geometry("800x600")
        combo_marque = ttk.Combobox(saisie_window, values=[x[1] for x in Res_Marque_Comp], state="readonly")
        marque = combo_marque.get()
        debit = 100
        pression = 8
        puissance = 5
        compresseur = Compresseur(marque, debit, pression, puissance)
        self.compresseurs.append(compresseur)
        self.debit_total += debit
        self.debit_secouru = self.debit_total - max([comp.debit for comp in self.compresseurs])
        self.log_message(f"Compresseur ajouté : {marque}, Débit : {debit}, Pression : {pression}, Puissance : {puissance}")
        messagebox.showinfo("Succès", f"Compresseur {marque} ajouté.")
        saisie_window.destroy()
        self.update_preview()

        def add_cuve():
            marque = saisie.Defaut("Marque de la cuve", "CuveY")
            volume = saisie.Nb("Volume (L)", 500.0)
            pression_max = saisie.Nb("Pression max (bar)", 10.0)
            cuve = Cuve(marque, volume, pression_max)
            self.cuves.append(cuve)
            self.log_message(f"Cuve ajoutée : {marque}, Volume : {volume}, Pression max : {pression_max}")
            messagebox.showinfo("Succès", f"Cuve {marque} ajoutée.")
            saisie_window.destroy()
            self.update_preview()

        def add_filtre():
            marque = saisie.Defaut("Marque du filtre", "FiltreZ")
            type_filtre = saisie.Defaut("Type de filtre", "Coalescent")
            debit_max = saisie.Nb("Débit max (m³/h)", 150.0)
            filtre = Filtre(marque, type_filtre, debit_max)
            self.filtres.append(filtre)
            self.log_message(f"Filtre ajouté : {marque}, Type : {type_filtre}, Débit max : {debit_max}")
            messagebox.showinfo("Succès", f"Filtre {marque} ajouté.")
            saisie_window.destroy()
            self.update_preview()

        ttk.Button(saisie_window, text="Ajouter une cuve", command=add_cuve).pack(pady=10)
        ttk.Button(saisie_window, text="Ajouter un filtre", command=add_filtre).pack(pady=10)

    def update_preview(self):
        """Met à jour la prévisualisation dans la partie droite."""
        for widget in self.preview_frame.winfo_children():
            widget.destroy()

        # Résumé des éléments ajoutés
        ttk.Label(self.preview_frame, text="Résumé des éléments ajoutés", font=("Arial", 14, "bold")).pack(anchor="w", pady=10)
        for category, elements in [("Compresseurs", self.compresseurs), ("Cuves", self.cuves), ("Filtres", self.filtres)]:
            ttk.Label(self.preview_frame, text=category, font=("Arial", 12, "bold")).pack(anchor="w", pady=5)
            for element in elements:
                ttk.Label(self.preview_frame, text=str(element)).pack(anchor="w")

        # Calcul des débits et diamètres
        self.diametre_interieur = Calcul_Diam_Int(self.debit_total, 25, 0.1, 7)
        self.log_message(f"Diamètre intérieur calculé : {self.diametre_interieur:.2f} mm")
        self.dn_tuyauterie = get_DN(self.diametre_interieur)[0]
        self.log_message(f"DN tuyauterie déterminé : {self.dn_tuyauterie}")

        ttk.Label(self.preview_frame, text=f"Débit total : {self.debit_total} m³/h", font=("Arial", 12)).pack(anchor="w", pady=5)
        ttk.Label(self.preview_frame, text=f"Débit secouru : {self.debit_secouru} m³/h", font=("Arial", 12)).pack(anchor="w", pady=5)
        ttk.Label(self.preview_frame, text=f"Diamètre intérieur : {self.diametre_interieur:.2f} mm", font=("Arial", 12)).pack(anchor="w", pady=5)
        ttk.Label(self.preview_frame, text=f"DN tuyauterie : {self.dn_tuyauterie}", font=("Arial", 12)).pack(anchor="w", pady=5)

        # Prévisualisation graphique avec matplotlib
        fig = matplotlib.qsave(doc.modelspace(), Image)
        canvas = FigureCanvasTkAgg(fig, master=self.preview_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(pady=10)

        self.log_message("Prévisualisation mise à jour.")

# Initialisation de l'application
if __name__ == "__main__":

    # Définition de variable #
    doc = ezdxf.new(setup=True)
    msp = doc.modelspace()
    define_blocs(doc)

    saisie = Saisie()
    cuve = Cuve()
    Deb_Comp = []


    principal = tk.Tk()
    principal.title("PID Designer")
    principal.geometry("1200x800")
    app = App(principal)

    app.log_message("Application démarrée. Ajoutez des éléments pour commencer.")


    principal.mainloop()


