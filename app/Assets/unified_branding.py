"""
Sistema di Branding Unificato - Leukòs Studio
Dashboard Dighe - Tema Blu Personalizzato

Combina:
- Informazioni aziendali Leukòs Studio
- Tema colori blu personalizzato per UI
- CSS completo per tutti i componenti Streamlit
"""

import pandas as pd

import streamlit as st

# Deprecation compatibility: re-export minimal helpers from modules.config
import warnings
try:
    from modules.config import apply_unified_theme as _apply_unified_theme_impl, get_brand_colors as _get_brand_colors_impl
    warnings.warn(
        "app.Assets.unified_branding is deprecated and will be removed in a future release. "
        "Import from modules.config instead.",
        DeprecationWarning,
    )
except Exception:
    # If modules.config is not available, fall back to no-op implementations
    def _apply_unified_theme_impl():
        return None

    def _get_brand_colors_impl():
        return {
            'primary': '#2e5090',
            'secondary': '#4A90E2',
            'dark': '#1c3a6b',
            'light': '#f0f4f8',
            'accent': '#4A90E2'
        }

# Public wrappers (preserve original API)
def apply_unified_theme(*args, **kwargs):
    """Compatibility wrapper — calls modules.config.apply_unified_theme and emits a deprecation warning."""
    warnings.warn(
        "apply_unified_theme from Assets.unified_branding is deprecated; use modules.config.apply_unified_theme",
        DeprecationWarning,
    )
    return _apply_unified_theme_impl(*args, **kwargs)


def get_brand_colors(*args, **kwargs):
    """Compatibility wrapper — calls modules.config.get_brand_colors and emits a deprecation warning."""
    warnings.warn(
        "get_brand_colors from Assets.unified_branding is deprecated; use modules.config.get_brand_colors",
        DeprecationWarning,
    )
    return _get_brand_colors_impl(*args, **kwargs)

# === CONFIGURAZIONE BRANDING ===

LEUKOS_BRANDING = {
    'colors': {
        # Tema blu istituzionale dominante - ispirato all'acqua
        'primary': '#2e5090',           # Blu istituzionale principale
        'secondary': '#1c3a6b',         # Blu più scuro per contrasto
        'dark': '#1c3a6b',              # Alias per secondary - blu scuro
        'accent': '#4A90E2',            # Blu accento più vivace
        'light': '#f0f4f8',             # Sfondo secondario blu molto tenue
        'border': '#E1E8F0',            # Grigio-blu per bordi
        
        # Varianti blu per diversi usi
        'blue_primary': '#2e5090',      
        'blue_secondary': '#1c3a6b',    
        'blue_accent': '#4A90E2',       
        'blue_hover': '#3A5BA0',        
        'blue_light': 'rgba(46, 80, 144, 0.08)',     
        'blue_border': 'rgba(46, 80, 144, 0.25)',    
        'blue_gradient': 'linear-gradient(135deg, #2e5090 0%, #1c3a6b 100%)',
        
        # Colori Leukòs Studio (solo per footer/credits)
        'leukos_subtle': '#8B9DC3',     # Oro molto attenuato in tonalità blu
        'leukos_secondary': '#A8B5D1',  
        'leukos_accent': '#6B7FA3',
        
        # Colori funzionali istituzionali
        'success': '#2D7D4A',           # Verde istituzionale
        'warning': '#D97706',           # Arancione sobrio
        'danger': '#B91C1C',            # Rosso istituzionale
        'info': '#2e5090',              # Usa il blu principale
        'neutral': '#64748B',           # Grigio neutro
        'muted': '#94A3B8'              # Grigio attenuato
    },
    'company': {
        'name': 'Leukòs Studio',
        'project': 'Sistema di Monitoraggio Pubblico Invasi',
        'institution': 'Ente Pubblico per la Gestione delle Risorse Idriche'
    },
    'copyright': '© 2025 Leukòs Studio. Tutti i diritti riservati.',
    'tagline': 'Monitoraggio Professionale delle Risorse Idriche',
    'contact': {
        'email': 'info@leukos-studio.com',
        'website': 'www.leukos-studio.com'
    }
}

