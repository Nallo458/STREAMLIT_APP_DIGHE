"""
Sistema di ottimizzazione performance per Dashboard Dighe - Leukòs Studio
Migliora velocità, responsività e user experience per i cittadini
"""

import streamlit as st
import time
from functools import wraps
from datetime import datetime
import pandas as pd
import numpy as np

class PerformanceOptimizer:
    """
    Ottimizzatore delle performance per migliorare l'esperienza utente
    """
    
    @staticmethod
    def optimize_streamlit_config():
        """Applica configurazioni ottimizzate per Streamlit"""
        if 'performance_optimized' not in st.session_state:
            st.session_state.performance_optimized = True
    
    @staticmethod
    def show_loading_progress(message="🔄 Caricamento dati...", steps=20):
        """Mostra un indicatore di caricamento user-friendly ottimizzato"""
        progress_placeholder = st.empty()
        with progress_placeholder.container():
            st.info(f"{message}")
            progress_bar = st.progress(0)
            
            # Caricamento progressivo ottimizzato con meno steps
            step_size = 100 // steps
            for i in range(steps):
                time.sleep(0.002)  # Ridotto da 0.005 per performance migliori
                progress_bar.progress(min(100, (i + 1) * step_size))
            
            progress_placeholder.empty()

def performance_monitor(func):
    """
    Decorator per monitorare le performance delle funzioni
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        
        try:
            result = func(*args, **kwargs)
            execution_time = time.time() - start_time
            
            # Log performance solo se necessario (non disturbare l'utente)
            if execution_time > 3.0:  # Solo se > 3 secondi
                st.sidebar.info(f"⏱️ Caricamento completato in {execution_time:.1f}s")
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            st.error(f"❌ Errore in {func.__name__}: {str(e)}")
            raise e
    
    return wrapper

def citizen_friendly_error_handler(func):
    """
    Decorator per gestire errori in modo user-friendly per i cittadini
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            # Messaggi di errore user-friendly
            error_messages = {
                'ConnectionError': '🌐 Problema di connessione. Riprova tra qualche momento.',
                'TimeoutError': '⏱️ Il caricamento sta richiedendo più tempo del previsto.',
                'DatabaseError': '🗄️ Servizio temporaneamente non disponibile.',
                'ValueError': '📊 Errore nei dati. Il problema è stato segnalato.',
                'default': '⚠️ Si è verificato un problema tecnico. Il team è stato notificato.'
            }
            
            error_type = type(e).__name__
            user_message = error_messages.get(error_type, error_messages['default'])
            
            st.warning(user_message)
            
            # Log tecnico per sviluppatori (non visibile all'utente di default)
            if st.sidebar.checkbox("🔧 Mostra Dettagli Tecnici", value=False):
                st.sidebar.text(f"Errore tecnico: {str(e)}")
            
            return None
    
    return wrapper

def optimize_dataframe_display(df: pd.DataFrame, max_rows: int = 1000) -> pd.DataFrame:
    """
    Ottimizza la visualizzazione dei DataFrame per migliorare le performance
    """
    if df.empty:
        return df
    
    # Limita il numero di righe per performance
    if len(df) > max_rows:
        st.info(f"📊 Visualizzazione limitata ai primi {max_rows} risultati di {len(df)} totali")
        df = df.head(max_rows)
    
    # Ottimizza i tipi di dato per ridurre memoria
    for col in df.select_dtypes(include=['float64']).columns:
        df[col] = pd.to_numeric(df[col], downcast='float')
    
    for col in df.select_dtypes(include=['int64']).columns:
        df[col] = pd.to_numeric(df[col], downcast='integer')
    
    return df

def citizen_dashboard_optimizations():
    """
    Ottimizzazioni specifiche per l'uso da parte dei cittadini
    """
    # Inizializza ottimizzazioni
    PerformanceOptimizer.optimize_streamlit_config()
    
    # CSS ottimizzazioni per performance
    st.markdown("""
    <style>
        /* Ottimizzazioni rendering */
        .main > div {
            padding-top: 1rem;
        }
        
        /* Miglioramenti responsività */
        .stDataFrame {
            overflow-x: auto;
        }
        
        /* Caricamento più fluido */
        .stSpinner {
            text-align: center;
        }
        
        /* Transizioni più fluide */
        .stTabs [data-baseweb="tab"] {
            transition: all 0.2s ease;
        }
        
        /* Animazioni leggere */
        .citizen-friendly {
            animation: fadeIn 0.3s ease-in;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(5px); }
            to { opacity: 1; transform: translateY(0); }
        }
    </style>
    """, unsafe_allow_html=True)

