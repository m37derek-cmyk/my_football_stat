import streamlit as st
import pandas as pd
import requests
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# ==========================================
# ⚙️ Configuration de la Page
# ==========================================
st.set_page_config(
    page_title="Kashaf Al-Malaeb ⚽", 
    layout="wide", 
    page_icon="⚽",
    initial_sidebar_state="expanded"
)

# ==========================================
# 🎨 Design & CSS (UI/UX)
# ==========================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@300;400;700;800&display=swap');

    /* Global Settings */
    html, body, [class*="css"] {
        font-family: 'Tajawal', sans-serif;
        direction: rtl;
        background-color: #f0f2f5;
    }

    /* Header */
    .hero-header {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        padding: 30px;
        border-radius: 15px;
        color: white;
        text-align: center;
        box-shadow: 0 10px 20px rgba(0,0,0,0.1);
        margin-bottom: 25px;
    }
    .hero-header h1 { margin: 0; font-size: 2.5em; font-weight: 800; }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e272e 0%, #485460 100%);
        color: white;
    }
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] label {
        color: white !important;
    }

    /* Cards */
    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        border-top: 5px solid #11998e;
        text-align: center;
        transition: transform 0.2s;
    }
    .metric-card:hover { transform: translateY(-5px); }
    .metric-value { font-size: 2em; font-weight: bold; color: #2d3436; }
    .metric-label { color: #636e72; font-size: 0.9em; }

    /* Match Card */
    .match-card {
        background: white;
        padding: 20px;
        border-radius: 15px;
        display: flex;
        justify-content: space-around;
        align-items: center;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        margin-bottom: 20px;
    }
    .team-name { font-weight: bold; font-size: 1.2em; margin-top: 10px; color: #2d3436; }
    .vs-text { font-size: 2.5em; font-weight: 900; color: #e17055; }

    /* Buttons */
    .stButton>button {
        background: linear-gradient(90deg, #11998e 0%, #38ef7d 100%);
        color: white; border: none; border-radius: 8px; font-weight: bold; width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 🔌 Gestion de l'API (Backend)
# ==========================================

# Liste des ligues populaires (ID API-Football)
LEAGUES = {
    "🇬🇧 Premier League": 39,
    "🇪🇸 La Liga": 140,
    "🇮🇹 Serie A": 135,
    "🇩🇪 Bundesliga": 78,
    "🇫🇷 Ligue 1": 61,
    "🇪🇺 Champions League": 2,
    "🇸🇦 Saudi Pro League": 307,
    "🇲🇦 Botola Pro": 200
}

@st.cache_data(ttl=3600)
def fetch_data(url, params, api_key):
    """Fonction générique pour appeler l'API"""
    headers = {
        "X-RapidAPI-Key": api_key,
        "X-RapidAPI-Host": "api-football-v1.p.rapidapi.com"
    }
    try:
        response = requests.get(url, headers=headers, params=params)
        if response.status_code == 200:
            return response.json()['response']
        else:
            return None
    except:
        return None

def get_fixtures(league_id, api_key):
    url = "https://api-football-v1.p.rapidapi.com/v3/fixtures"
    # Récupérer les 10 prochains matchs
    params = {"league": league_id, "season": datetime.now().year if datetime.now().month > 6 else datetime.now().year -1, "next": "10"}
    return fetch_data(url, params, api_key)

def get_h2h(t1_id, t2_id, api_key):
    url = "https://api-football-v1.p.rapidapi.com/v3/fixtures/headtohead"
    params = {"h2h": f"{t1_id}-{t2_id}"}
    return fetch_data(url, params, api_key)

def get_standings(league_id, api_key):
    url = "https://api-football-v1.p.rapidapi.com/v3/standings"
    params = {"league": league_id, "season": datetime.now().year if datetime.now().month > 6 else datetime.now().year -1}
    data = fetch_data(url, params, api_key)
    if data:
        return data[0]['league']['standings'][0]
    return []

# ==========================================
# 🚀 Interface Principale
# ==========================================

st.markdown("""
<div class="hero-header">
    <h1>⚽ Scout des Stades (Kashaf Al-Malaeb)</h1>
    <p>Analyses, Statistiques et Prédictions basées sur l'IA</p>
</div>
""", unsafe_allow_html=True)

# --- Sidebar ---
with st.sidebar:
    st.header("⚙️ Paramètres")
    # Champ pour la clé API (Pour ne pas la hardcoder)
    api_key = st.text_input("🔑 Clé API (RapidAPI)", type="password", help="Inscris-toi sur RapidAPI > API-Football pour l'obtenir")
    
    st.markdown("---")
    selected_league_name = st.selectbox("🏆 Choisir la Ligue", list(LEAGUES.keys()))
    league_id = LEAGUES[selected_league_name]
    
    st.info("ℹ️ Cette application utilise des données réelles. Assurez-vous d'avoir une clé API valide.")

# --- Contenu Principal ---
if not api_key:
    st.warning("⚠️ Veuillez entrer votre Clé API dans la barre latérale pour commencer.")
    st.markdown("### Comment obtenir une clé ?")
    st.markdown("1. Allez sur [RapidAPI.com](https://rapidapi.com/api-sports/api/api-football).\n2. Abonnez-vous au plan gratuit (Basic).\n3. Copiez la clé `X-RapidAPI-Key`.")
else:
    # Onglets
    tab1, tab2 = st.tabs(["📅 Matchs & Prédictions", "📊 Classement en Direct"])

    # --- TAB 1: Matchs ---
    with tab1:
        st.subheader(f"Prochains Matchs - {selected_league_name}")
        
        with st.spinner("Chargement des matchs..."):
            fixtures = get_fixtures(league_id, api_key)
        
        if fixtures:
            # Créer un dictionnaire pour le selectbox
            match_options = {f"{m['teams']['home']['name']} 🆚 {m['teams']['away']['name']} ({m['fixture']['date'][:10]})": m for m in fixtures}
            selected_match_label = st.selectbox("🔎 Sélectionnez un match à analyser :", list(match_options.keys()))
            
            if st.button("🚀 Lancer l'Analyse IA"):
                match = match_options[selected_match_label]
                t1 = match['teams']['home']
                t2 = match['teams']['away']
                
                # 1. Affichage du Duel (Match Card)
                st.markdown(f"""
                <div class="match-card">
                    <div style="text-align:center">
                        <img src="{t1['logo']}" width="100">
                        <div class="team-name">{t1['name']}</div>
                    </div>
                    <div class="vs-text">VS</div>
                    <div style="text-align:center">
                        <img src="{t2['logo']}" width="100">
                        <div class="team-name">{t2['name']}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # 2. Analyse H2H (Historique)
                with st.spinner("Analyse de l'historique..."):
                    h2h = get_h2h(t1['id'], t2['id'], api_key)
                
                if h2h:
                    t1_wins = sum(1 for m in h2h if m['teams']['home']['winner'] and m['teams']['home']['id'] == t1['id'] or m['teams']['away']['winner'] and m['teams']['away']['id'] == t1['id'])
                    t2_wins = sum(1 for m in h2h if m['teams']['home']['winner'] and m['teams']['home']['id'] == t2['id'] or m['teams']['away']['winner'] and m['teams']['away']['id'] == t2['id'])
                    draws = len(h2h) - (t1_wins + t2_wins)
                    
                    # Cartes de statistiques
                    c1, c2, c3 = st.columns(3)
                    c1.markdown(f'<div class="metric-card"><div class="metric-value">{t1_wins}</div><div class="metric-label">Victoires {t1["name"]}</div></div>', unsafe_allow_html=True)
                    c2.markdown(f'<div class="metric-card"><div class="metric-value">{draws}</div><div class="metric-label">Nuls</div></div>', unsafe_allow_html=True)
                    c3.markdown(f'<div class="metric-card"><div class="metric-value">{t2_wins}</div><div class="metric-label">Victoires {t2["name"]}</div></div>', unsafe_allow_html=True)
                    
                    # Graphique Camembert
                    fig = px.pie(names=[t1['name'], 'Nul', t2['name']], values=[t1_wins, draws, t2_wins], 
                                 title="Historique des Confrontations", hole=0.4,
                                 color_discrete_sequence=['#11998e', '#bdc3c7', '#e17055'])
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # 3. Prédiction IA (Logique Simple)
                    total_games = len(h2h)
                    st.success(f"💡 **Note de l'Analyste :** Basé sur les {total_games} dernières confrontations, "
                               f"{t1['name'] if t1_wins > t2_wins else t2['name'] if t2_wins > t1_wins else 'le match nul'} semble le plus probable.")
                else:
                    st.info("Aucun historique récent trouvé entre ces deux équipes.")
        else:
            st.error("Impossible de récupérer les matchs. Vérifiez votre clé API.")

    # --- TAB 2: Classement ---
    with tab2:
        st.subheader(f"📊 Classement - {selected_league_name}")
        with st.spinner("Chargement du classement..."):
            standings = get_standings(league_id, api_key)
        
        if standings:
            # Préparation des données pour Pandas
            data = []
            for team in standings:
                data.append({
                    "Rang": team['rank'],
                    "Logo": team['team']['logo'],
                    "Équipe": team['team']['name'],
                    "Pts": team['points'],
                    "J": team['all']['played'],
                    "G": team['all']['win'],
                    "N": team['all']['draw'],
                    "P": team['all']['lose'],
                    "Diff": team['goalsDiff']
                })
            
            df_standings = pd.DataFrame(data)
            
            # Affichage avec images
            st.dataframe(
                df_standings,
                column_config={
                    "Logo": st.column_config.ImageColumn("Logo", width="small")
                },
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Classement non disponible pour le moment.")