"""
Analisi temporale avanzata - Trend storici e analisi stagionali
"""

import streamlit as st
import pandas as pd
import altair as alt
from datetime import datetime

try:
    from data_manager.database import compute_fill_percentage
except Exception:
    def compute_fill_percentage(df, *args, **kwargs):
        return df

try:
    from modules.config import get_brand_colors
except Exception:
    def get_brand_colors():
        return {'success': '#2ECC71', 'warning': '#F1C40F', 'danger': '#E74C3C', 'primary': '#2E5090'}

try:
    from data_manager import get_historical_data, get_data_min_date, get_data_max_date, get_monthly_trend
except ImportError:
    # In ambiente dove data_manager non è disponibile, forniamo un fallback
    import pandas as _pd
    def get_historical_data(start_date=None, end_date=None):
        st.warning("⚠️ Impossibile importare 'get_historical_data' da data_manager; la pagina mostrerà dati vuoti.")
        return _pd.DataFrame()

    def get_monthly_trend(start_date=None, end_date=None, invaso_name=None):
        st.warning("⚠️ Impossibile importare 'get_monthly_trend' da data_manager; la pagina mostrerà dati vuoti.")
        return {'monthly': _pd.DataFrame(), 'cur_monthly': _pd.DataFrame()}


def show_historical_trends_analysis():
    """Analisi completa dei trend storici utilizzando dati reali dal database"""
    # Delegate heavy computations to data_manager.get_monthly_trend
    try:
        # Fetch available date range for UI selector
        min_date = get_data_min_date()
        max_date = get_data_max_date()
    except Exception:
        min_date = None
        max_date = None

    # Build a minimal invaso selector by probing a small window (last 365 days)
    try:
        hist_preview = get_historical_data(max(min_date, pd.Timestamp.now().date() - pd.Timedelta(days=365)) if min_date else None, max_date)
        if hist_preview is None or hist_preview.empty:
            invasi = []
        else:
            if 'invaso_nome' not in hist_preview.columns and 'nome_invaso' in hist_preview.columns:
                hist_preview = hist_preview.rename(columns={'nome_invaso': 'invaso_nome'})
            invasi = sorted(hist_preview['invaso_nome'].dropna().unique())
    except Exception:
        invasi = []

    invasi_options = ['Tutti'] + invasi
    selected_invaso = st.selectbox('Seleziona invaso (o "Tutti" per la media)', invasi_options)

    # Request the precomputed monthly trend from database layer (cached)
    try:
        trend = get_monthly_trend(min_date, max_date, invaso_name=selected_invaso)
        monthly = trend.get('monthly', pd.DataFrame()).rename(columns={'data': 'data'})
        cur_monthly = trend.get('cur_monthly', pd.DataFrame())
        monthly_stats = trend.get('monthly_stats', pd.DataFrame())  # New: min/max data for area chart
        
        # KPI Cards per mostrare statistiche dei dati selezionati
        st.markdown("### 📊 Statistiche Dati")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            # Media trend storico
            if not monthly.empty and 'livello_percentuale' in monthly.columns:
                avg_historic = monthly['livello_percentuale'].mean()
                st.metric(
                    label="📈 Media Trend Storico",
                    value=f"{avg_historic:.1f}%",
                    help="Media annuale del trend storico per tutti i mesi"
                )
            else:
                st.metric(label="📈 Media Trend Storico", value="N/D")
        
        with col2:
            # Media anno corrente
            if not cur_monthly.empty and 'livello_percentuale' in cur_monthly.columns:
                avg_current = cur_monthly['livello_percentuale'].mean()
                # Calcola delta rispetto al trend storico
                if not monthly.empty and 'livello_percentuale' in monthly.columns:
                    delta_vs_historic = avg_current - avg_historic
                    st.metric(
                        label=f"📅 Media {pd.Timestamp.now().year}",
                        value=f"{avg_current:.1f}%",
                        delta=f"{delta_vs_historic:+.1f}%",
                        help=f"Media anno corrente vs trend storico"
                    )
                else:
                    st.metric(label=f"📅 Media {pd.Timestamp.now().year}", value=f"{avg_current:.1f}%")
            else:
                st.metric(label=f"📅 Media {pd.Timestamp.now().year}", value="N/D")
        
        with col3:
            # Variabilità storica (deviazione standard media)
            if not monthly_stats.empty and 'livello_percentuale_std' in monthly_stats.columns:
                avg_variability = monthly_stats['livello_percentuale_std'].mean()
                st.metric(
                    label="📊 Variabilità Media",
                    value=f"±{avg_variability:.1f}%",
                    help="Deviazione standard media - indica la variabilità tipica dei livelli storici"
                )
            else:
                st.metric(label="📊 Variabilità Media", value="N/D")
        
        with col4:
            # Range di confidenza (68% dei casi storici)
            if not monthly_stats.empty and 'livello_percentuale_mean' in monthly_stats.columns and 'livello_percentuale_std' in monthly_stats.columns:
                mean_level = monthly_stats['livello_percentuale_mean'].mean()
                mean_std = monthly_stats['livello_percentuale_std'].mean()
                confidence_range = f"{max(0, mean_level - mean_std):.1f}% - {min(100, mean_level + mean_std):.1f}%"
                st.metric(
                    label="📉 Range Tipico 📈",
                    value=confidence_range,
                    help="Intervallo che contiene il 68% dei valori storici (Media ± 1 deviazione standard)"
                )
            else:
                st.metric(label="📉 Range Tipico 📈", value="N/D")
                
    except Exception as e:
        st.error(f"Errore ottenimento trend mensile dal data_manager: {e}")
        return

    if monthly is None or monthly.empty:
        st.warning("⚠️ Nessun dato aggregato disponibile per il grafico")
        return

    # Color mapping tematico acqua: tonalità blu/azzurro
    colors = get_brand_colors()

    # Colori tema acqua: area storica = azzurro acqua, anno corrente = blu oceano
    historic_color = '#4A90E2'  # Azzurro acqua per area storica
    current_color = '#1E6091'   # Blu oceano scuro per anno corrente

    # Historic trend: area chart showing min-max range with mean line
    if not monthly_stats.empty:
        # Area chart for min-max range
        area_chart = alt.Chart(monthly_stats).mark_area(
            opacity=0.3,
            color=historic_color,
            interpolate='monotone'
        ).encode(
            x=alt.X('data:T', title='Data'),
            y=alt.Y('livello_percentuale_min:Q', title='🔋 Livello (%)'),
            y2=alt.Y2('livello_percentuale_max:Q'),
            tooltip=[
                alt.Tooltip('data:T', title='Data'),
                alt.Tooltip('livello_percentuale_min:Q', format='.1f', title='🔋 Media - 1σ (%)'),
                alt.Tooltip('livello_percentuale_mean:Q', format='.1f', title='🔋 Media Storica (%)'),
                alt.Tooltip('livello_percentuale_max:Q', format='.1f', title='🔋 Media + 1σ (%)'),
                alt.Tooltip('livello_percentuale_std:Q', format='.1f', title='📊 Deviazione Std (%)')
            ]
        )
        
        # Mean line over the area
        mean_line = alt.Chart(monthly_stats).mark_line(
            strokeWidth=2,
            color=historic_color,
            strokeDash=[3,3],
            interpolate='monotone'
        ).encode(
            x='data:T',
            y='livello_percentuale_mean:Q'
        )
        
        base_trend = alt.layer(area_chart, mean_line).properties(height=500)
    else:
        # Fallback to old line chart if monthly_stats not available
        line_chart = alt.Chart(monthly).mark_line(strokeDash=[5,5], strokeWidth=2, interpolate='monotone', color=historic_color).encode(
            x=alt.X('data:T', title='Data'),
            y=alt.Y('livello_percentuale:Q', title='🔋 Livello (%)'),
            tooltip=[alt.Tooltip('data:T', title='Data'), alt.Tooltip('livello_percentuale:Q', format='.2f', title='🔋 Livello (%) - Trend storico')]
        ).properties(height=500)
        base_trend = line_chart

    # Solid blue line: use precomputed cur_monthly if available (current year)
    current_line = None
    if cur_monthly is not None and not cur_monthly.empty:
        try:
            current_line = alt.Chart(cur_monthly).mark_line(strokeWidth=3, color=current_color, interpolate='monotone').encode(
                x='data:T',
                y='livello_percentuale:Q',
                tooltip=[alt.Tooltip('data:T', title='Data'), alt.Tooltip('livello_percentuale:Q', format='.2f', title=f'🔋 Livello (%) - {pd.Timestamp.now().year}')]
            )
        except Exception:
            current_line = None

    # Compose layered chart: continuous line + points (+ dashed current year if available)
    # Also add a text label near the last point of the current year series if available
    label_chart = None
    if cur_monthly is not None and not cur_monthly.empty:
        try:
            last_row = cur_monthly.tail(1)
            label_chart = alt.Chart(last_row).mark_text(align='left', dx=8, dy=-8, color=current_color, fontWeight='bold').encode(
                x='data:T',
                y='livello_percentuale:Q',
                text=alt.value(f'Anno {pd.Timestamp.now().year}')
            )
        except Exception:
            label_chart = None

    if current_line is not None and label_chart is not None:
        chart_trend = alt.layer(base_trend, current_line, label_chart)
    elif current_line is not None:
        chart_trend = alt.layer(base_trend, current_line)
    else:
        chart_trend = base_trend

    # Always render chart and legend
    st.altair_chart(chart_trend, use_container_width=True)

    # Render a simplified textual legend (no thresholds shown)
    try:
        c_hist = historic_color  # Azzurro acqua per area storica
        c_current = current_color  # Blu oceano per anno corrente
        legend_html = f"""
        <div style="display:flex;gap:24px;align-items:center;margin-top:8px;flex-wrap:wrap;">
          <div style="display:flex;align-items:center;gap:8px;">
            <span style="width:28px;height:4px;background:{c_current};display:inline-block;border-radius:2px;"></span>
            <span>Linea blu oceano — Anno in corso ({pd.Timestamp.now().year})</span>
          </div>
          <div style="display:flex;align-items:center;gap:8px;">
            <span style="width:28px;height:12px;background:{c_hist};opacity:0.3;display:inline-block;border-radius:2px;"></span>
            <span>Area azzurro acqua — Variabilità storica (Media ± 1σ, ~68%)</span>
          </div>
          <div style="display:flex;align-items:center;gap:8px;">
            <span style="width:28px;height:2px;background:{c_hist};display:inline-block;border-radius:1px;border-bottom:2px dashed {c_hist};"></span>
            <span>Linea tratteggiata azzurra — Media storica</span>
          </div>
        </div>
        """

        st.markdown(legend_html, unsafe_allow_html=True)
    except Exception:
        # if anything fails rendering legend, silently skip
        pass

    # Explanation of the chart (user-facing documentation)
    explanation_md = f"""
    ### Come leggere questo grafico

    - Il grafico confronta l'andamento dell'anno in corso con il trend storico medio calcolato sui diversi anni disponibili.
    - Se selezioni **Tutti**, la media mensile è calcolata sulle percentuali di riempimento per ciascun invaso; in questo modo invasi molto grandi non sovrastano la media complessiva.
    - **Linea blu (continua)**: serie mensile dell'anno in corso ({pd.Timestamp.now().year}), mostra l'andamento reale mese per mese.
    - **Area azzurra semi-trasparente**: rappresenta la variabilità storica (Media ± 1 deviazione standard) per ogni mese. Contiene statisticamente il 68% dei valori storici osservati.
    - **Linea tratteggiata azzurra**: media storica precisa per ogni mese, calcolata su tutti gli anni disponibili.
    - L'ampiezza dell'area indica la variabilità climatica: area più ampia = maggiore incertezza/variabilità, area più stretta = comportamento più prevedibile.
    - Le percentuali sono mostrate come **🔋 Livello (%)** per facilitare la lettura e il confronto.

    """

    st.markdown(explanation_md)
    


# The page now only shows the trend line chart. Other helper views removed.