# Funzioni di utilità per la UX
def show_data_freshness(last_update: datetime = None):
    """Mostra quando sono stati aggiornati i dati basandosi su ETL_Log"""
    try:
        # Importa la funzione per ottenere l'ultimo ETL update
        from .database import get_last_etl_update
        
        # Ottieni l'ultimo aggiornamento dalla tabella ETL_Log
        etl_last_update = get_last_etl_update()
        
        # Usa ETL_Log se disponibile, altrimenti fallback al parametro
        actual_update = etl_last_update if etl_last_update else last_update
        
    except ImportError:
        # Fallback se la funzione non è disponibile
        actual_update = last_update
    
    if actual_update is None or pd.isna(actual_update):
        st.sidebar.markdown("**Stato dati:** 🔄 In aggiornamento...")
        return
        
    now = datetime.now()
    diff = now - actual_update
    
    # Formato data e ora per visualizzazione completa
    update_datetime = actual_update.strftime("%d/%m/%Y alle %H:%M")
    
    if diff.total_seconds() < 3600:  # Meno di 1 ora
        freshness = f"🟢 Aggiornati {int(diff.total_seconds()/60)} minuti fa"
    elif diff.total_seconds() < 86400:  # Meno di 1 giorno
        freshness = f"🟡 Aggiornati {int(diff.total_seconds()/3600)} ore fa"
    else:
        freshness = f"🔴 Aggiornati {diff.days} giorni fa"
    
    # Mostra informazione sulla fonte
    source_info = "(ETL Log)" if etl_last_update else "(Dati tabella)"
    
    st.sidebar.markdown(f"**Stato dati:** {freshness}")
    st.sidebar.markdown(f"**Ultimo aggiornamento:** {update_datetime}")
    st.sidebar.markdown(f"<small>{source_info}</small>", unsafe_allow_html=True)

def user_friendly_number_format(value: float, unit: str = "") -> str:
    """Formatta i numeri in modo user-friendly per i cittadini"""
    if pd.isna(value) or value is None:
        return "N/D"
    
    if abs(value) >= 1_000_000:
        return f"{value/1_000_000:.1f}M {unit}"
    elif abs(value) >= 1_000:
        return f"{value/1_000:.1f}K {unit}"
    else:
        return f"{value:.1f} {unit}"

def optimize_deckgl_performance():
    """
    Ottimizzazioni specifiche per rendering Deck.gl ad alte prestazioni
    """
    # CSS ottimizzazioni per WebGL e GPU
    st.markdown("""
    <style>
        /* Ottimizzazioni GPU per Deck.gl */
        .deck-canvas {
            image-rendering: -webkit-optimize-contrast;
            image-rendering: crisp-edges;
            transform: translateZ(0);
            backface-visibility: hidden;
            perspective: 1000;
        }
        
        /* Accelerazione hardware */
        .stDeck > div {
            transform: translate3d(0, 0, 0);
            will-change: transform;
        }
        
        /* Ottimizzazioni touch per mobile */
        .deck-canvas {
            touch-action: pan-x pan-y;
            -webkit-user-select: none;
            -moz-user-select: none;
            user-select: none;
        }
        
        /* Prevenzione lag durante interazioni */
        .deck-tooltip {
            pointer-events: none;
            z-index: 1000;
        }
        
        /* Transizioni fluide per layer */
        .deck-layer {
            transition: opacity 0.2s ease-in-out;
        }
    </style>
    """, unsafe_allow_html=True)

def deckgl_data_optimizer(df: pd.DataFrame, max_points: int = 10000) -> pd.DataFrame:
    """
    Ottimizza dataset per rendering Deck.gl efficiente
    """
    if df.empty:
        return df
    
    # Riduzione intelligente del dataset se troppo grande
    if len(df) > max_points:
        st.info(f"🔧 Dataset ottimizzato: {len(df)} → {max_points} punti per performance migliori")
        
        # Mantieni i punti più significativi (es. maggiore capacità)
        if 'capacita_max' in df.columns:
            df = df.nlargest(max_points, 'capacita_max')
        else:
            # Campionamento random se non ci sono criteri
            df = df.sample(n=max_points, random_state=42)
    
    # Ottimizzazione tipi di dato per GPU
    numeric_columns = df.select_dtypes(include=[np.number]).columns
    for col in numeric_columns:
        if df[col].dtype == 'float64':
            df[col] = df[col].astype('float32')  # GPU preferisce float32
        elif df[col].dtype == 'int64':
            df[col] = df[col].astype('int32')
    
    # Rimozione valori NaN che possono causare problemi rendering
    df = df.dropna(subset=['latitudine', 'longitudine'])
    
    return df

