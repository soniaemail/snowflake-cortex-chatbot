import streamlit as st
import uuid
import pandas as pd
# Import des fonctions natives Snowflake
from snowflake.snowpark.context import get_active_session
import snowflake.cortex as cortex

# 1. Configuration et Session
st.set_page_config(page_title="Cortex Chat Pure Python", layout="centered")
session = get_active_session()

# Nom de la table pour la persistance
TABLE_NAME = "DB_LAB.CHAT_APP.CONVERSATIONS"

# 2. Initialisation de l'état (Session State)
if "messages" not in st.session_state:
    st.session_state.messages = []
if "conv_id" not in st.session_state:
    st.session_state.conv_id = str(uuid.uuid4())

# 3. Sidebar - Paramètres (Partie B.2)
with st.sidebar:
    st.title("⚙️ Configuration")
    model_choice = st.selectbox(
        "Modèle Cortex", 
        ["llama3-8b", "llama3-70b", "mistral-large2", "reka-flash"]
    )
    temp_choice = st.slider("Température", 0.0, 1.5, 0.7)
    
    if st.button("🗑️ Nouveau Chat"):
        st.session_state.messages = []
        st.session_state.conv_id = str(uuid.uuid4())
        st.rerun()

# 4. Interface principale (Partie B.1)
st.title("🤖 Assistant Snowflake Cortex")
st.info("Cette application utilise Snowpark pour la gestion des données sans SQL direct.")

# Affichage de l'historique
for msg in st.session_state.messages:
    if msg["role"] != "system":
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

# 5. Logique de Chat et Persistance (Partie C & D)
if prompt := st.chat_input("Votre message..."):
    
    # Ajouter le message utilisateur à l'interface
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Appel au LLM via la bibliothèque Cortex Python
    try:
        with st.chat_message("assistant"):
            with st.spinner("Réflexion en cours..."):
                # On prépare l'historique avec une consigne système
                messages_for_llm = [{"role": "system", "content": "Tu es un assistant utile."}] + st.session_state.messages
                
                # APPEL CORTEX (100% Python)
                response = cortex.complete(
                    model_choice, 
                    messages_for_llm,
                    options={'temperature': temp_choice}
                )
                st.markdown(response)
        
        # Ajouter la réponse à l'état
        st.session_state.messages.append({"role": "assistant", "content": response})

        # --- SAUVEGARDE VIA SNOWPARK (Partie D - Sans SQL) ---
        # On crée une liste de dictionnaires pour les nouveaux messages
        data_to_save = [
            {"CONVERSATION_ID": st.session_state.conv_id, "ROLE": "user", "CONTENT": prompt},
            {"CONVERSATION_ID": st.session_state.conv_id, "ROLE": "assistant", "CONTENT": response}
        ]
        
        # On transforme en DataFrame Snowpark et on écrit dans la table
        df_new_messages = session.create_dataframe(data_to_save)
        df_new_messages.write.mode("append").save_as_table(TABLE_NAME)

    except Exception as e:
        st.error(f"Une erreur est survenue : {e}")