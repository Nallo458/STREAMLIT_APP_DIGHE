"""
Dashboard generale - Versione ottimizzata con cache unificato
"""

import streamlit as st
import pandas as pd
import altair as alt
import warnings

# (Plotly warning filter removed per cleanup request)

# Import cache unificato per performance ottimizzate
try:
    from data_manager.unified_data_cache import unified_cache
    UNIFIED_CACHE_AVAILABLE = True
except ImportError:
    from data_manager import get_latest_data, get_comparative_analysis
    UNIFIED_CACHE_AVAILABLE = False

# Utility per calcolo percentuale riempimento
from data_manager.database import compute_fill_percentage

from data_manager.performance_optimizer import (
    PerformanceOptimizer, performance_monitor, citizen_friendly_error_handler,
    optimize_dataframe_display, show_data_freshness, user_friendly_number_format
)
from modules.config import LEUKOS_PRIMARY, get_brand_colors

@citizen_friendly_error_handler
@performance_monitor
def show_general_dashboard():
    """Dashboard generale focalizzato su volume netto e correlazioni pioggia - Versione ottimizzata"""
    
    try:
        # Caricamento dati ottimizzato con cache unificato COMPLETO
        if UNIFIED_CACHE_AVAILABLE:
            # Usa cache unificato che ora ha TUTTI i campi necessari!
            latest_data = unified_cache.get_latest_data()
            comparative_data = latest_data  # Cache unificato ha tutti i campi ora
            
            if latest_data.empty:
                st.warning("⚠️ Nessun dato disponibile")
                return
                
        else:
            # Fallback al metodo tradizionale
            PerformanceOptimizer.show_loading_progress("🔄 Caricamento dati invasi...")
            latest_data = get_latest_data()
            comparative_data = get_comparative_analysis()
            
            if latest_data.empty:
                st.warning("⚠️ Nessun dato disponibile nel database")
                return
        
        # Mostra freschezza dati per i cittadini (ora basato su ETL_Log)
        show_data_freshness()
        
        # === METRICHE PRINCIPALI ===
        _display_main_metrics(latest_data, comparative_data)
        
        # === KPI CONFRONTO ANNUALE ===
        _display_annual_comparison(comparative_data)
        
        # === ANALISI CORRELAZIONI ===
        _display_correlation_analysis(comparative_data)

        # === GRAFICI PRINCIPALI ===
        _display_main_charts(latest_data, comparative_data)

        # === RANKING E PERFORMANCE ===
        _display_ranking_performance(latest_data, comparative_data)

    except Exception as e:
        st.error(f"🌐 Problema nel caricamento dei dati. Il nostro team è stato notificato.")
        st.error(f"🔍 Dettaglio errore: {str(e)}")
        
        # Debug info removed for production.

    # Short user-facing explanation (non-technical) to help interpretation
    try:
        explanation = '''
        ### Note rapide sulla Dashboard

        - Le metriche principali e i grafici mostrano lo stato corrente degli invasi.
        - Le percentuali di riempimento sono etichettate come **🔋 Livello (%)** e rappresentano la stima del riempimento rispetto alla capacità massima.
        - I grafici sui volumi mostrano il volume netto aggregato in milioni di m³ per facilitare la lettura.
        - Se noti discrepanze o valori mancanti, i dati potrebbero non essere aggiornati: attendi l'aggiornamento ETL o contatta l'amministratore.
        '''
        st.markdown(explanation)
    except Exception:
        pass