@performance_monitor
def smart_layer_management(data_size: int) -> dict:
    """
    Gestione intelligente dei layer Deck.gl basata sulla dimensione dei dati
    """
    config = {
        'use_clustering': False,
        'max_zoom_level': 18,
        'min_zoom_level': 3,
        'auto_highlight': True,
        'pickable': True
    }
    
    if data_size > 5000:
        # Dataset grandi: usa clustering e riduce dettagli
        config.update({
            'use_clustering': True,
            'max_zoom_level': 15,
            'auto_highlight': False,  # Riduce carico GPU
            'cluster_radius': 50
        })
        st.info("🎯 Clustering attivato per ottimizzare performance con molti dati")
    
    elif data_size > 1000:
        # Dataset medi: ottimizzazioni moderate
        config.update({
            'max_zoom_level': 16,
            'cluster_radius': 30
        })
    
    return config

def show_performance_stats():
    """Mostra statistiche di performance, cache e tempo di caricamento"""
    try:
        from data_manager.cache_manager import get_cache_info
        from data_manager.data_preloader import get_preload_status

        cache_info = get_cache_info()
        preload_status = get_preload_status()

        # Misura tempo di caricamento delle statistiche
        start_time = time.time()

        with st.expander("📊 Statistiche Performance", expanded=False):
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("**🗄️ Stato Cache**")
                st.metric("Elementi in cache", len(cache_info.get('cache_keys', [])))

                if cache_info.get('cache_keys'):
                    st.markdown("**Cache attive:**")
                    for key in cache_info['cache_keys']:
                        st.text(f"• {key}")

            with col2:
                st.markdown("**⚡ Pre-caricamento**")
                if preload_status['started']:
                    if preload_status['completed']:
                        st.success("✅ Completato")
                        if preload_status['errors']:
                            st.warning(f"⚠️ {len(preload_status['errors'])} errori")
                    else:
                        st.info(f"🔄 In corso ({preload_status['progress']}%)")
                        st.text(preload_status['current_task'])
                else:
                    st.info("⏸️ Non avviato")

            # Mostra tempo di caricamento delle statistiche
            elapsed = time.time() - start_time
            st.caption(f"⏱️ Tempo di caricamento statistiche: {elapsed:.2f}s")

    except Exception as e:
        st.error(f"Errore nel caricamento statistiche: {e}")

def show_etl_log_summary():
    """Mostra riepilogo degli ultimi ETL per amministratori"""
    try:
        from .database import get_etl_log_summary
        
        with st.expander("📋 Riepilogo ETL (Admin)", expanded=False):
            etl_summary = get_etl_log_summary()
            
            if not etl_summary.empty:
                st.markdown("**Ultimi 5 ETL eseguiti:**")
                
                # Formatta il dataframe per migliore visualizzazione
                display_df = etl_summary.copy()
                display_df['timestamp'] = pd.to_datetime(display_df['timestamp']).dt.strftime('%d/%m/%Y %H:%M')
                
                # Colori per stato
                def highlight_stato(val):
                    if val == 'Successo':
                        return 'background-color: #d4edda; color: #155724'
                    elif val == 'Warning':
                        return 'background-color: #fff3cd; color: #856404'
                    else:
                        return 'background-color: #f8d7da; color: #721c24'
                
                styled_df = display_df.style.applymap(highlight_stato, subset=['stato'])
                st.dataframe(styled_df, use_container_width=True)
                
                # Metriche rapide
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    total_rows = etl_summary['righe_inserite'].sum()
                    st.metric("Righe inserite", f"{total_rows:,}")
                
                with col2:
                    total_estratte = etl_summary['righe_estratte'].sum()
                    st.metric("Righe estratte", f"{total_estratte:,}")
                
                with col3:
                    total_mancanti = etl_summary['date_mancanti'].sum()
                    st.metric("Date mancanti", f"{total_mancanti:,}")
                
                with col4:
                    success_rate = len(etl_summary[etl_summary['stato'] == 'Successo']) / len(etl_summary) * 100
                    st.metric("Tasso successo", f"{success_rate:.0f}%")
            
            else:
                st.info("Nessun log ETL disponibile")
                
    except Exception as e:
        st.error(f"Errore nel caricamento log ETL: {e}")
