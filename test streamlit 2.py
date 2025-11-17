import streamlit as st
import pandas as pd
from classes import Projet, Compresseur
from BDD import *
from declaration import *

projet = Projet()

# Title of the application
st.set_page_config(page_title="Générateur de Centrales", page_icon=None, layout="wide", initial_sidebar_state=None, menu_items=None)

# Initialize session state for the dataframe if not already set
if "Res_Mac" not in st.session_state:
    st.session_state["Res_Mac"] = pd.DataFrame(
        columns=["id", "Nom", "Machine_id", "Ref AF", "Pression", "Débit (m³/h)", "Puissance", "Imax", "Caisse ID", "Vairable", "Sécheur Intégré", "Cuve Intégrée", "Récup Intégrée", "Marque Id", "Poids", "Debit Aspi", "Panel ID", "Date Maj"]
    )

# Function to refresh the dataframe
def refresh_dataframe(Marques_Choisies, Debit_Range, Puissance_Range):
    # Fetch updated data
    Marques_Choisies_ids = ",".join(
        str([x[0] for x in Res_Marque_Comp][[x[1] for x in Res_Marque_Comp].index(marque)])
        for marque in Marques_Choisies
    )
    Res_Mac = get_comp_st(Marques_Choisies_ids, Debit_Range[0], Debit_Range[1], Puissance_Range[0], Puissance_Range[1])
    
    # Update session state
    st.session_state["Res_Mac"] = pd.DataFrame(
        Res_Mac,
        columns=["id", "Modèle", "Ref AF", "Pression", "Débit (m³/h)", "Puissance", "Imax", "Caisse ID", "Variable", "Sécheur Intégré", "Cuve Intégrée", "Marque Id", "Poids", "Debit Aspi", "Panel ID", "Date Maj"]
    )

# Function to add a new compressor
@st.dialog("Ajouter un nouveau compresseur", width="large")
def fenetre_nouveau_compresseur():
    st.text("Fenêtre d'ajout d'un nouveau compresseur")
    
    # User inputs for filtering compressors
    Marques_Choisies = st.multiselect("Sélectionnez la/les marque(s) de compresseur(s) que vous souhaitez", options=[x[1] for x in Res_Marque_Comp])
    Debit_Range = st.slider("Sélectionnez la plage de débit (m³/h)", 0, 2000, (0, 2000), step=50)    
    Puissance_Range = st.slider("Sélectionnez la plage de puissance (kW)", 0, 160, (11, 45))

    # Refresh button to update the dataframe
    if st.button("Actualiser la liste des compresseurs"):
        refresh_dataframe(Marques_Choisies, Debit_Range, Puissance_Range)

    # Display the dataframe
    DataComp = st.dataframe(
        st.session_state["Res_Mac"],
        width="stretch",
        hide_index=True,
        on_select="rerun",
        selection_mode="single-row"
        )

    # Button to add the selected compressor
    if st.button("Ajouter le compresseur sélectionné"):
        st.text(f"Compresseur sélectionné id : {st.session_state["Res_Mac"].iloc[DataComp.selection.rows[0], 0]}")
        projet.Liste_compresseurs.append(get_comp_id(st.session_state["Res_Mac"].iloc[DataComp.selection.rows[0], 0]))
        with ColOutput:
            st.text(get_comp_id(st.session_state["Res_Mac"].iloc[DataComp.selection.rows[0], 0]))
        st.success("Compresseur ajouté avec succès !")

# Main content
ColData, Colimg, ColOutput = st.columns([2, 2, 1])

with ColData:
    st.header("Données du projet")
    st.subheader("Informations générales")

    with st.expander("Données du projet"):
        Input_Nom_Projet = st.text_input("Nom du projet", value="Projet")
        Input_Client = st.text_input("Client", value="Client")
        Input_Version = st.text_input("Version", value="1")
        Input_P_Rel_Bar = st.number_input("Pression du client", value=7.0, min_value=5.0, max_value=10.0, step=0.5)
        Input_Debit_m3h = st.number_input("Débit souhaité (m3/h)", value=100.0, min_value=1.0, max_value=5000.0, step=10.0)
        Input_Delta_P = st.number_input("Delta P autorisé (bar)", value=0.2, min_value=0.1, max_value=0.5, step=0.1)
        Input_Temp_C = st.number_input("Température ambiante max (°C)", value=35.0, min_value=20.0, max_value=50.0, step=5.0)
    
    with st.expander("Compresseurs"):
        if st.button("Ajouter un compresseur"):
            fenetre_nouveau_compresseur()
        st.text("Liste des compresseurs :")
        st.text(projet.Liste_compresseurs)
        

with Colimg:
    st.image("ezpdf - exemple.png", caption="Schéma du projet")

with ColOutput:
    st.header("Data du projet :")
    st.text("Caractéristiques principales :")
    st.text(f"Nom du projet : {Input_Nom_Projet}")
    st.text(f"Client : {Input_Client}")
    st.text(f"Version : {Input_Version}")
    st.text(f"Pression du client : {Input_P_Rel_Bar} bar")
    st.text(f"Débit souhaité : {Input_Debit_m3h} m3/h")
    st.text(f"Delta P autorisé : {Input_Delta_P} bar")
    st.text(f"Température ambiante max : {Input_Temp_C} °C")