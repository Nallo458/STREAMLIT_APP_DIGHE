"""
Sistema di Generazione Report
Genera report PDF e export Excel personalizzati
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import os
import sys
import io
try:
    from reportlab.lib import colors as rl_colors
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
except Exception:
    # reportlab not installed in the local/dev environment; keep module importable
    rl_colors = None
    A4 = None
    SimpleDocTemplate = None
    Table = None
    TableStyle = None
    Paragraph = None
    Spacer = None
    def getSampleStyleSheet():
        return {}
    class ParagraphStyle:
        def __init__(self, *a, **k):
            pass


# Import moduli interni
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from data_manager import get_database_connection
    from data_manager.database import get_latest_with_fill_percentage, compute_fill_percentage, get_historical_data
    from modules.config import apply_unified_theme, get_brand_colors, STATUS_THRESHOLDS
except Exception:
    # Fallbacks leggeri per consentire l'import del modulo in ambienti di sviluppo
    def get_database_connection():
        return None

    import pandas as _pd

    def get_latest_with_fill_percentage():
        return _pd.DataFrame()

    def compute_fill_percentage(df, *args, **kwargs):
        return df if df is not None else _pd.DataFrame()

    def get_historical_data(start_date, end_date):
        return _pd.DataFrame()

    def apply_unified_theme():
        return None

    def get_brand_colors():
        return {
            'primary': '#2e5090',
            'secondary': '#4A90E2',
            'dark': '#1c3a6b',
            'light': '#f0f4f8',
            'accent': '#4A90E2',
            'success': '#28a745',
            'warning': '#D97706',
            'danger': '#dc3545',
            'neutral': '#6c757d'
        }

    STATUS_THRESHOLDS = {
        'ottimale': 80,
        'buono': 60,
        'attenzione': 40
    }

def generate_summary_report():
    """Genera report riassuntivo della situazione invasi"""
    apply_unified_theme()
    colors = get_brand_colors()
    
    

    # Configurazione report (buttons now inside the card via forms)
    col1, col2 = st.columns(2)

    with col1:
        with st.container():
            st.markdown(f"""
            <div style='background: white; padding: 1.5rem; border-radius: 10px; 
                        border-left: 5px solid {colors['primary']}; box-shadow: 0 2px 10px rgba(0,0,0,0.1);'>
                <h3 style='color: {colors['primary']}; margin-top: 0;'>📄 Report PDF</h3>
                <p>Genera report istituzionali con grafici e analisi complete</p>
            </div>
            """, unsafe_allow_html=True)

            # place button inside a form so it's logically inside the card
            # NOTE: download_button is not allowed inside a form — we store the buffer in session_state
            # and render the download_button outside the form below.
            if 'pdf_report_buffer' not in st.session_state:
                st.session_state['pdf_report_buffer'] = None
                st.session_state['pdf_report_filename'] = None

            with st.form(key='pdf_report_form'):
                submit_pdf = st.form_submit_button("🔄 Genera Report PDF")
                if submit_pdf:
                    with st.spinner("Generazione report PDF..."):
                        pdf_buffer = generate_pdf_report()
                        if pdf_buffer:
                            st.session_state['pdf_report_buffer'] = pdf_buffer
                            st.session_state['pdf_report_filename'] = f"report_invasi_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
                            st.success("✅ Report PDF generato con successo! Scaricalo qui sotto.")

    with col2:
        with st.container():
            st.markdown(f"""
            <div style='background: white; padding: 1.5rem; border-radius: 10px; 
                        border-left: 5px solid {colors['secondary']}; box-shadow: 0 2px 10px rgba(0,0,0,0.1);'>
                <h3 style='color: {colors['secondary']}; margin-top: 0;'>📊 Export Excel</h3>
                <p>Esporta dati in formato Excel con analisi avanzate</p>
            </div>
            """, unsafe_allow_html=True)

            if 'excel_report_buffer' not in st.session_state:
                st.session_state['excel_report_buffer'] = None
                st.session_state['excel_report_filename'] = None

            with st.form(key='excel_export_form'):
                submit_excel = st.form_submit_button("🔄 Genera Export Excel")
                if submit_excel:
                    with st.spinner("Generazione export Excel..."):
                        excel_buffer = generate_excel_export()
                        if excel_buffer:
                            st.session_state['excel_report_buffer'] = excel_buffer
                            st.session_state['excel_report_filename'] = f"dati_invasi_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
                            st.success("✅ Export Excel generato con successo! Scaricalo qui sotto.")

    # Advanced configuration and preview removed per user request.
    # Render download buttons outside the forms (Streamlit forbids download_button inside forms)
    with col1:
        if st.session_state.get('pdf_report_buffer'):
            st.download_button(
                label="📥 Scarica Report PDF",
                data=st.session_state['pdf_report_buffer'],
                file_name=st.session_state.get('pdf_report_filename', 'report_invasi.pdf'),
                mime="application/pdf",
                key='download_pdf_button'
            )

    with col2:
        if st.session_state.get('excel_report_buffer'):
            st.download_button(
                label="📥 Scarica Export Excel",
                data=st.session_state['excel_report_buffer'],
                file_name=st.session_state.get('excel_report_filename', 'dati_invasi.xlsx'),
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key='download_excel_button'
            )

    # Show the user-facing short explanation for reporting
    try:
        _reporting_user_explanation()
    except Exception:
        pass

def generate_pdf_report():
    """Genera report PDF professionale utilizzando i dati e i calcoli centralizzati.

    Usa `get_latest_with_fill_percentage()` per garantire che la percentuale di riempimento
    sia quella calcolata nella logica centrale in `database.py`.
    """
    # If reportlab is missing, return early with a helpful message
    if rl_colors is None or SimpleDocTemplate is None:
        st.error("❌ Report PDF non disponibile: pacchetto 'reportlab' non installato nel container/ambiente.")
        return None

    try:
        # Buffer per il PDF
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        # Brand colors and thresholds
        theme = get_brand_colors()

        def _rl_hex(hex_str):
            """Return a reportlab color object when available, otherwise return the hex string."""
            if rl_colors:
                try:
                    return rl_colors.HexColor(hex_str)
                except Exception:
                    return rl_colors.black
            return hex_str
        
        # Stile personalizzato
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            textColor=rl_colors.HexColor(theme.get('primary', '#2E5090')),
            alignment=1
        )
        
        # Titolo
        title = Paragraph("Report Monitoraggio Invasi", title_style)
        story.append(title)
        story.append(Spacer(1, 12))
        
        # Data generazione
        date_style = ParagraphStyle('DateStyle', parent=styles['Normal'], alignment=1)
        date_p = Paragraph(f"Generato il: {datetime.now().strftime('%d/%m/%Y alle %H:%M')}", date_style)
        story.append(date_p)
        story.append(Spacer(1, 20))
        
        # Recupera dati usando la funzione centralizzata
        df = get_latest_with_fill_percentage()
        if df is None or df.empty:
            st.error("Nessun dato disponibile per generare il report PDF.")
            return None

        # Tabella riassuntiva
        header_style = ParagraphStyle('HeaderStyle', parent=styles['Heading2'], textColor=rl_colors.HexColor(theme.get('primary', '#2E5090')))
        table_header = Paragraph("Situazione Attuale Invasi", header_style)
        story.append(table_header)
        story.append(Spacer(1, 10))

        table_data = [['Invaso', 'Livello (m³)', 'Capacità Max', '% Riempimento', 'Stato']]
        for _, row in df.iterrows():
            perc = row.get('livello_attuale', 0)
            if perc is None:
                perc = 0
            # Use centralized thresholds
            try:
                ott = STATUS_THRESHOLDS.get('ottimale', 80)
                buon = STATUS_THRESHOLDS.get('buono', 60)
                atten = STATUS_THRESHOLDS.get('attenzione', 40)
            except Exception:
                ott, buon, atten = 80, 60, 40

            if perc >= ott:
                stato = f"🟢 Ottimo"
            elif perc >= buon:
                stato = f"🟡 Buono"
            elif perc >= atten:
                stato = f"🟠 Attenzione"
            else:
                stato = f"🔴 Critico"

            table_data.append([
                row.get('invaso_nome', ''),
                f"{row.get('volume_netto_mc', 0):,.0f}",
                f"{row.get('capacita_max', 0):,.0f}",
                f"{perc:.1f}%",
                stato
            ])

        table = Table(table_data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), rl_colors.HexColor(theme.get('primary', '#2E5090'))),
            ('TEXTCOLOR', (0, 0), (-1, 0), rl_colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), rl_colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, rl_colors.black)
        ]))

        story.append(table)
        story.append(Spacer(1, 20))

        # Statistiche generali
        stats_header = Paragraph("Statistiche Generali", header_style)
        story.append(stats_header)
        story.append(Spacer(1, 10))

        total_capacity = df['capacita_max'].fillna(0).sum()
        total_current = df['volume_netto_mc'].fillna(0).sum()
        avg_fill = (total_current / total_capacity) * 100 if total_capacity and total_capacity > 0 else 0

        # Use thresholds from config for summary stats
        try:
            ott = STATUS_THRESHOLDS.get('ottimale', 80)
            buon = STATUS_THRESHOLDS.get('buono', 60)
            atten = STATUS_THRESHOLDS.get('attenzione', 40)
        except Exception:
            ott, buon, atten = 80, 60, 40

        stats_data = [
            ['Numero Invasi Monitorati', str(len(df))],
            ['Capacità Totale', f"{total_capacity:,.0f} m³"],
            ['Volume Attuale Totale', f"{total_current:,.0f} m³"],
            ['Riempimento Medio', f"{avg_fill:.1f}%"],
            ['Invasi in Stato Critico', str(len(df[df['livello_attuale'] < atten]))],
            ['Invasi in Stato Ottimale', str(len(df[df['livello_attuale'] >= ott]))]
        ]

        stats_table = Table(stats_data)
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), rl_colors.HexColor(theme.get('light', '#E3F2FD'))),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, rl_colors.black)
        ]))

        story.append(stats_table)

        # Genera PDF
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()

    except Exception as e:
        st.error(f"❌ Errore generazione PDF: {str(e)}")
        return None

def generate_excel_export():
    """Genera export Excel completo usando i calcoli centralizzati."""
    try:
        buffer = io.BytesIO()
        theme = get_brand_colors()

        with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
            # Situazione attuale
            df_current = get_latest_with_fill_percentage()
            if df_current is None or df_current.empty:
                st.error("Nessun dato disponibile per generare l'export Excel.")
                return None

            # Rimuoviamo colonne derivate non necessarie all'export
            drop_cols = [
                'py_volume_netto_mc', 'pm_volume_netto_mc', 'pw_volume_netto_mc',
                'py_pioggia_mm', 'pm_pioggia_mm', 'pw_pioggia_mm'
            ]
            df_current_to_save = df_current.copy()
            for c in drop_cols:
                if c in df_current_to_save.columns:
                    df_current_to_save = df_current_to_save.drop(columns=[c])

            df_current_to_save = df_current_to_save.rename(columns={
                'DS_INVASO': 'nome_invaso',
                'invaso_nome': 'nome_invaso'
            })
            df_current_to_save.to_excel(writer, sheet_name='Situazione Attuale', index=False)

            # Serie storica (ultimi 90 giorni)
            # Proviamo a usare get_historical_data se disponibile
            try:
                end_date = datetime.now().date()
                start_date = end_date - timedelta(days=90)
                df_historical = get_historical_data(start_date, end_date)
                # assicuriamo percentuale calcolata
                df_historical = compute_fill_percentage(df_historical, volume_col='volume_netto_mc', capacity_col='capacita_max', result_col='livello_attuale')
                # Rimuoviamo colonne derivate non necessarie all'export storico
                for c in drop_cols:
                    if c in df_historical.columns:
                        df_historical = df_historical.drop(columns=[c])
                df_historical.to_excel(writer, sheet_name='Serie Storica', index=False)
            except Exception:
                # Fallback: scriviamo solo la situazione attuale
                pass

            # Statistiche
            stats_data = {
                'Metrica': [
                    'Numero Invasi',
                    'Capacità Totale (m³)',
                    'Volume Attuale (m³)',
                    'Riempimento Medio (%)',
                    'Invasi Critici (<40%)',
                    'Invasi Ottimali (>80%)'
                ],
                'Valore': [
                    len(df_current),
                    df_current['capacita_max'].fillna(0).sum(),
                    df_current['volume_netto_mc'].fillna(0).sum(),
                    round((df_current['volume_netto_mc'].fillna(0).sum() / df_current['capacita_max'].fillna(0).sum()) * 100, 1) if df_current['capacita_max'].fillna(0).sum() > 0 else 0,
                    len(df_current[df_current['livello_attuale'] < 40]),
                    len(df_current[df_current['livello_attuale'] > 80])
                ]
            }

            df_stats = pd.DataFrame(stats_data)
            df_stats.to_excel(writer, sheet_name='Statistiche', index=False)

            # Formatting
            workbook = writer.book
            header_format = workbook.add_format({
                'bold': True,
                'text_wrap': True,
                'valign': 'top',
                'fg_color': theme.get('primary', '#2E5090'),
                'font_color': 'white',
                'border': 1
            })

            for sheet_name in ['Situazione Attuale', 'Serie Storica', 'Statistiche']:
                try:
                    worksheet = writer.sheets[sheet_name]
                    cols = df_current.columns.values if sheet_name == 'Situazione Attuale' else df_historical.columns.values if sheet_name == 'Serie Storica' and 'df_historical' in locals() else df_stats.columns.values
                    for col_num, value in enumerate(cols):
                        worksheet.write(0, col_num, value, header_format)
                        worksheet.set_column(col_num, col_num, 15)
                except Exception:
                    # sheet may not exist in fallback
                    pass

        buffer.seek(0)
        return buffer.getvalue()

    except Exception as e:
        st.error(f"❌ Errore generazione Excel: {str(e)}")
        return None


# Short user-facing explanation to appear at the end of the Reporting page
def _reporting_user_explanation():
    """Mostra un breve box esplicativo rivolto agli utenti non tecnici."""
    try:
        st.markdown("""
        ### Come usare la sezione Report

        - I report (PDF / Excel) vengono generati usando i dati più recenti disponibili dal sistema.
        - Le percentuali di riempimento visibili nei report sono etichettate come **🔋 Livello (%)** e rappresentano la stima del riempimento rispetto alla capacità massima dell'invaso.
        - Se i dati storici sono disponibili, l'export includerà anche la serie storica (ultimi 90 giorni) per analisi in Excel.
        - In caso di errori nella generazione, riprova più tardi o contatta l'amministratore.
        """, unsafe_allow_html=True)
    except Exception:
        pass



# La funzione `generate_custom_report` è stata rimossa per semplificare il flusso.