def _display_main_metrics(latest_data, comparative_data):
    """Visualizza le metriche principali del sistema"""
    # Tutti i KPI di Totale in un'unica riga (5 colonne)
    # Selezione colonna volume preferita
    volume_col = 'volume_attuale' if 'volume_attuale' in latest_data.columns else 'volume_netto_mc'

    # Calcoli sicuri (tutti in m³ raw)
    try:
        current_total_m3 = float(latest_data[volume_col].sum())
    except Exception:
        current_total_m3 = 0.0

    prev_total_m3 = 0.0
    if comparative_data is not None and 'volume_anno_precedente' in comparative_data.columns:
        try:
            prev_total_m3 = float(comparative_data['volume_anno_precedente'].sum())
        except Exception:
            prev_total_m3 = 0.0

    # Percentuale delta (sicuro)
    if prev_total_m3 > 0:
        total_delta_pct = (current_total_m3 - prev_total_m3) / prev_total_m3 * 100
    else:
        total_delta_pct = 0.0

    # Capacità totale per calcolare la percentuale di riempimento
    total_capacity_m3 = 0.0
    if 'capacita_max' in latest_data.columns:
        try:
            total_capacity_m3 = float(latest_data['capacita_max'].sum())
        except Exception:
            total_capacity_m3 = 0.0

    if total_capacity_m3 > 0:
        fill_pct = (current_total_m3 / total_capacity_m3) * 100
        fill_pct = max(0.0, min(fill_pct, 100.0))
    else:
        fill_pct = None

    # Render in una singola riga
    c1, c2, c3, c4, c5 = st.columns(5)

    with c1:
        st.metric(
            "💧 Volume Totale Netto",
            user_friendly_number_format(current_total_m3, "m³"),
            help="Volume netto totale di tutti gli invasi monitorati"
        )

    with c2:
        if prev_total_m3 > 0:
            st.metric(
                "📊 Volume anno precedente",
                user_friendly_number_format(prev_total_m3, "m³"),
                help="Volume totale riferito all'anno precedente"
            )
        else:
            st.metric("📊 Volume anno precedente", "N/D", help="Dati dell'anno precedente non disponibili")

    with c3:
        if fill_pct is not None:
            st.metric(
                "🔋 Percentuale di riempimento totale",
                f"{fill_pct:.1f}%",
                help="Percentuale di riempimento complessiva calcolata su capacità totale"
            )
        else:
            st.metric("🔋 Percentuale di riempimento totale", "N/D", help="Capacità totale non disponibile per calcolare la percentuale")

    with c4:
        if prev_total_m3 > 0:
            delta_m3 = current_total_m3 - prev_total_m3
            sign = '+' if delta_m3 > 0 else ('-' if delta_m3 < 0 else '')
            st.metric(
                "📈 Variazione anno precedente",
                f"{sign}{user_friendly_number_format(abs(delta_m3), 'm³')}",
                help="Differenza assoluta rispetto all'anno precedente"
            )
        else:
            st.metric("📈 Variazione anno precedente", "N/D", help="Dati dell'anno precedente non disponibili")

    with c5:
        st.metric(
            "🔋 Variazione% vs Anno Precedente",
            f"{total_delta_pct:+.1f}%",
            help="Variazione percentuale sul totale rispetto all'anno precedente"
        )
    

