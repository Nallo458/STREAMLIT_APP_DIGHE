"""
Configurazione e branding per Dashboard Dighe - Leukòs Studio
Gestisce configurazioni, colori, CSS e logo
"""

import streamlit as st
from data_manager.performance_optimizer import citizen_dashboard_optimizations

# Colori branding Leukòs Studio
# LEUKOS_PRIMARY sovrascritto per usare il blu istituzionale (manteniamo la variabile esistente)
LEUKOS_PRIMARY = '#2e5090'    # Blu istituzionale principale (sostituisce il precedente oro)
# Sovrascritto: usiamo il blu fornito per gli accent/secondary (nessuna nuova variabile aggiunta)
LEUKOS_SECONDARY = '#2e5090'  # Blu istituzionale - sostituisce il precedente oro chiaro
LEUKOS_ACCENT = '#1c3a6b'     # Blu scuro - sostituisce il precedente oro scuro

# Informazioni aziendali
COMPANY_INFO = {
    'name': 'Leukòs Studio',
    'tagline': 'Visita il nostro sito leukos.studio',
    'email': 'info@leukos-studio.com',
    'copyright': '© 2025 Leukòs Studio. Tutti i diritti riservati.'
}

def configure_page():
    """Configura la pagina Streamlit con branding Leukòs"""
    st.set_page_config(
        page_title="Dashboard Dighe - Leukòs Studio",
        # Use the Leukòs logo as favicon (expects Assets/Leukos_logo_CL.png relative to app root)
        page_icon="Assets/Leukos_logo_CL.png",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Inizializza ottimizzazioni performance per cittadini
    citizen_dashboard_optimizations()

def apply_custom_css():
    """Applica CSS personalizzato con branding Leukòs Studio"""
    st.markdown(f"""
    <style>
        /* Stile generale con colori Leukòs */
        .main {{
            padding-top: 2rem;
        }}
        
        /* Logo styling */
        .logo-container {{
            display: flex;
            justify-content: center;
            align-items: center;
            margin-bottom: 1rem;
        }}
        
        .logo-container img {{
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            transition: transform 0.3s ease;
        }}
        
        .logo-container img:hover {{
            transform: scale(1.05);
        }}
        
        /* Header principale con branding oro */
        .main-header {{
            background: linear-gradient(135deg, {LEUKOS_PRIMARY} 0%, {LEUKOS_SECONDARY} 100%);
            padding: 2rem;
            border-radius: 10px;
            margin-bottom: 2rem;
            color: white;
            text-align: center;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }}
        
        .main-header h1 {{
            font-size: 2.5rem;
            font-weight: 700;
            margin-bottom: 0.5rem;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }}
        
        .main-header .subtitle {{
            font-size: 1.2rem;
            opacity: 0.9;
            font-weight: 300;
        }}
        
        /* Branding footer Leukòs */
        .leukos-footer {{
            position: fixed;
            bottom: 10px;
            right: 15px;
            background: linear-gradient(135deg, {LEUKOS_PRIMARY} 0%, {LEUKOS_SECONDARY} 100%);
            color: white;
            padding: 5px 12px;
            border-radius: 15px;
            font-size: 0.8rem;
            font-weight: 500;
            box-shadow: 0 2px 8px rgba(0,0,0,0.2);
            z-index: 999;
        }}
        
        /* Tabs personalizzate con accento oro */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px;
            background-color: #f8f9fa;
            padding: 0.5rem;
            border-radius: 10px;
            margin-bottom: 2rem;
        }}
        
        .stTabs [data-baseweb="tab"] {{
            height: 50px;
            padding: 0px 24px;
            background-color: white;
            border-radius: 8px;
            color: #495057;
            font-weight: 500;
            border: 1px solid #dee2e6;
            transition: all 0.3s ease;
        }}
        
        .stTabs [aria-selected="true"] {{
            background: linear-gradient(135deg, {LEUKOS_PRIMARY} 0%, {LEUKOS_ACCENT} 100%);
            color: white !important;
            border: 1px solid {LEUKOS_PRIMARY};
        }}
        
        /* Metriche personalizzate */
        [data-testid="metric-container"] {{
            background: white;
            border: 1px solid #e9ecef;
            padding: 1rem;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            transition: transform 0.2s ease;
        }}
        
        [data-testid="metric-container"]:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            border-color: {LEUKOS_PRIMARY};
        }}
        
        /* Sezioni con accento oro */
        .section-header {{
            background: #f8f9fa;
            padding: 1rem 1.5rem;
            border-left: 4px solid {LEUKOS_PRIMARY};
            border-radius: 0 8px 8px 0;
            margin: 2rem 0 1rem 0;
            font-weight: 600;
            color: #495057;
        }}
        
        /* Ottimizzazioni performance per cittadini */
        .citizen-friendly {{
            animation: fadeIn 0.5s ease-in;
        }}
        
        @keyframes fadeIn {{
            from {{ opacity: 0; transform: translateY(10px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        
        /* Loading indicators user-friendly */
        .stSpinner {{
            text-align: center;
            color: {LEUKOS_PRIMARY};
        }}
        
        /* Alert personalizzati */
        .stAlert {{
            border-radius: 8px;
            border: none;
            font-weight: 500;
        }}
        
        .stSuccess {{
            background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
            color: white;
        }}
        
        .stError {{
            background: linear-gradient(135deg, #dc3545 0%, #fd7e14 100%);
            color: white;
        }}
        
        .stWarning {{
            /* Ora usa le costanti esistenti (secondary/accent) aggiornate al blu fornito */
            background: linear-gradient(135deg, {LEUKOS_SECONDARY} 0%, {LEUKOS_ACCENT} 100%);
            color: white;
        }}

        /* KPI cards centralizzate */
        .kpi-card {{
            border-radius: 8px;
            padding: 1rem;
            margin: 0.5rem 0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            background: white;
            color: #333;
            border: 2px solid transparent;
        }}

        .kpi-positive {{
            background: linear-gradient(135deg, #e8f5e8 0%, #ffffff 100%);
            border-color: #28a745;
        }}

        .kpi-negative {{
            background: linear-gradient(135deg, #ffeaea 0%, #ffffff 100%);
            border-color: #dc3545;
        }}

        .kpi-neutral {{
            /* Ripristino: card neutro grigio per variazione 0 */
            background: #f5f5f5; /* grigio molto chiaro */
            border-color: #dcdcdc;
            color: #333;
        }}

        .kpi-title {{
            color: {LEUKOS_PRIMARY};
            margin: 0 0 0.5rem 0;
            font-size: 0.9rem;
        }}

        .kpi-delta {{
            font-weight: 700;
        }}

        .kpi-delta.positive {{ color: #28a745; }}
        .kpi-delta.negative {{ color: #dc3545; }}
    .kpi-delta.neutral {{ color: #6c757d; }}
        
        .stInfo {{
            background: linear-gradient(135deg, #17a2b8 0%, #6f42c1 100%);
            color: white;
        }}
        
        /* Dataframe personalizzato */
        .dataframe {{
            border: 1px solid #dee2e6;
            border-radius: 8px;
            overflow: hidden;
        }}
        
        /* Grafici */
        .plotly-graph-div {{
            border-radius: 8px;
            border: 1px solid #e9ecef;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        }}
        
        /* Status indicator */
        .status-connected {{
            background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
            color: white;
            padding: 0.5rem 1rem;
            border-radius: 20px;
            font-weight: 500;
            display: inline-block;
            margin: 1rem 0;
        }}
    </style>
    """, unsafe_allow_html=True)


def apply_unified_theme():
    """Compat: applica il tema unificato. Usa la CSS centralizzata in questo modulo."""
    # Riusa la funzione esistente che inietta il CSS principale
    apply_custom_css()


def get_brand_colors():
    """Restituisce un dizionario di colori utilizzabili dal resto dell'app."""
    return {
        'primary': LEUKOS_PRIMARY,
        'secondary': LEUKOS_SECONDARY,
        'accent': LEUKOS_ACCENT,
        'dark': LEUKOS_ACCENT,
        'light': '#f0f4f8',
        'accent_light': '#4A90E2',
        'success': '#28a745',
        'warning': '#D97706',
        'danger': '#dc3545',
        'neutral': '#6c757d'
    }


# Status thresholds (percentuali) usate per classificare gli invasi.
# Definitele qui in modo che possano essere riutilizzate dai moduli UI/report.
STATUS_THRESHOLDS = {
    # valore minimo per considerare "ottimale" (es. >= 80%)
    # aggiornate per usare le soglie: Ottimale >=75, Buono >=50, Attenzione >=25
    'ottimale': 75,
    'buono': 50,
    'attenzione': 25
}



def display_leukos_logo(width=120, fallback_text="💎 Leukòs Studio"):
    """Mostra il logo Leukòs Studio con fallback in caso di errore"""
    try:
        st.image("Assets/Leukos_logo_CL.png", width=width)
        return True
    except:
        st.markdown(f"**{fallback_text}**")
        return False

def display_main_header():
    """Mostra l'header principale con logo e branding"""
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        # Logo Leukòs Studio
        display_leukos_logo(width=120, fallback_text="💎")
    
    with col2:
        # Plain text header (no boxed container) as requested
        st.title("Dashboard Dighe - Monitoraggio Pubblico")
        st.write("Informazioni in tempo reale sui livelli degli invasi per i cittadini")
#        st.write(f"Sviluppato da {COMPANY_INFO['name']} | {COMPANY_INFO['copyright']}")
    
    with col3:
        # Spazio per bilanciare il layout
        st.markdown("")

def display_sidebar():
    """Configura la sidebar con logo e informazioni"""
    with st.sidebar:
        # Logo Leukòs Studio nella sidebar
        display_leukos_logo(width=150, fallback_text="💎 **Leukòs Studio**")
        
        st.markdown(f"""
        ### 🏛️ Dashboard Pubblica Invasi
        
        📊 **Per i cittadini:**
        - Dati ufficiali in tempo reale
        - Monitoraggio trasparente
        - Informazioni sempre aggiornate
        
        🔄 **Aggiornamento automatico:**
        - Dati refreshati ogni notte
        - Cache ottimizzata per velocità
        - Sistema ad alte performance
        """)

def display_footer():
    """Mostra il footer con branding Leukòs"""
    st.markdown(f"""
    <div style="
        margin-top: 3rem !important; 
        padding: 2rem !important; 
        background: linear-gradient(135deg, #2e5090 0%, #1c3a6b 100%) !important; 
        color: white !important; 
        text-align: center !important; 
        border-radius: 12px !important; 
        font-size: 0.9rem !important;
        box-shadow: 0 8px 24px rgba(30, 58, 107, 0.18) !important;
        position: relative !important;
        z-index: 1000 !important;
        width: 100% !important;
        display: block !important;
    ">
        <strong style="color: white !important;">🏛️ Servizio Pubblico di Monitoraggio Invasi</strong><br>
        <span style="color: white !important;">Dashboard sviluppata da <strong>{COMPANY_INFO['name']}</strong> | {COMPANY_INFO['copyright']}</span><br>
        <em style="color: rgba(255,255,255,0.9) !important;">{COMPANY_INFO['tagline']}</em>
    </div>
    """, unsafe_allow_html=True)
