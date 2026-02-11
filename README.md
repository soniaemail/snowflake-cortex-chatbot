# ❄️ Snowflake Cortex Chatbot

Une application de messagerie intelligente construite nativement dans **Snowflake** utilisant les dernières capacités d'IA générative.

## 🚀 Vue d'ensemble
Ce projet démontre l'intégration de **Streamlit** avec les fonctions **Cortex** de Snowflake. L'assistant permet d'interroger différents modèles de langage (LLM) tout en conservant un historique complet des échanges.

## 🏗️ Architecture
* **Frontend** : Streamlit in Snowflake.
* **IA/LLM** : Appels SQL natifs via `snowflake.cortex.complete`.
* **Backend** : Snowpark Python pour la logique applicative.
* **Persistance** : Stockage automatique des messages dans une table SQL.



## 🛠️ Défis techniques relevés
Au cours du développement, plusieurs optimisations ont été mises en place :
* **Compatibilité Trial** : Utilisation de requêtes SQL dynamiques pour contourner les restrictions des comptes d'essai sur les packages Python.
* **Gestion de la Dépréciation** : Mise à jour dynamique vers les modèles récents (Llama 3, Mistral) suite à la dépréciation des anciens modèles (Gemma).
* **Contexte de Données** : Utilisation de chemins complets (Fully Qualified Names) pour la gestion des tables afin d'assurer la robustesse du code.

## 📋 Prérequis SQL
Pour initialiser la base de données nécessaire :
```sql
CREATE DATABASE IF NOT EXISTS SNOWFLAKE_LEARNING_DB;
CREATE TABLE SNOWFLAKE_LEARNING_DB.PUBLIC.CONVERSATIONS (
    CONVERSATION_ID STRING,
    TIMESTAMP TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
    ROLE STRING,
    CONTENT STRING
);