# === CSS UNIFICATO CON TEMA BLU ===

UNIFIED_CSS = """
<style>
    /* === VARIABILI CSS ISTITUZIONALI === */
    :root {
        /* Palette blu istituzionale dominante */
        --primary: #2e5090;
        --secondary: #1c3a6b;
        --accent: #4A90E2;
        --light: #f0f4f8;
        --border: #E1E8F0;
        
        /* Varianti blu specifiche */
        --blue-primary: #2e5090;
        --blue-secondary: #1c3a6b;
        --blue-accent: #4A90E2;
        --blue-hover: #3A5BA0;
        --blue-light: rgba(46, 80, 144, 0.08);
        --blue-border: rgba(46, 80, 144, 0.25);
        --blue-gradient: linear-gradient(135deg, #2e5090 0%, #1c3a6b 100%);
        --blue-gradient-light: linear-gradient(135deg, #f0f4f8 0%, #E1E8F0 100%);
        
        /* Colori funzionali istituzionali */
        --success: #2D7D4A;
        --warning: #D97706;
        --danger: #B91C1C;
        --info: var(--primary);
        --neutral: #64748B;
        --muted: #94A3B8;
        
        /* Leukòs attenuato (solo per credits) */
        --leukos-subtle: #8B9DC3;
        
        /* Geometria istituzionale */
        --border-radius: 6px;
        --border-radius-large: 12px;
        --shadow: 0 1px 3px rgba(30, 58, 107, 0.12);
        --shadow-medium: 0 4px 12px rgba(30, 58, 107, 0.15);
        --shadow-large: 0 8px 24px rgba(30, 58, 107, 0.18);
        --transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
        
        /* Tipografia istituzionale */
        --font-weight-normal: 400;
        --font-weight-medium: 500;
        --font-weight-semibold: 600;
        --font-weight-bold: 700;
    }
    
    /* === LAYOUT ISTITUZIONALE === */
    
    /* Container principale con eleganza sobria */
    .main .block-container {
        animation: fadeInUp 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        padding: 2rem 1rem;
        max-width: 1200px;
        background: var(--light);
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(24px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    /* Header istituzionale */
    .institutional-header {
        background: var(--blue-gradient);
        color: white;
        padding: 2.5rem 2rem;
        border-radius: var(--border-radius-large);
        margin-bottom: 2rem;
        text-align: center;
        box-shadow: var(--shadow-large);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    /* Forza colore bianco per titoli nell'header */
    .main-header h1,
    .main-header h2,
    .main-header h3,
    .main-header h4,
    .main-header h5,
    .main-header h6 {
        color: white !important;
        text-shadow: 0 1px 3px rgba(0,0,0,0.3) !important;
    }
    
    /* Footer visibilità garantita */
    .leukos-footer {
        margin-top: 4rem !important;
        padding: 2rem 0 !important;
        border-top: 1px solid var(--border) !important;
        text-align: center !important;
        background: var(--light) !important;
        position: relative !important;
        z-index: 100 !important;
    }
    
    /* === CONTROLLI FORM ISTITUZIONALI === */
    
    /* Selectbox con stile istituzionale */
    .stSelectbox > div > div {
        border: 1px solid var(--border) !important;
        border-radius: var(--border-radius) !important;
        transition: var(--transition) !important;
        background: white !important;
        box-shadow: var(--shadow) !important;
        font-weight: var(--font-weight-medium) !important;
    }
    
    .stSelectbox > div > div:focus-within {
        border-color: var(--primary) !important;
        box-shadow: 0 0 0 3px var(--blue-light), var(--shadow-medium) !important;
    }
    
    .stSelectbox > div > div:hover {
        border-color: var(--blue-accent) !important;
        transform: translateY(-1px);
    }
    
    /* Slider con eleganza istituzionale */
    .stSlider > div > div > div > div {
        background: var(--blue-gradient) !important;
        transition: var(--transition) !important;
        box-shadow: var(--shadow) !important;
    }
    
    .stSlider > div > div > div > div:hover {
        transform: scale(1.08);
        box-shadow: var(--shadow-medium) !important;
    }
    
    .stSlider > div > div > div {
        background: var(--border) !important;
        border-radius: 8px !important;
    }
    
    /* Checkbox istituzionale */
    .stCheckbox > label > div[data-testid="stCheckbox"] > div {
        border: 2px solid var(--border) !important;
        border-radius: var(--border-radius) !important;
        transition: var(--transition) !important;
        background: white !important;
    }
    
    .stCheckbox > label > div[data-testid="stCheckbox"] > div[data-checkstate="true"] {
        background: var(--blue-gradient) !important;
        border-color: var(--primary) !important;
        box-shadow: var(--shadow) !important;
    }
    
    .stCheckbox > label > div[data-testid="stCheckbox"] > div:hover {
        border-color: var(--blue-accent) !important;
        transform: scale(1.05);
    }
    
    /* Input testuali professionali */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input {
        border: 1px solid var(--border) !important;
        border-radius: var(--border-radius) !important;
        transition: var(--transition) !important;
        background: white !important;
        font-weight: var(--font-weight-medium) !important;
        box-shadow: var(--shadow) !important;
    }
    
    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus {
        border-color: var(--primary) !important;
        box-shadow: 0 0 0 3px var(--blue-light), var(--shadow-medium) !important;
        outline: none !important;
    }
    
    /* === BOTTONI ISTITUZIONALI === */
    
    /* Bottoni standard sobri */
    .stButton > button {
        border: 1px solid var(--primary) !important;
        color: var(--primary) !important;
        background: white !important;
        border-radius: var(--border-radius) !important;
        transition: var(--transition) !important;
        font-weight: var(--font-weight-semibold) !important;
        padding: 0.5rem 1.5rem !important;
        box-shadow: var(--shadow) !important;
        text-transform: uppercase !important;
        font-size: 0.875rem !important;
        letter-spacing: 0.5px !important;
    }
    
    .stButton > button:hover {
        background: var(--blue-light) !important;
        border-color: var(--blue-accent) !important;
        color: var(--secondary) !important;
        transform: translateY(-2px);
        box-shadow: var(--shadow-medium);
    }
    
    .stButton > button:focus {
        box-shadow: 0 0 0 3px var(--blue-light), var(--shadow-medium) !important;
        outline: none !important;
    }
    
    /* Bottoni primari eleganti */
    .stButton > button[kind="primary"] {
        background: var(--blue-gradient) !important;
        border: none !important;
        color: white !important;
        box-shadow: var(--shadow-medium) !important;
    }
    
    .stButton > button[kind="primary"]:hover {
        background: var(--secondary) !important;
        transform: translateY(-3px);
        box-shadow: var(--shadow-large);
    }
    
    /* === NAVIGAZIONE ISTITUZIONALE === */
    
    /* Tabs eleganti e professionali */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
        background: var(--light);
        padding: 4px;
        border-radius: var(--border-radius);
        border: 1px solid var(--border);
    }
    
    .stTabs [data-baseweb="tab"] {
        color: var(--neutral) !important;
        border-radius: var(--border-radius) !important;
        transition: var(--transition) !important;
        padding: 12px 24px !important;
        font-weight: var(--font-weight-medium) !important;
        margin: 0 !important;
        border: none !important;
        background: transparent !important;
    }
    
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        color: white !important;
        background: var(--blue-gradient) !important;
        font-weight: var(--font-weight-semibold) !important;
        box-shadow: var(--shadow) !important;
    }
    
    .stTabs [data-baseweb="tab"]:hover:not([aria-selected="true"]) {
        color: var(--primary) !important;
        background: white !important;
        box-shadow: var(--shadow) !important;
    }
    
    /* Sidebar istituzionale */
    .css-1d391kg, .css-1cypcdb {
        border-right: 3px solid var(--border) !important;
        background: var(--light) !important;
    }
    
    /* === CONTENUTO ISTITUZIONALE === */
    
    /* Metric cards istituzionali */
    [data-testid="metric-container"] {
        border: 1px solid var(--border) !important;
        border-radius: var(--border-radius) !important;
        padding: 2rem !important;
        background: white !important;
        transition: var(--transition) !important;
        position: relative !important;
        overflow: hidden !important;
        box-shadow: var(--shadow) !important;
    }
    
    [data-testid="metric-container"]:hover {
        border-color: var(--primary) !important;
        transform: translateY(-4px) !important;
        box-shadow: var(--shadow-large) !important;
    }
    
    [data-testid="metric-container"]::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 4px;
        height: 100%;
        background: var(--blue-gradient);
    }
    
    [data-testid="metric-container"] [data-testid="metric-value"] {
        color: var(--primary) !important;
        font-weight: var(--font-weight-bold) !important;
        font-size: 2rem !important;
    }
    
    [data-testid="metric-container"] [data-testid="metric-label"] {
        color: var(--neutral) !important;
        font-weight: var(--font-weight-semibold) !important;
        text-transform: uppercase !important;
        font-size: 0.875rem !important;
        letter-spacing: 0.5px !important;
    }
    
    /* Expander elegante */
    .streamlit-expanderHeader {
        border: 1px solid var(--border) !important;
        border-radius: var(--border-radius) !important;
        transition: var(--transition) !important;
        background: white !important;
        box-shadow: var(--shadow) !important;
        font-weight: var(--font-weight-semibold) !important;
    }
    
    .streamlit-expanderHeader:hover {
        background: var(--light) !important;
        border-color: var(--primary) !important;
        transform: translateY(-1px);
        box-shadow: var(--shadow-medium) !important;
    }
    
    /* DataFrame professionale */
    .stDataFrame {
        border: 1px solid var(--border) !important;
        border-radius: var(--border-radius) !important;
        overflow: hidden !important;
        box-shadow: var(--shadow) !important;
        background: white !important;
    }
    
    .stDataFrame table {
        border-collapse: collapse !important;
        width: 100% !important;
    }
    
    .stDataFrame th {
        background: var(--blue-gradient) !important;
        color: white !important;
        font-weight: var(--font-weight-semibold) !important;
        padding: 1rem !important;
        text-transform: uppercase !important;
        font-size: 0.875rem !important;
        letter-spacing: 0.5px !important;
    }
    
    .stDataFrame td {
        padding: 0.75rem 1rem !important;
        border-bottom: 1px solid var(--border) !important;
    }
    
    .stDataFrame tr:hover {
        background: var(--light) !important;
    }
    
    .stDataFrame tr:nth-child(even) {
        background: rgba(247, 249, 252, 0.5) !important;
    }
    
    /* Progress bar istituzionale */
    .stProgress > div > div > div {
        background: var(--blue-gradient) !important;
        border-radius: 10px !important;
        box-shadow: var(--shadow) !important;
    }
    
    .stProgress > div > div {
        background: var(--border) !important;
        border-radius: 10px !important;
    }
    
    /* === ALERT E MESSAGGI ISTITUZIONALI === */
    
    .stAlert {
        border-left: 4px solid var(--primary) !important;
        border-radius: var(--border-radius) !important;
        background: white !important;
        box-shadow: var(--shadow) !important;
        padding: 1rem 1.5rem !important;
    }
    
    .stSuccess {
        border-left-color: var(--success) !important;
        background: rgba(45, 125, 74, 0.05) !important;
    }
    
    .stWarning {
        border-left-color: var(--warning) !important;
        background: rgba(217, 119, 6, 0.05) !important;
    }
    
    .stError {
        border-left-color: var(--danger) !important;
        background: rgba(185, 28, 28, 0.05) !important;
    }
    
    .stInfo {
        border-left-color: var(--primary) !important;
        background: var(--blue-light) !important;
    }
    
    /* === TIPOGRAFIA ISTITUZIONALE === */
    
    /* Titoli con gerarchia professionale */
    h1, h2, h3, h4, h5, h6 {
        color: var(--primary) !important;
        font-weight: var(--font-weight-semibold) !important;
        letter-spacing: -0.025em !important;
        line-height: 1.2 !important;
    }
    
    h1 {
        font-size: 2.25rem !important;
        font-weight: var(--font-weight-bold) !important;
    }
    
    h2 {
        font-size: 1.875rem !important;
    }
    
    h3 {
        font-size: 1.5rem !important;
    }
    
    /* Link istituzionali */
    a {
        color: var(--primary) !important;
        text-decoration: none !important;
        transition: var(--transition) !important;
        font-weight: var(--font-weight-medium) !important;
    }
    
    a:hover {
        color: var(--blue-accent) !important;
        text-decoration: underline !important;
    }
    
    /* Code blocks eleganti */
    .stCode {
        border-left: 3px solid var(--primary) !important;
        background: var(--light) !important;
        border-radius: var(--border-radius) !important;
        padding: 1rem !important;
        box-shadow: var(--shadow) !important;
    }
    
    /* === ELEMENTI SPECIFICI DECK.GL === */
    
    /* Container controlli mappa professionale */
    .map-controls {
        background: white !important;
        border: 1px solid var(--border) !important;
        border-radius: var(--border-radius-large) !important;
        padding: 2rem !important;
        margin-bottom: 1.5rem !important;
        box-shadow: var(--shadow-medium) !important;
        backdrop-filter: blur(10px) !important;
    }
    
    .map-controls h3 {
        margin-top: 0 !important;
        margin-bottom: 1.5rem !important;
        color: var(--primary) !important;
        border-bottom: 2px solid var(--border) !important;
        padding-bottom: 0.5rem !important;
    }
    
    /* Container statistiche elegante */
    .stats-container {
        background: white !important;
        border: 1px solid var(--border) !important;
        border-radius: var(--border-radius-large) !important;
        padding: 2.5rem !important;
        margin-top: 1.5rem !important;
        box-shadow: var(--shadow-medium) !important;
    }
    
    .stats-container h3 {
        margin-top: 0 !important;
        margin-bottom: 1.5rem !important;
        color: var(--primary) !important;
        text-align: center !important;
    }
    
    /* === SCROLLBAR ISTITUZIONALE === */
    
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: var(--light);
        border-radius: 6px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: var(--primary);
        border-radius: 6px;
        transition: var(--transition);
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: var(--secondary);
    }
    
    /* === RESPONSIVE ISTITUZIONALE === */
    
    @media (max-width: 768px) {
        .main .block-container {
            padding: 1rem 0.5rem !important;
        }
        
        [data-testid="metric-container"] {
            margin-bottom: 1rem !important;
            padding: 1.5rem !important;
        }
        
        .stColumns > div {
            margin-bottom: 1rem !important;
        }
        
        .map-controls {
            padding: 1.5rem !important;
        }
        
        .stats-container {
            padding: 2rem !important;
        }
        
        h1 {
            font-size: 1.875rem !important;
        }
        
        h2 {
            font-size: 1.5rem !important;
        }
    }
    
    /* === FOOTER LEUKÒS DISCRETO === */
    
    .leukos-footer {
        margin-top: 4rem;
        padding: 2rem 0;
        border-top: 1px solid var(--border);
        text-align: center;
        background: var(--light);
    }
    
    .leukos-footer .company-name {
        color: var(--leukos-subtle);
        font-weight: var(--font-weight-medium);
        font-size: 0.875rem;
    }
    
    .leukos-footer .tagline {
        color: var(--neutral);
        font-style: italic;
        margin: 0.5rem 0;
        font-size: 0.75rem;
    }
    
    .leukos-footer .copyright {
        color: var(--muted);
        font-size: 0.75rem;
    }
    
    /* === ANIMAZIONI PROFESSIONALI === */
    
    /* Transizione fluida per elementi interattivi */
    .stSelectbox, .stSlider, .stCheckbox, .stButton, .stTextInput, .stNumberInput,
    [data-testid="metric-container"], .streamlit-expanderHeader {
        transition: var(--transition) !important;
    }
    
    /* Focus ring elegante */
    .stButton > button:focus,
    .stSelectbox > div > div:focus-within,
    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus {
        outline: 2px solid var(--blue-accent) !important;
        outline-offset: 2px !important;
    }
    
    /* Hover states uniformi */
    .stButton > button:hover,
    .stSelectbox > div > div:hover,
    [data-testid="metric-container"]:hover,
    .streamlit-expanderHeader:hover {
        cursor: pointer;
    }
    
    /* === OTTIMIZZAZIONI PERFORMANCE === */
    
    /* Accelerazione hardware per animazioni fluide */
    .stButton > button,
    [data-testid="metric-container"],
    .stPlotlyChart,
    .streamlit-expanderHeader {
        will-change: transform, opacity;
        transform: translateZ(0); /* Força GPU rendering */
    }
    
    /* Ottimizzazione rendering per large datasets */
    .stDataFrame {
        contain: layout style paint;
        transform: translateZ(0);
    }
    
    /* Smooth scrolling per navigazione fluida */
    html {
        scroll-behavior: smooth;
    }
    
    /* Prevenzione flash di contenuto non stilizzato */
    .stApp {
        opacity: 1;
        transition: opacity 0.3s ease-in-out;
    }
    
    /* Touch-friendly su mobile */
    @media (max-width: 768px) {
        .stButton > button {
            min-height: 44px; /* Standard touch target size */
            padding: 0.75rem 1.5rem !important;
        }
        
        .stSelectbox > div > div,
        .stSlider > div {
            min-height: 44px !important;
        }
        
        /* Ottimizzazione scroll su mobile */
        .main .block-container {
            -webkit-overflow-scrolling: touch;
        }
    }
</style>
"""

