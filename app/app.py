import streamlit as st
from datetime import datetime

# Core modules
from modules.config import (
    configure_page, apply_custom_css, display_main_header,
    display_sidebar, display_footer, apply_unified_theme
)
from data_manager import test_connection
from modules.dashboard_general import show_general_dashboard
from modules.dashboard_timeseries import show_time_series_analysis
from modules.dashboard_map_deckgl import show_advanced_invasi_map
from modules.dashboard_temporal_advanced_trends import show_historical_trends_analysis
from modules.reporting_system import generate_summary_report
from data_manager import ensure_preloading_started, show_preload_progress, get_preload_status

# Questo file contiene solo l'entrypoint pulito dell'app.
# Le dashboard usano Altair per le visualizzazioni.


def show_system_status_banner():
    """Mostra un banner unico: prima il preloader, poi (quando completato) la connessione DB."""
    try:
        preload = get_preload_status()
    except Exception:
        preload = {'started': False, 'completed': False, 'progress': 0, 'current_task': '', 'errors': []}

    # 1) Mostriamo sempre lo stato del pre-caricamento per primo
    if not preload.get('started'):
        st.info("🔄 Inizializzazione dati in corso...")
        return

    if not preload.get('completed'):
        st.info(f"🔄 {preload.get('current_task', '')} ({preload.get('progress', 0)}%) - Pre-caricamento in corso")
        return

    # 2) Preloader completato: segnaliamo eventuali errori prima di controllare DB
    if preload.get('errors'):
        st.error("🌐 **Servizio temporaneamente non disponibile**")
        st.info("🔄 Il nostro team sta lavorando per ripristinare il servizio. Riprova tra qualche minuto.")
        with st.expander("Dettagli errori pre-caricamento"):
            for err in preload.get('errors', []):
                st.error(err)
        try:
            st.session_state['_db_check_ok'] = False
            st.session_state['_db_check_ts'] = datetime.utcnow()
        except Exception:
            pass
        return

    # 3) Ora controlliamo la connessione al DB, ma con caching in session_state per evitare query continue
    now = datetime.utcnow()
    last_check = st.session_state.get('_db_check_ts')
    do_check = True
    if last_check:
        try:
            elapsed = now - last_check
            do_check = elapsed.total_seconds() > 10
        except Exception:
            do_check = True

    if do_check:
        try:
            db_ok = test_connection()
        except Exception:
            db_ok = False
        st.session_state['_db_check_ok'] = db_ok
        st.session_state['_db_check_ts'] = now
    else:
        db_ok = st.session_state.get('_db_check_ok', False)

    if db_ok:
        st.success("✅ Servizio attivo - Dati aggiornati in tempo reale")
    else:
        st.error("🌐 Servizio temporaneamente non disponibile - alcuni dati potrebbero non essere aggiornati")
        if st.button("Riprova connessione"):
            st.session_state.pop('_db_check_ts', None)
            st.session_state.pop('_db_check_ok', None)
            st.experimental_rerun()


def main():
    configure_page()
    apply_custom_css()
    apply_unified_theme()
    display_main_header()

    ensure_preloading_started()

    with st.container():
        show_preload_progress()

    show_system_status_banner()

    display_sidebar()

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Situazione Attuale",
        "📈 Andamento nel Tempo",
        "📊 Trend Storici",
        "🗺️ Mappa",
        "📄 Genera Report"
    ])

    with tab1:
        st.markdown("### 📊 Situazione Attuale")
        st.markdown("*Qui puoi vedere i livelli attuali di tutti gli invasi monitorati*")
        show_general_dashboard()

    with tab2:
        st.markdown("### 📈 Andamento Storico")
        st.markdown("*Scopri come sono cambiati i livelli nel tempo*")
        show_time_series_analysis()

    with tab3:
        st.markdown("### 📊 Trend Storici")
        st.markdown("*Analisi delle tendenze storiche con pattern stagionali e correlazioni*")
        show_historical_trends_analysis()
    
    with tab4:
        st.markdown("### 🗺️ Mappa")
        st.markdown("*Mappa degli invasi ed i relativi livelli di riempimento*")
        show_advanced_invasi_map()
    
    with tab5:
        st.markdown("### 📄 Genera Report")
        st.markdown("*Creazione e download di report personalizzati in formato PDF ed Excel*")
        generate_summary_report()

    display_footer()


if __name__ == "__main__":
    main()