def _display_annual_comparison(comparative_data):
    """Visualizza il confronto annuale dei volumi"""
    st.markdown('<div class="section-header">📊 KPI Confronto Annuale Volume Netto</div>', unsafe_allow_html=True)
    if not comparative_data.empty and 'volume_anno_precedente' in comparative_data.columns:
        comparative = comparative_data.copy()

        # Gestisci valori None nella colonna volume_anno_precedente (sulla copia)
        comparative['volume_anno_precedente'] = comparative['volume_anno_precedente'].fillna(0)

        # Blocco 'SISTEMA TOTALE' rimosso: la variazione percentuale totale
        # viene ora mostrata come quarta colonna nella sezione 'Situazione Attuale'.

    # Elenco Invasi - lista KPI di confronto (etichetta 'Confronto Temporale' rimossa)

    # Filtra e seleziona gli invasi per volume attuale (nomenclatura originale)
        volume_col = 'volume_attuale' if 'volume_attuale' in comparative.columns else 'volume_netto_mc'

        # Strategia per il confronto: usa volume_anno_precedente se disponibile, altrimenti volume_mese_precedente
        comparison_col = None
        comparison_label = ""

        # Prova prima con i dati annuali
        if 'volume_anno_precedente' in comparative.columns:
            non_null_anno = comparative['volume_anno_precedente'].notna().sum()
            if non_null_anno >= len(comparative) * 0.3:  # Almeno 30% di dati validi
                comparison_col = 'volume_anno_precedente'
                comparison_label = "Anno Precedente"

        # Se i dati annuali non sono sufficienti, usa quelli mensili
        if not comparison_col and 'volume_mese_precedente' in comparative.columns:
            non_null_mese = comparative['volume_mese_precedente'].notna().sum()
            if non_null_mese >= len(comparative) * 0.3:
                comparison_col = 'volume_mese_precedente'
                comparison_label = "Mese Precedente"

        # Come ultimo fallback, usa i dati settimanali
        if not comparison_col and 'volume_settimana_precedente' in comparative.columns:
            non_null_settimana = comparative['volume_settimana_precedente'].notna().sum()
            if non_null_settimana >= len(comparative) * 0.3:
                comparison_col = 'volume_settimana_precedente'
                comparison_label = "Settimana Precedente"

        # Filtra solo se abbiamo un campo di confronto valido
        if comparison_col:
            valid_comparative = comparative.dropna(subset=[volume_col, comparison_col])

            if len(valid_comparative) > 0:
                top_10_invasi = valid_comparative.nlargest(10, volume_col)
            else:
                top_10_invasi = pd.DataFrame()  # DataFrame vuoto
        else:
            # Nessun confronto disponibile - mostra solo i dati attuali
            top_10_invasi = pd.DataFrame()

        # Crea KPI cards una per riga (stack verticale)
        # 'Sistema Totale' card rimossa: manteniamo i calcoli ma non renderizziamo la card aggregata per il sistema

        if len(top_10_invasi) > 0:
            # Render top 10 invasi in a 5x2 grid (up to 10 cards)
            rows = [top_10_invasi.iloc[i:i+5] for i in range(0, len(top_10_invasi), 5)]
            for row in rows:
                cols = st.columns(5)
                for idx, (_, invaso) in enumerate(row.iterrows()):
                    current_vol = invaso.get('volume_attuale', invaso.get('volume_netto_mc', 0)) / 1_000_000
                    previous_vol = invaso[comparison_col] / 1_000_000

                    # Calcola la variazione assoluta
                    delta_value = current_vol - previous_vol
                    sign = '+' if delta_value > 0 else ('-' if delta_value < 0 else '')
                    delta_display = f"{sign}{user_friendly_number_format(abs(delta_value) * 1_000_000, 'm³')}"

                    # Determina classe CSS coerente con i banner definiti in config.py
                    if delta_value > 0:
                        kpi_classes = "kpi-card kpi-positive"
                        delta_class = "kpi-delta positive"
                        icon = "📈"
                    elif delta_value < 0:
                        kpi_classes = "kpi-card kpi-negative"
                        delta_class = "kpi-delta negative"
                        icon = "📉"
                    else:
                        kpi_classes = "kpi-card kpi-neutral"
                        delta_class = "kpi-delta neutral"
                        icon = "➖"

                    with cols[idx]:
                        st.markdown(f"""
                        <div class="{kpi_classes}">
                            <h4 class="kpi-title">{icon} {invaso['invaso_nome'][:40]}{'...' if len(invaso['invaso_nome']) > 40 else ''}</h4>
                            <div style="font-size: 0.9rem; color: #666;">
                                <strong>Oggi:</strong> {user_friendly_number_format(current_vol * 1_000_000, 'm³')}<br>
                                <strong>{comparison_label}:</strong> {user_friendly_number_format(previous_vol * 1_000_000, 'm³')}<br>
                                <strong class="{delta_class}">Variazione: {delta_display}</strong>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
        else:
            st.info(f"📊 I KPI di confronto saranno disponibili quando ci saranno sufficienti dati storici")
    else:
        st.error("I dati per il confronto annuale non sono disponibili. Assicurati che la colonna 'volume_anno_precedente' sia presente nei dati.")

        if 'volume_anno_precedente' not in comparative_data.columns:
            st.error("La colonna 'volume_anno_precedente' non è presente nel DataFrame.")

def _display_correlation_analysis(comparative_data):
    """Visualizza l'analisi delle correlazioni pioggia-volume"""
    # Sezione correlazione rimossa: funzione lasciata come no-op per preservare la chiamata dal dashboard
    return

def _display_main_charts(latest_data, comparative_data=None):
    """Visualizza i grafici principali"""
    # I grafici principali sono stati rimossi in questa vista per semplificare l'interfaccia.
    # Funzione lasciata come no-op per preservare le chiamate dal dashboard.
    return

def _display_ranking_performance(latest_data, comparative_data):
    """Visualizza ranking e performance degli invasi (single-column layout)"""
    col1 = st.columns(1)[0]

    with col1:
        st.markdown("**🌊 Volumi**")
        st.markdown("*Invasi ordinati per il loro volume attuale*")
        volume_col = 'volume_attuale' if 'volume_attuale' in latest_data.columns else 'volume_netto_mc'
        top_volume = latest_data.sort_values(volume_col, ascending=False)[['invaso_nome', volume_col]].head(10).copy()
        top_volume['volume_formatted'] = top_volume[volume_col].apply(lambda x: user_friendly_number_format(x, 'm³'))

        # Calcola differenza rispetto all'anno precedente se disponibile
        if 'volume_anno_precedente' in comparative_data.columns:
            prev_map = comparative_data.set_index('invaso_nome')['volume_anno_precedente'].to_dict()
            top_volume['previous_volume'] = top_volume['invaso_nome'].map(prev_map).fillna(0)
        else:
            top_volume['previous_volume'] = 0

        top_volume['year_delta'] = top_volume[volume_col] - top_volume['previous_volume']
        top_volume['year_delta_formatted'] = top_volume['year_delta'].apply(lambda x: user_friendly_number_format(x, 'm³'))

        # Compute percent fill for each top invaso using central helper (requires full rows)
        # Re-select full rows for top 10 so compute_fill_percentage has capacity info available
        top_volume_full = latest_data.sort_values(volume_col, ascending=False).head(10).copy()
        try:
            top_volume_full = compute_fill_percentage(top_volume_full, volume_col=volume_col, capacity_col='capacita_max', result_col='livello_attuale')
        except Exception:
            # If computation fails, ensure column exists
            if 'livello_attuale' not in top_volume_full.columns:
                top_volume_full['livello_attuale'] = 0

        top_volume_full['livello_attuale'] = pd.to_numeric(top_volume_full.get('livello_attuale', 0), errors='coerce').fillna(0).clip(0, 100)

        # Keep the formatted volume and previous delta formatted
        top_volume_full['volume_formatted'] = top_volume_full[volume_col].apply(lambda x: user_friendly_number_format(x, 'm³'))
        if 'previous_volume' not in top_volume_full.columns and 'volume_anno_precedente' in comparative_data.columns:
            prev_map = comparative_data.set_index('invaso_nome')['volume_anno_precedente'].to_dict()
            top_volume_full['previous_volume'] = top_volume_full['invaso_nome'].map(prev_map).fillna(0)
        else:
            top_volume_full['previous_volume'] = top_volume_full.get('previous_volume', 0)

        top_volume_full['year_delta'] = top_volume_full[volume_col] - top_volume_full['previous_volume']
        top_volume_full['year_delta_formatted'] = top_volume_full['year_delta'].apply(lambda x: user_friendly_number_format(x, 'm³'))

        # Build display DataFrame: include a visible formatted percent column and keep numeric percent internal for styling
        top_volume_full['Livello (%)'] = top_volume_full['livello_attuale'].map(lambda x: f"{x:.1f}%")

        display_volume = top_volume_full[['invaso_nome', 'volume_formatted', 'year_delta_formatted', 'Livello (%)', 'livello_attuale']].copy()
        # Rename for presentation; keep numeric percent as internal column name to allow styling
        display_volume.columns = ['📍 Invaso', '💧 Volume', '📊 Oggi vs Anno Precedente', '🔋 Livello (%)', '__livello_internal']

        # Optimize display DataFrame
        df_display = optimize_dataframe_display(display_volume)

        # Display a plain table with the percent column; remove any internal helper column before showing
        try:
            if '__livello_internal' in df_display.columns:
                df_to_show = df_display.drop(columns=['__livello_internal']).copy()
            else:
                df_to_show = df_display.copy()

            st.dataframe(df_to_show, width='stretch', hide_index=True)
        except Exception:
            # Final fallback: show the raw dataframe
            st.dataframe(df_display, width='stretch', hide_index=True)

    # Insight section removed: 'Situazione di Oggi' is redundant and was intentionally removed