import streamlit as st
from auth import init_db, create_user, check_user

# 🔑 Initialisation base + session
init_db()

if "user" not in st.session_state:
    st.session_state.user = None

# 🔐 ÉCRAN DE CONNEXION
if st.session_state.user is None:
    st.title("🔐 SUPER GESTION – Connexion")

    choix = st.radio("Accès :", ["Se connecter", "Créer un compte"])

    email = st.text_input("Adresse email")
    password = st.text_input("Mot de passe", type="password")

    if choix == "Créer un compte":
        if st.button("Créer mon compte"):
            try:
                create_user(email, password)
                st.success("Compte créé. Tu peux maintenant te connecter.")
            except Exception:
                st.error("Email déjà utilisé.")

    else:
        if st.button("Se connecter"):
            user = check_user(email, password)
            if user:
                st.session_state.user = user
                st.experimental_rerun()
            else:
                st.error("Identifiants incorrects")

    st.stop()

import streamlit as st
from auth import init_db, create_user, check_user 
init_db()

if "user" not in st.session_state:
    st.session_state.user = None

import os
import io
import pandas as pd
import streamlit as st
st.markdown("""
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

DATA_PATH = "donnees.csv"

st.set_page_config(page_title="SUPER GESTION", layout="wide")
st.title("Logo.png SUPER GESTION")
st.caption("Traiter un fichier devient un jeu d'enfant")

# ---------- Helpers ----------
def load_data() -> pd.DataFrame:
    if os.path.exists(DATA_PATH):
        try:
            return pd.read_csv(DATA_PATH)
        except Exception:
            return pd.DataFrame()
    return pd.DataFrame()

def save_data(df: pd.DataFrame) -> None:
    df.to_csv(DATA_PATH, index=False)

def to_excel_bytes(df: pd.DataFrame) -> bytes:
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="donnees")
    return output.getvalue()

def read_file(uploaded) -> pd.DataFrame:
    if uploaded is None:
        return pd.DataFrame()
    name = uploaded.name.lower()
    if name.endswith(".csv"):
        return pd.read_csv(uploaded)
    if name.endswith(".xlsx") or name.endswith(".xls"):
        return pd.read_excel(uploaded)
    return pd.DataFrame()

# ---------- Data init ----------
if "df" not in st.session_state:
    st.session_state.df = load_data()

# ---------- Sidebar ----------
with st.sidebar:
    st.header("📥 Import (1 fichier)")
    uploaded = st.file_uploader("Importer un Excel/CSV", type=["xlsx", "xls", "csv"])

    if uploaded is not None:
        try:
            df_new = read_file(uploaded)
            st.session_state.df = df_new
            st.success(f"Import réussi : {len(df_new)} lignes, {len(df_new.columns)} colonnes")
        except Exception as e:
            st.error(f"Erreur d'import : {e}")

    st.divider()
    st.header("💾 Sauvegarde")
    if st.button("Sauvegarder maintenant", use_container_width=True):
        save_data(st.session_state.df)
        st.success("Sauvegarde OK (donnees.csv)")

    st.divider()
    st.header("🧹 Utilitaires")
    if st.button("Réinitialiser (vider)", use_container_width=True):
        st.session_state.df = pd.DataFrame()
        if os.path.exists(DATA_PATH):
            os.remove(DATA_PATH)
        st.warning("Données réinitialisées")

# ---------- MAIN: Fusionner 2 fichiers ----------
st.subheader("🔀 Fusionner 2 fichiers Excel")

colA, colB = st.columns(2)
with colA:
    file1 = st.file_uploader("📄 Fichier 1 (Excel/CSV)", type=["xlsx", "xls", "csv"], key="f1")
with colB:
    file2 = st.file_uploader("📄 Fichier 2 (Excel/CSV)", type=["xlsx", "xls", "csv"], key="f2")

df1 = read_file(file1) if file1 else pd.DataFrame()
df2 = read_file(file2) if file2 else pd.DataFrame()

if file1 and not df1.empty:
    st.caption(f"Fichier 1: {len(df1)} lignes • {len(df1.columns)} colonnes")
if file2 and not df2.empty:
    st.caption(f"Fichier 2: {len(df2)} lignes • {len(df2.columns)} colonnes")

merge_mode = st.radio(
    "Type de fusion :",
    ["Empiler (ajouter les lignes)", "Fusionner par colonne (clé)"],
    horizontal=True
)

merged_df = None

if file1 and file2:
    if df1.empty or df2.empty:
        st.error("Un des fichiers est vide ou illisible.")
    else:
        if merge_mode == "Empiler (ajouter les lignes)":
            # Concat: aligne les colonnes par nom, ajoute les colonnes manquantes
            merged_df = pd.concat([df1, df2], ignore_index=True, sort=False)
            st.success("Fusion OK (empilage) ✅")

        else:
            # Merge on key column
            common_cols = sorted(list(set(df1.columns).intersection(set(df2.columns))))

            if not common_cols:
                st.error("Aucune colonne en commun entre les 2 fichiers. Impossible de fusionner par clé.")
            else:
                key_col = st.selectbox("Choisis la colonne clé (commune aux 2 fichiers) :", common_cols)

                join_type = st.selectbox(
                    "Type de jointure :",
                    ["inner (seulement les correspondances)", "left (tout du fichier 1)", "right (tout du fichier 2)", "outer (tout des deux)"]
                )
                how = join_type.split(" ")[0]

                suffixes = st.text_input("Suffixes si colonnes identiques (ex: _f1,_f2) :", value="_f1,_f2")
                try:
                    s1, s2 = [x.strip() for x in suffixes.split(",")]
                except Exception:
                    s1, s2 = "_f1", "_f2"

                try:
                    merged_df = pd.merge(df1, df2, on=key_col, how=how, suffixes=(s1, s2))
                    st.success(f"Fusion OK sur '{key_col}' ✅ (how={how})")
                except Exception as e:
                    st.error(f"Erreur fusion : {e}")

# Affichage résultat fusion
if merged_df is not None:
    st.write("Aperçu du résultat :")
    st.data_editor(merged_df, use_container_width=True, num_rows="dynamic", hide_index=True)

    c1, c2, c3 = st.columns(3)

    with c1:
        if st.button("✅ Mettre ce résultat dans SUPER GESTION"):
            st.session_state.df = merged_df
            st.success("Le tableau principal a été remplacé par le résultat fusionné.")

    with c2:
        st.download_button(
            "⬇️ Télécharger le résultat (CSV)",
            data=merged_df.to_csv(index=False).encode("utf-8"),
            file_name="fusion_resultat.csv",
            mime="text/csv",
            use_container_width=True
        )

    with c3:
        st.download_button(
            "⬇️ Télécharger le résultat (Excel)",
            data=to_excel_bytes(merged_df),
            file_name="fusion_resultat.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

st.divider()

# ---------- MAIN: Tableau de travail ----------
st.subheader("📋 Tableau de données (SUPER GESTION)")

df = st.session_state.df.copy()

if df.empty:
    st.info("Aucune donnée pour l’instant. Importe un fichier ou fusionne 2 fichiers.")
else:
    edited_df = st.data_editor(df, num_rows="dynamic", use_container_width=True, hide_index=True)
    st.session_state.df = edited_df

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("💾 Sauvegarder"):
            save_data(st.session_state.df)
            st.success("Sauvegarde OK")

    with col2:
        st.download_button(
            "⬇️ Export CSV",
            data=st.session_state.df.to_csv(index=False).encode("utf-8"),
            file_name="super_gestion_export.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col3:
        st.download_button(
            "⬇️ Export Excel",
            data=to_excel_bytes(st.session_state.df),
            file_name="super_gestion_export.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

st.caption("📌 Les données sont sauvegardées localement dans donnees.csv")