# === FUNZIONI DI UTILITÀ ===

def apply_unified_theme():
    """Applica il tema unificato Leukòs Studio con accenti blu"""
    st.markdown(UNIFIED_CSS, unsafe_allow_html=True)

def get_brand_colors():
    """Restituisce i colori del brand per uso programmatico"""
    return LEUKOS_BRANDING['colors']

def render_leukos_footer():
    """Renderizza il footer Leukòs Studio"""
    st.markdown(f"""
    <div class="leukos-footer">
        <div class="company-name">{LEUKOS_BRANDING['company']['name']}</div>
        <div class="tagline">{LEUKOS_BRANDING['tagline']}</div>
        <div class="copyright">{LEUKOS_BRANDING['copyright']}</div>
    </div>
    """, unsafe_allow_html=True)

def render_project_header(title="Sistema di Monitoraggio Pubblico Invasi"):
    """Renderizza l'header del progetto con branding istituzionale"""
    st.markdown(f"""
    <div class="institutional-header">
        <h1 style="color: white !important; margin: 0 0 0.5rem 0; font-weight: 700;">💧 {title}</h1>
        <p style="margin: 0; opacity: 0.9; font-size: 1.1rem; font-weight: 500;">
            Monitoraggio Professionale delle Risorse Idriche
        </p>
        <p style="margin: 0.5rem 0 0 0; opacity: 0.7; font-size: 0.875rem;">
            Powered by <strong>{LEUKOS_BRANDING['company']['name']}</strong>
        </p>
    </div>
    """, unsafe_allow_html=True)

