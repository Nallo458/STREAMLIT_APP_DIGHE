"""
Unified Data Cache System - Sistema di Cache Unificato per Performance
Sistema di Monitoraggio Invasi - Leukòs Studio

SCOPO: Cache unificato che combina FACT_Dighe + DIM_Dighe con calcoli precalcolati
       per alleggerire drasticamente l'applicazione ed eliminare calcoli on-the-fly

STRATEGIA:
1. Combina FACT_Dighe e DIM_Dighe in un unico DataFrame
2. Precalcola tutti i KPI necessari (variazioni, percentuali, trend)
3. Cache il risultato per 1 ora con aggiornamento automatico
4. Elimina dipendenza da V_Dighe_app per operazioni standard
5. Calcoli on-demand solo per analisi specifiche avanzate

PERFORMANCE GOAL: 
- Riduzione 90% tempi di caricamento
- Da 10-15 secondi a <2 secondi per dashboard standard
- Cache hit rate > 95%
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import streamlit as st
from sqlalchemy import text
import logging
from data_manager import cache_manager

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class UnifiedDataCache:
    """
    Sistema di cache unificato per dati invasi con calcoli precalcolati
    """
    
    def __init__(self):
        self.cache_duration = 3600  # 1 ora in secondi
        self.cache_key = 'unified_invasi_data'
        self.last_update = None
        
    def get_unified_data(self, months_back=12):
        """
        Ottiene il dataset unificato con tutti i calcoli precalcolati
        
        Args:
            months_back (int): Numero di mesi di dati storici da includere
            
        Returns:
            pd.DataFrame: Dataset unificato con tutti i KPI precalcolati
        """
        
        # Genera chiave cache basata su ETL schedule (aggiornamenti alle 19:00 UTC)
        cache_key = self._get_etl_aligned_cache_key(months_back)
        return cache_manager.get_or_execute(
            cache_key, 
            self._fetch_unified_data_from_db, 
            months_back
        )
    
    def _get_etl_aligned_cache_key(self, months_back):
        """
        Genera chiave cache allineata con i processi ETL che aggiornano alle 19:00 UTC
        
        Basato sul crontab condiviso:
        - ETL girano alle ore specifiche durante il giorno
        - Cache valida fino alle 19:00 UTC quando i dati vengono aggiornati
        
        Args:
            months_back (int): Numero di mesi per identificare univocamente la query
            
        Returns:
            str: Chiave cache con timestamp ETL-aligned
        """
        from datetime import datetime, timezone, timedelta
        
        now_utc = datetime.now(timezone.utc)
        
        # Cache valida dalle 19:00 UTC del giorno corrente alle 18:59 UTC del giorno successivo
        # Questo si allinea con il timing degli ETL che aggiornano i dati
        if now_utc.hour >= 19:
            # Dopo le 19:00 UTC, uso la data corrente (dati aggiornati)
            cache_date = now_utc.date()
        else:
            # Prima delle 19:00 UTC, uso la data del giorno precedente (dati non ancora aggiornati)
            cache_date = (now_utc - timedelta(days=1)).date()
        
        return f'unified_data_{months_back}m_{cache_date.strftime("%Y%m%d")}'
    
    def _fetch_unified_data_from_db(self, months_back=12):
        """
        Ottiene il dataset unificato con tutti i calcoli precalcolati
        
        Args:
            months_back (int): Numero di mesi di dati storici da includere
            
        Returns:
            pd.DataFrame: Dataset unificato con tutti i KPI precalcolati
        """
        
        try:
            from data_manager import get_sqlalchemy_engine
            engine = get_sqlalchemy_engine()
            
            if not engine:
                st.error("❌ Impossibile connettersi al database")
                return pd.DataFrame()
            
            # 1. QUERY UNIFICATA: FACT_Dighe + DIM_Dighe + Calcoli temporali
            unified_query = f"""
            WITH latest_data AS (
                -- Ultimi {months_back} mesi di dati
                SELECT 
                    fd.data,
                    fd.invaso_id,
                    dd.nome as invaso_nome,
                    dd.codice,
                    dd.capacita_max,
                    dd.latitudine as lat,
                    dd.longitudine as lng,
                    fd.quota_slm,
                    fd.variazione_giorno_cm,
                    fd.volume_lordo_mc,
                    fd.volume_netto_mc as volume_attuale,
                    fd.pioggia_mm as pioggia_attuale,
                    fd.neve_cm,
                    
                    -- Calcolo percentuale riempimento
                    ROUND(
                        CASE 
                            WHEN dd.capacita_max > 0 
                            THEN (fd.volume_netto_mc / dd.capacita_max) * 100 
                            ELSE 0 
                        END, 2
                    ) as livello_attuale,
                    
                    -- Row number per identificare record più recenti
                    ROW_NUMBER() OVER (
                        PARTITION BY fd.invaso_id 
                        ORDER BY fd.data DESC
                    ) as rn_latest,
                    
                    -- Lag per calcoli variazioni (COMPLETO COME DATABASE ORIGINALE)
                    LAG(fd.volume_netto_mc, 1) OVER (
                        PARTITION BY fd.invaso_id 
                        ORDER BY fd.data
                    ) as volume_giorno_prima,
                    
                    LAG(fd.volume_netto_mc, 7) OVER (
                        PARTITION BY fd.invaso_id 
                        ORDER BY fd.data
                    ) as volume_settimana_prima,
                    
                    LAG(fd.volume_netto_mc, 30) OVER (
                        PARTITION BY fd.invaso_id 
                        ORDER BY fd.data
                    ) as volume_mese_prima,
                    
                    -- Prefer PY_VOLUME_NETTO_MC from V_Dighe_app when available; fallback to LAG over FACT_Dighe
                    COALESCE(vp.PY_VOLUME_NETTO_MC,
                        LAG(fd.volume_netto_mc, 365) OVER (
                            PARTITION BY fd.invaso_id 
                            ORDER BY fd.data
                        )
                    ) as volume_anno_prima,
                    
                    -- Lag per piogge (COME DATABASE ORIGINALE)
                    LAG(fd.pioggia_mm, 7) OVER (
                        PARTITION BY fd.invaso_id 
                        ORDER BY fd.data
                    ) as pioggia_settimana_prima,
                    
                    LAG(fd.pioggia_mm, 30) OVER (
                        PARTITION BY fd.invaso_id 
                        ORDER BY fd.data
                    ) as pioggia_mese_prima,
                    
                    LAG(fd.pioggia_mm, 365) OVER (
                        PARTITION BY fd.invaso_id 
                        ORDER BY fd.data
                    ) as pioggia_anno_prima
                    
                FROM FACT_Dighe fd
                INNER JOIN DIM_Dighe dd ON fd.invaso_id = dd.id
                -- join a view subquery per recuperare i campi PY/PM/PW corrispondenti alla data
                LEFT JOIN (
                    SELECT CD_INVASO, DT_RIFERIMENTO, PY_VOLUME_NETTO_MC
                    FROM V_Dighe_app
                ) vp ON vp.CD_INVASO = fd.invaso_id AND vp.DT_RIFERIMENTO = fd.data
                WHERE fd.data >= DATE_SUB(CURDATE(), INTERVAL {months_back} MONTH)
                AND fd.volume_netto_mc IS NOT NULL
                ORDER BY fd.invaso_id, fd.data
            ),
            
            calculated_data AS (
                SELECT 
                    *,
                    -- Variazioni percentuali precalcolate (NOMENCLATURA ORIGINALE COMPLETA)
                    CASE 
                        WHEN volume_giorno_prima > 0 
                        THEN ROUND(
                            ((volume_attuale - volume_giorno_prima) / volume_giorno_prima) * 100, 2
                        )
                        ELSE 0 
                    END as variazione_giornaliera,
                    
                    CASE 
                        WHEN volume_settimana_prima > 0 
                        THEN ROUND(
                            ((volume_attuale - volume_settimana_prima) / volume_settimana_prima) * 100, 2
                        )
                        ELSE 0 
                    END as variazione_7giorni,
                    
                    CASE 
                        WHEN volume_mese_prima > 0 
                        THEN ROUND(
                            ((volume_attuale - volume_mese_prima) / volume_mese_prima) * 100, 2
                        )
                        ELSE 0 
                    END as variazione_30giorni,
                    
                    CASE 
                        WHEN volume_anno_prima > 0 
                        THEN ROUND(
                            ((volume_attuale - volume_anno_prima) / volume_anno_prima) * 100, 2
                        )
                        ELSE 0 
                    END as variazione_annuale,
                    
                    -- Alias per compatibilità con database originale
                    volume_settimana_prima as volume_settimana_precedente,
                    volume_mese_prima as volume_mese_precedente,
                    volume_anno_prima as volume_anno_precedente,
                    pioggia_settimana_prima as pioggia_settimana_precedente,
                    pioggia_mese_prima as pioggia_mese_precedente,
                    pioggia_anno_prima as pioggia_anno_precedente,
                    
                    -- Classificazione stato
                    CASE 
                        WHEN livello_attuale >= 75 THEN 'Ottimale'
                        WHEN livello_attuale >= 50 THEN 'Buono'
                        WHEN livello_attuale >= 25 THEN 'Attenzione'
                        ELSE 'Critico'
                    END as stato_invaso,
                    
                    -- Efficienza (rapporto volume/capacità normalizzato)
                    ROUND(livello_attuale / 100, 3) as efficienza
                    
                FROM latest_data
            )
            
            SELECT * FROM calculated_data
            ORDER BY invaso_id, data DESC
            """
            
            logger.info(f"Esecuzione query unificata per ultimi {months_back} mesi...")
            start_time = datetime.now()
            
            # Esegui query e ottieni DataFrame
            df = pd.read_sql(text(unified_query), engine)
            
            end_time = datetime.now()
            execution_time = (end_time - start_time).total_seconds()
            logger.info(f"Query completata in {execution_time:.2f} secondi. Records: {len(df)}")
            
            if df.empty:
                logger.warning("Nessun dato restituito dalla query unificata")
                return pd.DataFrame()
            
            # 2. POST-PROCESSING: Calcoli aggiuntivi e ottimizzazioni
            df = self._post_process_data(df)
            
            # 3. VALIDAZIONE E PULIZIA
            df = self._validate_and_clean_data(df)
            
            # 4. METADATA
            df.attrs['last_update'] = datetime.now()
            df.attrs['months_back'] = months_back
            df.attrs['total_records'] = len(df)
            df.attrs['unique_invasi'] = df['invaso_id'].nunique()
            
            logger.info(f"Cache unificato generato: {len(df)} records, {df['invaso_id'].nunique()} invasi")
            
            return df
            
        except Exception as e:
            logger.error(f"Errore nella generazione cache unificato: {e}")
            st.error(f"❌ Errore cache unificato: {str(e)}")
            return pd.DataFrame()
    
    def _post_process_data(self, df):
        """
        Post-processing per calcoli aggiuntivi e ottimizzazioni
        """
        try:
            # Assicurati che le date siano nel formato corretto
            df['data'] = pd.to_datetime(df['data'])
            
            # Aggiungi informazioni temporali
            df['anno'] = df['data'].dt.year
            df['mese'] = df['data'].dt.month
            df['giorno_settimana'] = df['data'].dt.dayofweek
            df['stagione'] = df['mese'].apply(self._get_season)
            
            # Normalizza coordinate per compatibilità mapping
            df['lat'] = pd.to_numeric(df['lat'], errors='coerce')
            df['lng'] = pd.to_numeric(df['lng'], errors='coerce')
            
            # Calcoli per mappa (radius logaritmico)
            df['radius_log'] = df['capacita_max'].apply(
                lambda x: self._calculate_log_radius(x) if pd.notna(x) else 1500
            )
            
            # Colori per mappa basati su livello
            df['color_rgba'] = df['livello_attuale'].apply(self._get_color_for_level)
            
            # Flag per dati più recenti (ultimi 7 giorni)
            max_date = df['data'].max()
            df['is_recent'] = df['data'] >= (max_date - timedelta(days=7))
            
            return df
            
        except Exception as e:
            logger.error(f"Errore nel post-processing: {e}")
            return df
    
    def _validate_and_clean_data(self, df):
        """
        Validazione e pulizia dei dati
        """
        try:
            initial_records = len(df)
            
            # Rimuovi record con coordinate non valide
            df = df.dropna(subset=['lat', 'lng'])
            
            # Rimuovi record con capacità non valide
            df = df[df['capacita_max'] > 0]
            
            # Limita valori anomali per percentuali
            df['livello_attuale'] = df['livello_attuale'].clip(0, 150)  # Max 150% per gestire straripamenti
            
            # Sostituisci NaN nelle variazioni con 0
            variazione_cols = ['variazione_giornaliera_perc', 'variazione_settimanale_perc', 'variazione_mensile_perc']
            for col in variazione_cols:
                if col in df.columns:
                    df[col] = df[col].fillna(0)
            
            final_records = len(df)
            if final_records < initial_records:
                logger.info(f"Pulizia dati: {initial_records - final_records} record rimossi")
            
            return df
            
        except Exception as e:
            logger.error(f"Errore nella validazione dati: {e}")
            return df
    
    def _get_season(self, month):
        """Determina la stagione dal mese"""
        if month in [12, 1, 2]:
            return 'Inverno'
        elif month in [3, 4, 5]:
            return 'Primavera'
        elif month in [6, 7, 8]:
            return 'Estate'
        else:
            return 'Autunno'
    
    def _calculate_log_radius(self, capacity, size_multiplier=3.0):
        """
        Calcola raggio logaritmico per visualizzazione mappa
        """
        try:
            if pd.isna(capacity) or capacity <= 0:
                return 1500
            
            import math
            log_capacity = math.log10(max(capacity, 1))
            min_radius, max_radius = 500, 4000
            min_log, max_log = 1, 9
            
            normalized = min(max((log_capacity - min_log) / (max_log - min_log), 0), 1)
            radius = min_radius + normalized * (max_radius - min_radius)
            
            return radius * size_multiplier
            
        except Exception:
            return 1500
    
    def _get_color_for_level(self, level):
        """
        Restituisce colore RGBA per livello di riempimento
        """
        try:
            level = max(0, min(100, float(level)))
            opacity = int(200 * (level / 100))
            opacity = max(120, min(255, opacity))
            
            if level >= 75:
                return [46, 160, 67, opacity]    # Verde
            elif level >= 50:
                return [255, 193, 7, opacity]    # Giallo
            elif level >= 25:
                return [255, 111, 0, opacity]    # Arancione
            else:
                return [244, 67, 54, opacity]    # Rosso
                
        except Exception:
            return [128, 128, 128, 150]
    
    def get_latest_data(self):
        """
        Ottiene solo i dati più recenti per ogni invaso (per dashboard principale)
        """
        try:
            full_data = self.get_unified_data()
            
            if full_data.empty:
                return pd.DataFrame()
            
            # Filtra solo i record più recenti per ogni invaso
            latest_data = full_data[full_data['rn_latest'] == 1].copy()
            
            # Rimuovi colonna helper
            if 'rn_latest' in latest_data.columns:
                latest_data = latest_data.drop('rn_latest', axis=1)
            
            logger.info(f"Dati più recenti: {len(latest_data)} invasi")
            
            return latest_data
            
        except Exception as e:
            logger.error(f"Errore nel recupero dati più recenti: {e}")
            return pd.DataFrame()
    
    def get_time_series_data(self, invaso_id=None, days_back=30):
        """
        Ottiene serie temporali per analisi trend (solo quando necessario)
        """
        try:
            full_data = self.get_unified_data()
            
            if full_data.empty:
                return pd.DataFrame()
            
            # Filtra per periodo
            cutoff_date = full_data['data'].max() - timedelta(days=days_back)
            time_series = full_data[full_data['data'] >= cutoff_date].copy()
            
            # Filtra per invaso specifico se richiesto
            if invaso_id:
                time_series = time_series[time_series['invaso_id'] == invaso_id]
            
            # Ordina per data
            time_series = time_series.sort_values(['invaso_id', 'data'])
            
            logger.info(f"Serie temporali: {len(time_series)} records per ultimi {days_back} giorni")
            
            return time_series
            
        except Exception as e:
            logger.error(f"Errore nel recupero serie temporali: {e}")
            return pd.DataFrame()
    
    def get_cache_info(self):
        """
        Restituisce informazioni sullo stato del cache
        """
        try:
            # Ottieni info dal cache manager esistente
            cache_info = cache_manager.get_cache_info()
            
            # Cerca le nostre entries del cache unificato
            unified_entries = {k: v for k, v in cache_info.get('entries', {}).items() 
                              if k.startswith('unified_data')}
            
            if unified_entries:
                # Prendi la prima entry come rappresentativa
                first_entry = list(unified_entries.values())[0]
                return {
                    'cached': True,
                    'total_entries': len(unified_entries),
                    'last_update': first_entry.get('timestamp'),
                    'expired': first_entry.get('expired', False),
                    'entries': unified_entries
                }
            else:
                return {
                    'cached': False,
                    'total_entries': 0,
                    'last_update': None,
                    'expired': True,
                    'entries': {}
                }
                
        except Exception as e:
            logger.error(f"Errore nel recupero info cache: {e}")
            return {'cached': False, 'error': str(e)}
    
    def clear_cache(self):
        """
        Pulisce il cache unificato e forza il reload dei dati
        """
        try:
            # Trova e invalida tutti i cache che iniziano con 'unified_data'
            cache_info = cache_manager.get_cache_info()
            unified_keys = [k for k in cache_info.get('entries', {}).keys() 
                           if k.startswith('unified_data')]
            
            cleared_count = 0
            for key in unified_keys:
                cache_manager.invalidate_cache(key)
                cleared_count += 1
            
            logger.info(f"Cache unificato pulito: {cleared_count} entries rimosse")
            return True
            
        except Exception as e:
            logger.error(f"Errore nella pulizia cache: {e}")
            return False

# Istanza globale
unified_cache = UnifiedDataCache()

# Funzioni di compatibilità per mantenere la nomenclatura originale del sistema
def get_invasi_data():
    """
    Funzione originale - Ottiene la lista degli invasi 
    Usa cache unificato per performance ottimizzate
    """
    return unified_cache.get_latest_data()

def get_latest_data():
    """
    Funzione originale - Ottiene i dati più recenti per tutti gli invasi
    Usa cache unificato per performance ottimizzate
    """
    return unified_cache.get_latest_data()

def get_comparative_analysis():
    """
    Funzione originale - Ottiene analisi comparative
    Usa cache unificato per performance ottimizzate
    """
    return unified_cache.get_latest_data()

def get_time_series_for_analysis(invaso_id=None, days_back=30):
    """
    Per analisi temporali specifiche
    """
    return unified_cache.get_time_series_data(invaso_id, days_back)

def get_cache_status_info():
    """
    Restituisce informazioni dettagliate sullo stato della cache
    allineato con il timing degli ETL (19:00 UTC)
    
    Returns:
        dict: Stato della cache con timing ETL
    """
    from datetime import datetime, timezone, timedelta
    
    now_utc = datetime.now(timezone.utc)
    
    # Calcola prossimo aggiornamento ETL
    if now_utc.hour >= 19:
        next_etl = now_utc.replace(hour=19, minute=0, second=0, microsecond=0) + timedelta(days=1)
    else:
        next_etl = now_utc.replace(hour=19, minute=0, second=0, microsecond=0)
    
    time_to_next_etl = next_etl - now_utc
    hours_to_etl = int(time_to_next_etl.total_seconds() // 3600)
    minutes_to_etl = int((time_to_next_etl.total_seconds() % 3600) // 60)
    
    return {
        'cache_valid_until': next_etl.strftime('%Y-%m-%d %H:%M UTC'),
        'time_to_next_refresh': f"{hours_to_etl}h {minutes_to_etl}m",
        'etl_aligned': True,
        'current_utc': now_utc.strftime('%Y-%m-%d %H:%M UTC'),
        'next_etl_run': 'Dati aggiornati secondo crontab ETL alle 19:00 UTC',
        'cache_strategy': 'Cache valida fino al prossimo aggiornamento ETL'
    }

if __name__ == "__main__":
    # Test del sistema
    print("🧪 Test sistema cache unificato...")
    
    cache = UnifiedDataCache()
    
    # Test recupero dati
    data = cache.get_latest_data()
    print(f"✅ Dati più recenti: {len(data)} invasi")
    
    # Test serie temporali  
    series = cache.get_time_series_data(days_back=7)
    print(f"✅ Serie temporali (7gg): {len(series)} records")
    
    # Test info cache
    info = cache.get_cache_info()
    print(f"✅ Cache info: {info}")