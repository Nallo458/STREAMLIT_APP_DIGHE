"""
Dashboard Map Deck.gl - Versione completamente riscritta e pulita
"""

import streamlit as st
import pandas as pd
import numpy as np
import math

try:
    import pydeck as pdk
    PYDECK_AVAILABLE = True
except ImportError:
    PYDECK_AVAILABLE = False

# Import cache unificato per performance ottimizzate
try:
    from data_manager.unified_data_cache import unified_cache
    UNIFIED_CACHE_AVAILABLE = True
except ImportError:
    from data_manager import get_invasi_data, get_comparative_analysis, get_latest_with_fill_percentage
    UNIFIED_CACHE_AVAILABLE = False

# Import thresholds/colors from config if available
try:
    from modules.config import STATUS_THRESHOLDS, get_brand_colors
    THEME = get_brand_colors()
except Exception:
    STATUS_THRESHOLDS = {'ottimale': 75, 'buono': 50, 'attenzione': 25}
    THEME = {'primary': '#2e5090', 'success': '#2ECC71', 'warning': '#F39C12', 'accent': '#E67E22', 'danger': '#E74C3C'}


def show_advanced_invasi_map(invasi_data=None):
    """
    Visualizzazione mappa invasi con PyDeck - Versione ottimizzata con cache unificato
    """
    
    if not PYDECK_AVAILABLE:
        st.error("❌ PyDeck non disponibile. Installare con: pip install pydeck")
        return
    
    try:
        # 1. CARICAMENTO DATI CON CACHE UNIFICATO
        if UNIFIED_CACHE_AVAILABLE:
            # Usa cache unificato - molto più veloce!
            data = unified_cache.get_latest_data()
            
            if data.empty:
                st.warning("⚠️ Nessun dato disponibile")
                return
            
        else:
            # Fallback al metodo tradizionale (più lento)
            if invasi_data is None:
                invasi_data = get_invasi_data()

            if invasi_data is None or invasi_data.empty:
                st.warning("⚠️ Nessun dato invasi disponibile")
                return

            # Preferiamo usare i dati più recenti (volume) già arricchiti con la percentuale
            try:
                latest_with_lvl = get_latest_with_fill_percentage()
            except Exception:
                latest_with_lvl = pd.DataFrame()

            if latest_with_lvl is not None and not latest_with_lvl.empty:
                # Unisci lat/lng e nome dagli invasi (livello_attuale già calcolato)
                data = invasi_data.merge(
                    latest_with_lvl[['invaso_id', 'livello_attuale', 'volume_netto_mc']],
                    on='invaso_id',
                    how='left'
                )
            else:
                # Se non abbiamo misure recenti, proviamo get_comparative_analysis come fallback
                comparative_data = get_comparative_analysis()
                if not comparative_data.empty:
                    data = invasi_data.merge(
                        comparative_data[['invaso_id', 'livello_attuale']],
                        on='invaso_id',
                        how='left'
                    )
                else:
                    data = invasi_data.copy()
                    data['livello_attuale'] = 50.0
        
        # 2. PULIZIA E VALIDAZIONE DATI OTTIMIZZATA
        if UNIFIED_CACHE_AVAILABLE:
            # I dati dal cache sono già puliti e validati!
            # Verifica solo che abbiamo i campi necessari
            required_fields = ['lat', 'lng', 'livello_attuale', 'invaso_nome', 'capacita_max']
            missing_fields = [field for field in required_fields if field not in data.columns]
            
            if missing_fields:
                st.error(f"❌ Campi mancanti: {missing_fields}")
                return
                
            # I dati sono già puliti, facciamo solo controlli base
            data = data.dropna(subset=['lat', 'lng'])
            
            if data.empty:
                st.warning("⚠️ Nessuna coordinata valida disponibile")
                return
            
        else:
            # Metodo tradizionale per pulizia dati
            # Converti tutto a numerico in modo sicuro
            data['lat'] = pd.to_numeric(data['lat'], errors='coerce')
            data['lng'] = pd.to_numeric(data['lng'], errors='coerce') 
            data['capacita_max'] = pd.to_numeric(data['capacita_max'], errors='coerce')
            data['livello_attuale'] = pd.to_numeric(data['livello_attuale'], errors='coerce')
            
            # Rimuovi righe con coordinate mancanti
            data = data.dropna(subset=['lat', 'lng'])
            
            if data.empty:
                st.warning("⚠️ Nessuna coordinata valida trovata")
                return
            
            # Riempi valori mancanti
            data['capacita_max'] = data['capacita_max'].fillna(100000)
            data['livello_attuale'] = data['livello_attuale'].fillna(50.0)
            data['invaso_nome'] = data['invaso_nome'].fillna('Invaso Sconosciuto')
        
        # 3. PREPARAZIONE DATI PER PYDECK OTTIMIZZATA
        if UNIFIED_CACHE_AVAILABLE and 'radius_log' in data.columns and 'color_rgba' in data.columns:
            # Usa i valori precalcolati dal cache - molto più veloce!
            data['radius'] = data['radius_log']
            data['color'] = data['color_rgba']
            
        else:
            # Calcola il raggio basato sulla capacità (logaritmico migliorato)
            
            def calculate_radius(capacity, size_multiplier=3.0):
                """
                Calcola il raggio del punto sulla mappa usando una scala logaritmica
                """
                try:
                    if pd.isna(capacity) or capacity <= 0:
                        return 1500  # Raggio di default
                    
                    # Usa scala logaritmica per una migliore distribuzione visiva
                    log_capacity = math.log10(max(capacity, 1))
                    
                    # Normalizza il logaritmo su una scala da 500 a 4000 metri
                    min_radius = 500
                    max_radius = 4000
                    
                    # Range di log capacità (da 1 a 9 circa per le capacità tipiche)
                    min_log = 1  # log10(10)
                    max_log = 9  # log10(1,000,000,000)
                    
                    # Calcola raggio normalizzato
                    normalized = min(max((log_capacity - min_log) / (max_log - min_log), 0), 1)
                    radius = min_radius + normalized * (max_radius - min_radius)
                    
                    # Applica moltiplicatore di dimensione
                    return radius * size_multiplier
                    
                except Exception as e:
                    return 1500  # Fallback sicuro
            
            data['radius'] = data['capacita_max'].apply(lambda x: calculate_radius(x, 3.0))
            
            # Calcola colori basati sul livello (con opacità migliorata)
            def get_color_for_percentage(percentage):
                """
                Calcola il colore RGBA basato sulla percentuale di riempimento
                con opacità dinamica per migliore visibilità
                """
                try:
                    # Normalizza percentuale
                    perc = max(0, min(100, float(percentage)))
                    
                    # Calcola opacità basata sulla percentuale (più alta = più opaca)
                    opacity = int(200 * (perc / 100))  # Da 0 a 200
                    opacity = max(120, min(255, opacity))  # Assicura visibilità minima
                    
                    # Colori con gradazioni migliorate
                    if perc >= 75:
                        return [46, 160, 67, opacity]    # Verde intenso
                    elif perc >= 50:
                        return [255, 193, 7, opacity]    # Giallo dorato
                    elif perc >= 25:
                        return [255, 111, 0, opacity]    # Arancione vivace
                    else:
                        return [244, 67, 54, opacity]    # Rosso intenso
                        
                except Exception:
                    return [128, 128, 128, 150]  # Grigio di default
            
            data['color'] = data['livello_attuale'].apply(get_color_for_percentage)
        
        # Prepara tooltip dettagliato
        def create_detailed_tooltip(row):
            """
            Crea tooltip dettagliato per ogni invaso
            """
            nome = row.get('invaso_nome', 'N/A')
            livello = row.get('livello_attuale', 0)
            capacita = row.get('capacita_max', 0)
            
            # Stato basato sul livello (soglie centralizzate in config)
            try:
                ott = STATUS_THRESHOLDS.get('ottimale', 75)
                buon = STATUS_THRESHOLDS.get('buono', 50)
                atten = STATUS_THRESHOLDS.get('attenzione', 25)
            except Exception:
                ott, buon, atten = 75, 50, 25

            if livello >= ott:
                stato = "🟢 Ottimale"
                colore_stato = THEME.get('success', '#2ECC71')
            elif livello >= buon:
                stato = "🟡 Buono"
                colore_stato = THEME.get('warning', '#F39C12')
            elif livello >= atten:
                stato = "🟠 Attenzione"
                colore_stato = THEME.get('accent', '#E67E22')
            else:
                stato = "🔴 Critico"
                colore_stato = THEME.get('danger', '#E74C3C')
            
            # Formatta capacità
            if capacita >= 1000000:
                cap_formatted = f"{capacita/1000000:.1f}M m³"
            elif capacita >= 1000:
                cap_formatted = f"{capacita/1000:.1f}K m³"
            else:
                cap_formatted = f"{capacita:.0f} m³"
            
            tooltip_html = f"""
            <div style='background: linear-gradient(145deg, #2c3e50, #34495e); 
                        border-radius: 12px; 
                        padding: 15px; 
                        box-shadow: 0 8px 32px rgba(0,0,0,0.3);
                        border: 1px solid rgba(255,255,255,0.1);
                        font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;'>
                <h3 style='color: #ecf0f1; margin: 0 0 10px 0; font-size: 16px; font-weight: 600;'>
                    {nome}
                </h3>
                <div style='color: #bdc3c7; font-size: 13px; line-height: 1.6;'>
                    <div style='margin: 5px 0;'>
                        <span style='color: {colore_stato}; font-weight: 600;'>{stato}</span>
                    </div>
                    <div style='margin: 5px 0;'>
                        📊 <strong>Riempimento:</strong> {livello:.1f}%
                    </div>
                    <div style='margin: 5px 0;'>
                        🌊 <strong>Capacità:</strong> {cap_formatted}
                    </div>
                </div>
            </div>
            """
            
            return tooltip_html
        
        data['tooltip'] = data.apply(create_detailed_tooltip, axis=1)
        
        # 4. CREAZIONE LAYER PYDECK
        layer = pdk.Layer(
            'ScatterplotLayer',
            data=data,
            get_position=['lng', 'lat'],  # Nota: lng prima di lat per PyDeck
            get_color='color',
            get_radius='radius',
            pickable=True,
            auto_highlight=True
        )
        
        # 5. CONFIGURAZIONE VISTA
        # Centro della mappa
        center_lat = data['lat'].mean()
        center_lng = data['lng'].mean()
        
        view_state = pdk.ViewState(
            latitude=center_lat,
            longitude=center_lng,
            zoom=7,
            pitch=0,
            bearing=0
        )
        
        # 6. CREAZIONE DECK
        deck = pdk.Deck(
            layers=[layer],
            initial_view_state=view_state,
            map_style=pdk.map_styles.LIGHT,  # Usa lo stile light predefinito di PyDeck
            tooltip={
                'html': '{tooltip}',
                'style': {
                    'backgroundColor': 'transparent',
                    'border': 'none',
                    'padding': '0',
                    'borderRadius': '0'
                }
            }
        )
        
        # 7. VISUALIZZAZIONE
        st.pydeck_chart(deck, use_container_width=True)  # PyDeck non supporta width='stretch'

        # 8. TABELLA ESPLICATIVA
        st.markdown("### 📋 Dettagli Stati Invasi")

        tabella_info = pd.DataFrame({
            '🎨 Colore': ['🟢 Verde', '🟡 Giallo', '🟠 Arancione', '🔴 Rosso'],
            '� Livello (%)': ['≥ 75%', '50% - 74%', '25% - 49%', '< 25%'],
            '⚡ Stato': ['Ottimale', 'Buono', 'Attenzione', 'Critico'],
            '📝 Descrizione': [
                'Invaso in condizioni ideali, riserve abbondanti',
                'Invaso in buone condizioni, livelli adeguati', 
                'Invaso sotto attenzione, monitoraggio necessario',
                'Invaso in stato critico, interventi urgenti'
            ]
        })
        
        st.dataframe(
            tabella_info,
            width='stretch',
            hide_index=True,
            column_config={
                '🎨 Colore': st.column_config.TextColumn(width="small"),
                '� Livello (%)': st.column_config.TextColumn(width="small"),
                '⚡ Stato': st.column_config.TextColumn(width="small"),
                '📝 Descrizione': st.column_config.TextColumn(width="large")
            }
        )
        
    except Exception as e:
        st.error("❌ Errore nella visualizzazione della mappa")
        st.error(f"🔍 Dettaglio errore: {str(e)}")
        st.info("💡 Suggerimento: Ricarica la pagina")
        
        # Debug info aggiuntiva
        with st.expander("🔧 Informazioni Debug"):
            st.write(f"**Tipo errore:** {type(e).__name__}")
            st.write(f"**Messaggio:** {str(e)}")
            st.write(f"**PyDeck disponibile:** {PYDECK_AVAILABLE}")
            st.write(f"**Cache unificato disponibile:** {UNIFIED_CACHE_AVAILABLE}")
            
            import traceback
            st.code(traceback.format_exc())

    # User-facing explanatory block (non-technical)
    try:
        explanation = """
        ### Come leggere la mappa degli invasi

        - I punti sulla mappa rappresentano gli invasi monitorati; il colore indica lo stato di riempimento.
        - La colonna visibile **🔋 Livello (%)** mostra la percentuale di riempimento rispetto alla capacità massima dell'invaso.
        - Il raggio dei punti è proporzionale alla capacità dell'invaso per aiutare a identificare quelli più rilevanti.
        - Tooltip dettagliati (clic o hover) mostrano il nome, il livello e la capacità dell'invaso.
        - Se i dati recenti non sono disponibili, la mappa mostrerà valori di fallback; ricarica la pagina per aggiornare.
        """
        st.markdown(explanation)
    except Exception:
        pass