def get_company_info():
    """Restituisce le informazioni aziendali"""
    return LEUKOS_BRANDING['company']

def get_contact_info():
    """Restituisce le informazioni di contatto"""
    return LEUKOS_BRANDING['contact']

# === CONFIGURAZIONI PER PLOTLY ISTITUZIONALE === 

def get_plotly_theme():
    """Restituisce la configurazione tema istituzionale per grafici Plotly"""
    return {
        'layout': {
            'colorway': [
                LEUKOS_BRANDING['colors']['primary'],
                LEUKOS_BRANDING['colors']['blue_accent'],
                LEUKOS_BRANDING['colors']['secondary'],
                LEUKOS_BRANDING['colors']['success'],
                LEUKOS_BRANDING['colors']['warning'],
                LEUKOS_BRANDING['colors']['danger']
            ],
            'font': {
                'color': LEUKOS_BRANDING['colors']['primary'],
                'family': 'system-ui, -apple-system, sans-serif',
                'size': 14
            },
            'paper_bgcolor': 'rgba(0,0,0,0)',
            'plot_bgcolor': 'rgba(0,0,0,0)',
            'showlegend': True,
            'legend': {
                'bgcolor': 'rgba(255,255,255,0.9)',
                'bordercolor': LEUKOS_BRANDING['colors']['border'],
                'borderwidth': 1
            }
        }
    }

