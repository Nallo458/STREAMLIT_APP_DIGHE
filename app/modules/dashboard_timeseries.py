"""
Dashboard serie temporali - Modulo per analisi andamento storico
"""

import streamlit as st
import altair as alt
import pandas as pd
from datetime import datetime, timedelta
from data_manager import get_historical_view_data, get_historical_data, get_data_min_date, get_data_max_date, get_invasi_data
from data_manager.database import compute_fill_percentage

try:
    from modules.config import get_brand_colors
except Exception:
    def get_brand_colors():
        return {'success': '#2ECC71', 'warning': '#F1C40F', 'danger': '#E74C3C', 'primary': '#2E5090'}

def show_time_series_analysis():
    """Analisi serie temporali con selezione periodo personalizzato"""
    
    try:
        
        # Selettori periodo: usa uno slider per scegliere l'intervallo completo (min..max)
        min_date = get_data_min_date()
        max_date = get_data_max_date()

        # Replace free-range slider with a fixed-interval selector to keep queries light
        interval_options = {
            'Ultimo anno': 365,
            'Ultimo trimestre': 90,
            'Ultimo mese': 30,
            'Ultima settimana': 7
        }

        if 'ts_interval_selector' not in st.session_state:
            st.session_state['ts_interval_selector'] = 'Ultimo anno'

        # Render the three selectors in one row: interval, invaso (placeholder), metric (placeholder)
        col_interval, col_invaso_ph, col_metric_ph = st.columns(3)

        selected_interval = col_interval.selectbox(
            "📅 Intervallo Periodo",
            options=list(interval_options.keys()),
            index=list(interval_options.keys()).index(st.session_state['ts_interval_selector']),
            key='ts_interval_selector'
        )

        # placeholders for invaso and metric to be populated after data load
        placeholder_invaso = col_invaso_ph.empty()
        placeholder_metric = col_metric_ph.empty()

        # Determine end_date from available data range or today, and compute start_date
        end_date = max_date if max_date is not None else datetime.now().date()
        days = interval_options.get(selected_interval, 365)
        start_date = end_date - timedelta(days=days)

        # Clamp to min_date if available to avoid requesting earlier data
        if min_date is not None and start_date < min_date:
            start_date = min_date
        
        # Ottieni i dati storici raw per il periodo selezionato (usati per popolare i controlli)
        # La chiamata cached a `get_time_series` verrà fatta dopo che l'utente avrà scelto
        # invaso e metrica, in modo che la chiave di cache sia parametrizzata.
        with st.spinner("🔄 Caricamento dati storici (per selettori)..."):
            try:
                historical_data = get_historical_view_data(start_date, end_date)
                if historical_data is None or historical_data.empty:
                    historical_data = get_historical_data(start_date, end_date)
                # previous period raw
                try:
                    prev_start = (pd.to_datetime(start_date) - pd.DateOffset(years=1)).date()
                    prev_end = (pd.to_datetime(end_date) - pd.DateOffset(years=1)).date()
                    historical_prev = get_historical_view_data(prev_start, prev_end)
                    if historical_prev is None or historical_prev.empty:
                        historical_prev = get_historical_data(prev_start, prev_end)
                except Exception:
                    historical_prev = pd.DataFrame()
            except Exception:
                historical_data = pd.DataFrame()
                historical_prev = pd.DataFrame()

        # Nota: non calcoliamo livello_attuale lato UI qui; la metrica viene
        # calcolata nel data layer da `get_time_series` quando richiesta.
        
        if historical_data.empty:
            st.warning("⚠️ Nessun dato disponibile per il periodo selezionato")
            return
        
        # Populate the invaso and metric selectors into the placeholders so all three appear side-by-side
        invasi_disponibili = []
        try:
            invasi_df = get_invasi_data()
            if invasi_df is not None and not invasi_df.empty and 'invaso_nome' in invasi_df.columns:
                invasi_disponibili = sorted(invasi_df['invaso_nome'].dropna().unique())
            else:
                # fallback: derive invasi dal raw historical data if invasi table not available
                try:
                    invasi_disponibili = sorted(historical_data['invaso_nome'].dropna().unique())
                except Exception:
                    invasi_disponibili = []
        except Exception:
            invasi_disponibili = []

        invasi_options = ['Tutti'] + invasi_disponibili

        # default selection
        default_invaso = st.session_state.get('ts_invasi_selector', 'Tutti')
        placeholder_invaso.selectbox(
            "🏔️ Seleziona Invaso",
            options=invasi_options,
            index=invasi_options.index(default_invaso) if default_invaso in invasi_options else 0,
            key="ts_invasi_selector"
        )

        # metric selector
        metric_options_map = {
            'volume_netto_mc': '💧 Volume Netto (m³)',
            'quota_slm': '📏 Quota (m slm)',
            'pioggia_mm': '🌧️ Pioggia (mm)',
            'neve_cm': '❄️ Neve (cm)',
            'livello_attuale': '🔋 Livello (%)'
        }

        # only show metrics present in the dataset; include 'livello_attuale' because
        # it can be computed server-side by `get_time_series` even when absent in raw data
        if historical_data is None or historical_data.empty:
            available_metrics = list(metric_options_map.keys())
        else:
            available_metrics = [k for k in metric_options_map.keys() if (k in historical_data.columns or k == 'livello_attuale')]

        default_metric = st.session_state.get('ts_metric_selector', available_metrics[0])
        placeholder_metric.selectbox(
            "📊 Metrica da Visualizzare",
            options=available_metrics,
            format_func=lambda x: metric_options_map.get(x, x),
            index=available_metrics.index(default_metric) if default_metric in available_metrics else 0,
            key="ts_metric_selector"
        )

        # read selections from session_state
        selected_invaso = st.session_state.get('ts_invasi_selector', 'Tutti')
        selected_metric = st.session_state.get('ts_metric_selector', available_metrics[0] if available_metrics else 'volume_netto_mc')

        if not selected_invaso:
            st.warning("⚠️ Seleziona un invaso per visualizzare le serie temporali")
            return
        # Ora richiamiamo la funzione cached `get_time_series` parametrizzata
        # con la scelta dell'utente (invaso e metrica). In caso di errore usiamo il
        # fallback che filtra i raw `historical_data` caricati sopra.
        try:
            from data_manager import get_time_series
            ts = get_time_series(start_date, end_date, invaso_name=selected_invaso, metric=selected_metric)
            filtered_current = ts.get('current', pd.DataFrame())
            filtered_prev = ts.get('prev', pd.DataFrame())
        except Exception:
            # Fallback legacy: filtriamo i raw historical_data
            if selected_invaso == 'Tutti':
                filtered_current = historical_data.copy() if not historical_data.empty else pd.DataFrame()
                filtered_prev = historical_prev.copy() if not historical_prev.empty else pd.DataFrame()
            else:
                filtered_current = historical_data[historical_data['invaso_nome'] == selected_invaso] if not historical_data.empty else pd.DataFrame()
                filtered_prev = historical_prev[historical_prev['invaso_nome'] == selected_invaso] if not historical_prev.empty else pd.DataFrame()

            # If the user requested the percent metric, compute it here as a fallback
            try:
                if selected_metric == 'livello_attuale':
                    if filtered_current is not None and not filtered_current.empty:
                        filtered_current = compute_fill_percentage(filtered_current, volume_col='volume_netto_mc', capacity_col='capacita_max', result_col='livello_attuale')
                    if filtered_prev is not None and not filtered_prev.empty:
                        filtered_prev = compute_fill_percentage(filtered_prev, volume_col='volume_netto_mc', capacity_col='capacita_max', result_col='livello_attuale')
            except Exception:
                # non blocchiamo la visualizzazione in caso di problemi nel fallback
                pass

        # Shift dei dati dell'anno precedente di +1 anno sulla colonna 'data' per sovrapporre i periodi
        try:
            if not filtered_prev.empty:
                filtered_prev = filtered_prev.copy()
                filtered_prev['data'] = pd.to_datetime(filtered_prev['data']) + pd.DateOffset(years=1)
        except Exception:
            # se la colonna data non è convertibile, lasciamo i dati originali
            pass

        # Visualizza grafici e statistiche con i due set (corrente vs anno precedente)
        _display_time_series_chart(filtered_current, filtered_prev, selected_metric, start_date, end_date)

    except Exception as e:
        st.error(f"❌ Errore nell'analisi serie temporali: {str(e)}")

