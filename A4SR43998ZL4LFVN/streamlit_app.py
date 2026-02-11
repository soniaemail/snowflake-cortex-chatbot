import streamlit as st
import uuid
from snowflake.snowpark.context import get_active_session

# --- 1. CONFIGURATION DE LA SESSION ---
st.set_page_config(page_title="Cortex Chatbot Final", layout="centered")
session = get_active_session()

# --- 2. CONFIGURATION DES NOMS (CHEMIN COMPLET OBLIGATOIRE) ---
# On définit les variables, mais on ne fera pas de "USE"
DATABASE = "SNOWFLAKE_LEARNING_DB"
SCHEMA = "PUBLIC"
# On utilise le chemin complet pour TOUTES les requêtes
TABLE_NAME = f'"{DATABASE}"."{SCHEMA}"."CONVERSATIONS"'

# --- 3. INITIALISATION DE LA SESSION STATE ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "conv_id" not in st.session_state:
    st.session_state.conv_id = str(uuid.uuid4())

# --- 4. SIDEBAR (CONFIGURATION) ---
with st.sidebar:
    st.title("⚙️ Paramètres")
    model_choice = st.selectbox(
        "Modèle Cortex", 
        ["llama3-8b", "mistral-7b", "mistral-large2"]
    )
    
    if st.button("🔍 Tester la connexion Table"):
        try:
            # On vérifie si la table existe en comptant les lignes (chemin complet)
            session.sql(f"SELECT COUNT(*) FROM {TABLE_NAME}").collect()
            st.success("Table détectée avec succès !")
        except Exception as e:
            st.error(f"Table introuvable ou droits insuffisants.")

    if st.button("🗑️ Nouvelle Conversation"):
        st.session_state.messages = []
        st.session_state.conv_id = str(uuid.uuid4())
        st.rerun()

# --- 5. INTERFACE DE CHAT ---
st.title("🤖 Mon Assistant Cortex")
st.caption(f"ID Session : {st.session_state.conv_id}")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- 6. LOGIQUE DE CHAT ET SAUVEGARDE ---
if prompt := st.chat_input("Posez votre question à Snowflake..."):
    
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Réflexion..."):
            clean_prompt = prompt.replace("'", "''")
            
            # Appel Cortex via SQL (Le moteur SQL gère le reste)
            sql_cortex = f"SELECT snowflake.cortex.complete('{model_choice}', '{clean_prompt}')"
            
            try:
                df_res = session.sql(sql_cortex).collect()
                response = df_res[0][0]
                
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})

                # --- SAUVEGARDE (AVEC CHEMIN COMPLET) ---
                clean_response = response.replace("'", "''")
                insert_sql = f"""
                    INSERT INTO {TABLE_NAME} (CONVERSATION_ID, ROLE, CONTENT)
                    VALUES 
                    ('{st.session_state.conv_id}', 'user', '{clean_prompt}'),
                    ('{st.session_state.conv_id}', 'assistant', '{clean_response}')
                """
                session.sql(insert_sql).collect()

            except Exception as e:
                st.error(f"Erreur : {str(e)}")