# === CONFIGURAZIONI PER DECK.GL ISTITUZIONALE ===

def get_deckgl_style_config():
    """Restituisce le configurazioni di stile istituzionali per Deck.gl"""
    return {
        'tooltip_style': {
            'backgroundColor': LEUKOS_BRANDING['colors']['primary'],
            'color': 'white',
            'padding': '16px',
            'borderRadius': '8px',
            'fontSize': '14px',
            'fontWeight': '500',
            'boxShadow': '0 8px 24px rgba(30, 58, 107, 0.25)',
            'border': f'1px solid {LEUKOS_BRANDING["colors"]["blue_accent"]}',
            'fontFamily': 'system-ui, -apple-system, sans-serif'
        },
        'control_panel_style': {
            'backgroundColor': 'white',
            'border': f'1px solid {LEUKOS_BRANDING["colors"]["border"]}',
            'borderRadius': '12px',
            'backdropFilter': 'blur(10px)',
            'boxShadow': '0 4px 12px rgba(30, 58, 107, 0.15)'
        },
        'institutional_colors': {
            'primary': LEUKOS_BRANDING['colors']['primary'],
            'secondary': LEUKOS_BRANDING['colors']['secondary'],
            'accent': LEUKOS_BRANDING['colors']['blue_accent'],
            'success': LEUKOS_BRANDING['colors']['success'],
            'warning': LEUKOS_BRANDING['colors']['warning'],
            'danger': LEUKOS_BRANDING['colors']['danger']
        }
    }