def _display_selection_controls(historical_data):
    """Visualizza i controlli per la selezione di invasi e metriche"""
    # Selezione invasi
    invasi_disponibili = sorted(historical_data['invaso_nome'].dropna().unique())
    invasi_options = ['Tutti'] + invasi_disponibili

    # default selezione = 'Tutti' per comportamento cumulato
    default = 'Tutti' if 'ts_invasi_selector' not in st.session_state else st.session_state.get('ts_invasi_selector')

    invasi_selezionati = st.selectbox(
        "🏔️ Seleziona Invaso",
        options=invasi_options,
        index=invasi_options.index(default) if default in invasi_options else 0,
        key="ts_invasi_selector"
    )
    
    # Selettore metrica da visualizzare
    col1, col2 = st.columns(2)

    with col1:
        metric_options = {
            'volume_netto_mc': '💧 Volume Netto (m³)',
            'quota_slm': '📏 Quota (m slm)',
            'pioggia_mm': '🌧️ Pioggia (mm)',
            'neve_cm': '❄️ Neve (cm)',
            'livello_attuale': '🔋 Livello (%)'
        }
        
        # Filtra solo le metriche disponibili nei dati
        available_metrics = {k: v for k, v in metric_options.items() if k in historical_data.columns}
        
        selected_metric = st.selectbox(
            "📊 Metrica da Visualizzare",
            options=list(available_metrics.keys()),
            format_func=lambda x: available_metrics[x],
            key="ts_metric_selector"
        )
    
    # Default visualization type: line chart (selector removed to simplify UI)

def _display_time_series_chart(filtered_current, filtered_prev, selected_metric, start_date=None, end_date=None):
    """Visualizza il grafico delle serie temporali sovrapponendo periodo corrente e periodo anno-prec."""
    # Prepara dati correnti e precedenti: aggrega se 'Tutti' (cumulata)
    def _aggregate_for_plot(df, metric):
        if df is None or df.empty:
            return pd.DataFrame()
        d = df.copy()
        d['data'] = pd.to_datetime(d['data'])
        # Se i dati non hanno date duplicate assumiamo che siano già aggregati per giorno
        try:
            if not d['data'].duplicated().any():
                # ritorna solo le colonne necessarie
                if metric in d.columns:
                    return d[['data', metric]].sort_values('data')
                else:
                    return pd.DataFrame()
        except Exception:
            # in caso di problemi con la verifica dei duplicati, procediamo con l'aggregazione
            pass

        if metric == 'livello_attuale':
            # media per giorno se percentuale
            agg = d.groupby('data', as_index=False)[metric].mean()
        else:
            # somma per giorno per metriche di volume
            agg = d.groupby('data', as_index=False)[metric].sum()
        return agg

    metric_current = _aggregate_for_plot(filtered_current, selected_metric)
    metric_prev = _aggregate_for_plot(filtered_prev, selected_metric)

    # Se la metrica è percentuale, normalizziamo a 0..1 per usare il formato % in Altair
    # MA: la normalizzazione è condizionale per evitare di dividere due volte valori già in 0..1.
    is_percent = (selected_metric == 'livello_attuale')
    if is_percent:
        try:
            # assicurati campi numerici
            if not metric_current.empty:
                metric_current = metric_current.copy()
                metric_current[selected_metric] = pd.to_numeric(metric_current[selected_metric], errors='coerce')
            if not metric_prev.empty:
                metric_prev = metric_prev.copy()
                metric_prev[selected_metric] = pd.to_numeric(metric_prev[selected_metric], errors='coerce')

            # decidi se dividere per 100: se il valore massimo osservato è > 1 allora i dati sono probabilmente in 0..100
            max_cur = metric_current[selected_metric].max() if (not metric_current.empty and selected_metric in metric_current.columns) else 0
            max_prev = metric_prev[selected_metric].max() if (not metric_prev.empty and selected_metric in metric_prev.columns) else 0
            observed_max = max(max_cur if pd.notna(max_cur) else 0, max_prev if pd.notna(max_prev) else 0)
            if observed_max > 1.5:
                if not metric_current.empty:
                    metric_current[selected_metric] = metric_current[selected_metric] / 100.0
                if not metric_prev.empty:
                    metric_prev[selected_metric] = metric_prev[selected_metric] / 100.0
        except Exception:
            # se la normalizzazione fallisce, lasciamo i dati originali
            pass

    if metric_current.empty and metric_prev.empty:
        metric_options = {
            'volume_netto_mc': '💧 Volume Netto (m³)',
            'quota_slm': '📏 Quota (m slm)',
            'pioggia_mm': '🌧️ Pioggia (mm)',
            'neve_cm': '❄️ Neve (cm)'
        }
        metric_name = metric_options.get(selected_metric, selected_metric)
        st.warning(f"⚠️ Nessun dato valido per {metric_name}")
        return

    # Prepare chart elements
    current_color = '#2E5090'
    prev_color = '#4A90E2'  # Azzurro acqua per coerenza con dashboard temporale

    y_field = selected_metric
    # mapping metrica -> label leggibile
    metric_label_map = {
        'volume_netto_mc': '💧 Volume Netto (m³)',
        'quota_slm': '📏 Quota (m slm)',
        'pioggia_mm': '🌧️ Pioggia (mm)',
        'neve_cm': '❄️ Neve (cm)',
        'livello_attuale': '🔋 Livello (%)'
    }
    metric_label = metric_label_map.get(selected_metric, selected_metric)
    # build current chart if available
    layers = []
    # prepare y encoding and tooltip formats depending on metric type
    if is_percent:
        # Forziamo la scala 0..1 (0%..100%) per evitare tick tutti a 0 quando i valori sono piccoli
        y_enc = alt.Y(f'{y_field}:Q', title=None, scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format='.2%'))
        tt_format = '.2%'
    else:
        y_enc = alt.Y(f'{y_field}:Q', title=None)
        tt_format = '.2f'

    if not metric_current.empty:
        base_cur = alt.Chart(metric_current).mark_line(strokeWidth=2, interpolate='monotone', color=current_color).encode(
            x=alt.X('data:T', title='Data'),
            y=y_enc,
            tooltip=[alt.Tooltip('data:T', title='Data'), alt.Tooltip(f'{y_field}:Q', format=tt_format, title=metric_label)]
        )
        layers.append(base_cur)

    if not metric_prev.empty:
        base_prev = alt.Chart(metric_prev).mark_line(strokeDash=[3,3], strokeWidth=2, interpolate='monotone', color=prev_color).encode(
            x=alt.X('data:T', title='Data'),
            y=y_enc,
            tooltip=[alt.Tooltip('data:T', title='Data'), alt.Tooltip(f'{y_field}:Q', format=tt_format, title=f'{metric_label} (anno precedente)')]
        )
        layers.append(base_prev)

    # Compose layers
    if len(layers) == 2:
        chart = alt.layer(layers[0], layers[1]).properties(title=f"📈 Serie Temporale: {metric_label}", height=500)
    else:
        chart = layers[0].properties(title=f"📈 Serie Temporale: {metric_label}", height=500)

    # Render legend and explanation similar to temporal advanced trends
    try:
        colors = get_brand_colors()
        c_current = colors.get('primary', '#2E5090')
        c_prev = '#4A90E2'  # Azzurro acqua per coerenza con dashboard temporale
        legend_html = f"""
        <div style="display:flex;gap:24px;align-items:center;margin-top:8px;margin-bottom:8px;">
          <div style="display:flex;align-items:center;gap:8px;">
            <span style="width:28px;height:4px;background:{c_current};display:inline-block;border-radius:2px;"></span>
            <span>Linea continua blu — Periodo selezionato (corrente)</span>
          </div>
          <div style="display:flex;align-items:center;gap:8px;">
            <span style="width:28px;height:4px;background:{c_prev};display:inline-block;border-radius:2px;border-bottom:4px dashed {c_prev};"></span>
            <span>Linea tratteggiata rossa — Anno precedente (sovrapposto)</span>
          </div>
        </div>
        """
        st.markdown(legend_html, unsafe_allow_html=True)
    except Exception:
        # se la legenda fallisce, non blocchiamo il rendering del grafico
        pass

    st.altair_chart(chart, use_container_width=True)

    # Caption di debug per percentuali: mostra il massimo osservato (dopo eventuale normalizzazione)
    try:
        if is_percent:
            max_cur = None
            max_prev = None
            if not metric_current.empty and selected_metric in metric_current.columns:
                max_cur = metric_current[selected_metric].max()
            if not metric_prev.empty and selected_metric in metric_prev.columns:
                max_prev = metric_prev[selected_metric].max()
            mc = f"{max_cur:.2%}" if (max_cur is not None and pd.notna(max_cur)) else "-"
            mp = f"{max_prev:.2%}" if (max_prev is not None and pd.notna(max_prev)) else "-"
            st.caption(f"Valore massimo corrente: {mc} — Valore massimo anno-prec (shifted): {mp}")
    except Exception:
        pass

    # Spiegazione testuale sotto il grafico
    explanation_md = f"""
    ### Come leggere questo grafico

    - La linea continua blu mostra l'andamento del periodo selezionato (aggregato per giorno o cumulato se è stato scelto 'Tutti').
    - La linea tratteggiata rossa mostra lo stesso intervallo relativo all'anno precedente, sovrapposto per facilitare il confronto.
    - La metrica "🔋 Livello (%)" indica la percentuale di riempimento del bacino; i valori sono mostrati in percentuale per una lettura immediata.
    - Se selezioni l'opzione **Tutti**, i valori rappresentano l'aggregato su tutti i bacini (sommatoria per volumi, media per percentuali).
    - I dati sono pre-elaborati per garantire caricamenti rapidi: puoi modificare periodo, invaso e metrica per esplorare diverse viste e confronti.

    """
    st.markdown(explanation_md)