# === CONFIGURAZIONE TEMA STREAMLIT ===

def get_streamlit_theme_config():
    """Restituisce la configurazione del tema per Streamlit config.toml"""
    return {
        'primaryColor': LEUKOS_BRANDING['colors']['primary'],           # #2e5090 - Blu principale
        'backgroundColor': '#FFFFFF',                                    # Bianco per lo sfondo
        'secondaryBackgroundColor': LEUKOS_BRANDING['colors']['light'],  # #f0f4f8 - Blu molto chiaro
        'textColor': LEUKOS_BRANDING['colors']['secondary'],             # #1c3a6b - Blu scuro per testo
        'font': 'sans serif'
    }

def generate_streamlit_config():
    """Genera il file .streamlit/config.toml con il nostro tema"""
    theme = get_streamlit_theme_config()
    config = f"""
[theme]
primaryColor = "{theme['primaryColor']}"
backgroundColor = "{theme['backgroundColor']}"
secondaryBackgroundColor = "{theme['secondaryBackgroundColor']}"
textColor = "{theme['textColor']}"
font = "{theme['font']}"

[server]
headless = true
enableCORS = false
enableXsrfProtection = false

[browser]
gatherUsageStats = false
"""
    return config

def apply_streamlit_theme():
    """Applica il tema Streamlit programmaticamente"""
    import os
    
    # Crea la directory .streamlit se non existe
    streamlit_dir = ".streamlit"
    if not os.path.exists(streamlit_dir):
        os.makedirs(streamlit_dir)
    
    # Scrive il file config.toml
    config_path = os.path.join(streamlit_dir, "config.toml")
    with open(config_path, "w") as f:
        f.write(generate_streamlit_config())
    
    print(f"✅ Tema Streamlit applicato in {config_path}")

def display_theme_colors():
    """Mostra i colori del tema per debug"""
    colors = get_brand_colors()
    st.markdown("### 🎨 Palette Colori Istituzionale")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Colori Primari**")
        for key, value in colors.items():
            if 'primary' in key or 'secondary' in key or 'accent' in key:
                st.markdown(f"""
                <div style="
                    background: {value}; 
                    color: white; 
                    padding: 8px; 
                    margin: 4px 0; 
                    border-radius: 4px;
                    font-weight: 600;
                    text-align: center;
                ">
                    {key.upper()}<br><small>{value}</small>
                </div>
                """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("**Colori Funzionali**")
        for key, value in colors.items():
            if key in ['success', 'warning', 'danger', 'info']:
                st.markdown(f"""
                <div style="
                    background: {value}; 
                    color: white; 
                    padding: 8px; 
                    margin: 4px 0; 
                    border-radius: 4px;
                    font-weight: 600;
                    text-align: center;
                ">
                    {key.upper()}<br><small>{value}</small>
                </div>
                """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("**Colori Neutri**")
        for key, value in colors.items():
            if key in ['neutral', 'muted', 'light', 'border']:
                st.markdown(f"""
                <div style="
                    background: {value}; 
                    color: {colors['primary']}; 
                    padding: 8px; 
                    margin: 4px 0; 
                    border-radius: 4px;
                    border: 1px solid {colors['border']};
                    font-weight: 600;
                    text-align: center;
                ">
                    {key.upper()}<br><small>{value}</small>
                </div>
                """, unsafe_allow_html=True)

def optimize_dataframe_for_display(df, max_rows=1000):
    """
    Ottimizza un DataFrame per il display migliorando le performance
    
    Args:
        df: DataFrame da ottimizzare
        max_rows: Numero massimo di righe da mostrare
        
    Returns:
        DataFrame ottimizzato per performance di rendering
    """
    if df is None or df.empty:
        return df
    
    # Limita il numero di righe se necessario
    if len(df) > max_rows:
        df = df.head(max_rows)
    
    # Ottimizza i tipi di dato per ridurre memoria
    for col in df.columns:
        if df[col].dtype == 'object':
            # Prova a convertire stringhe numeriche in numeric
            df[col] = pd.to_numeric(df[col], errors='ignore', downcast='integer')
        elif df[col].dtype in ['int64', 'int32']:
            # Downcast interi per risparmiare memoria
            df[col] = pd.to_numeric(df[col], downcast='integer')
        elif df[col].dtype in ['float64', 'float32']:
            # Downcast float per risparmiare memoria  
            df[col] = pd.to_numeric(df[col], downcast='float')
    
    return df

def enable_performance_mode():
    """Abilita modalità performance per app con grandi dataset"""
    import streamlit as st
    
    # Ottimizzazioni session state
    if 'performance_mode' not in st.session_state:
        st.session_state.performance_mode = True
        
        # Configurazioni performance
        st.session_state.setdefault('df_display_limit', 1000)
        st.session_state.setdefault('chart_animation', False)
        st.session_state.setdefault('lazy_loading', True)
    
    return st.session_state.performance_mode
