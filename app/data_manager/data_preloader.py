"""
Sistema di Pre-caricamento Dati per Performance Ottimizzate
Questo modulo carica in anticipo tutti i dati e calcoli più utilizzati
"""

import threading
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, Any
import streamlit as st

# Import delle funzioni principali del database
from .database import (
    get_invasi_data, get_latest_data, get_comparative_analysis,
    get_historical_data, get_invaso_data, get_historical_view_data
)

logger = logging.getLogger(__name__)

class DataPreloader:
    """Classe per il pre-caricamento intelligente dei dati"""
    
    def __init__(self):
        self.preload_status = {
            'started': False,
            'completed': False,
            'progress': 0,
            'current_task': '',
            'errors': []
        }
        self._preload_thread = None
    
    def get_preload_status(self) -> Dict[str, Any]:
        """Restituisce lo stato del pre-caricamento"""
        return self.preload_status.copy()
    
    def start_preloading(self) -> None:
        """Avvia il pre-caricamento in background"""
        if self._preload_thread and self._preload_thread.is_alive():
            logger.info("Pre-caricamento già in corso...")
            return
        
        self.preload_status = {
            'started': True,
            'completed': False,
            'progress': 0,
            'current_task': '',
            'errors': []
        }
        
        self._preload_thread = threading.Thread(target=self._preload_worker, daemon=True)
        self._preload_thread.start()
        logger.info("Pre-caricamento avviato in background")
    
    def _preload_worker(self):
        """Worker thread per il pre-caricamento"""
        try:
            preload_tasks = [
                ("Caricamento dati invasi base", self._preload_basic_data),
                ("Caricamento dati comparativi", self._preload_comparative_data),
                ("Caricamento dati storici recenti", self._preload_recent_historical),
                ("Caricamento dati serie temporali", self._preload_timeseries_data),
                ("Pre-calcolo metriche dashboard", self._preload_dashboard_metrics),
            ]
            
            total_tasks = len(preload_tasks)
            
            for i, (task_name, task_function) in enumerate(preload_tasks):
                try:
                    self.preload_status['current_task'] = task_name
                    self.preload_status['progress'] = int((i / total_tasks) * 100)
                    
                    logger.info(f"Pre-caricamento: {task_name}...")
                    task_function()
                    
                    # Pausa ridotta per performance migliori
                    time.sleep(0.1)  # Ridotto da 0.5 a 0.1 secondi
                    
                except Exception as e:
                    error_msg = f"Errore in {task_name}: {str(e)}"
                    logger.error(error_msg)
                    self.preload_status['errors'].append(error_msg)
            
            self.preload_status['completed'] = True
            self.preload_status['progress'] = 100
            self.preload_status['current_task'] = 'Completato'
            
            logger.info("Pre-caricamento completato con successo!")
            
        except Exception as e:
            error_msg = f"Errore generale nel pre-caricamento: {str(e)}"
            logger.error(error_msg)
            self.preload_status['errors'].append(error_msg)
            self.preload_status['completed'] = True
    
    def _preload_basic_data(self):
        """Pre-carica i dati base dell'applicazione"""
        # Dati invasi principali
        get_invasi_data()
        
        # Dati più recenti
        get_latest_data()
    
    def _preload_comparative_data(self):
        """Pre-carica i dati comparativi"""
        get_comparative_analysis()
    
    def _preload_recent_historical(self):
        """Pre-carica i dati storici più utilizzati"""
        # Ultimi 30 giorni
        end_date = datetime.now()
        start_date_30 = end_date - timedelta(days=30)
        get_historical_data(start_date_30, end_date)
        
        # Ultimi 7 giorni per dashboard temporale
        start_date_7 = end_date - timedelta(days=7)
        get_historical_data(start_date_7, end_date)
        
        # Dati vista storica
        get_historical_view_data(start_date_30, end_date)
    
    def _preload_timeseries_data(self):
        """Pre-carica dati per le serie temporali"""
        # Dati degli ultimi 90 giorni per analisi temporali
        end_date = datetime.now()
        start_date_90 = end_date - timedelta(days=90)
        start_date_30 = end_date - timedelta(days=30)
        get_historical_data(start_date_90, end_date)
        
        # Pre-carica dati per alcuni invasi principali (se abbiamo la lista)
        try:
            invasi_data = get_invasi_data()
            if not invasi_data.empty:
                # Pre-carica dati per i primi 5 invasi (usa capacita_max se volume_netto_mc non disponibile)
                if 'volume_netto_mc' in invasi_data.columns:
                    top_invasi = invasi_data.nlargest(5, 'volume_netto_mc')
                elif 'capacita_max' in invasi_data.columns:
                    top_invasi = invasi_data.nlargest(5, 'capacita_max') 
                else:
                    top_invasi = invasi_data.head(5)  # Prendi i primi 5 se non ci sono colonne di volume
                    
                for _, invaso in top_invasi.iterrows():
                    invaso_id = invaso.get('invaso_id', invaso.get('id'))
                    if invaso_id:
                        get_invaso_data(invaso_id, start_date_30, end_date)
        except Exception as e:
            logger.warning(f"Impossibile pre-caricare dati invasi specifici: {e}")
    
    def _preload_dashboard_metrics(self):
        """Pre-calcola metriche per i dashboard"""
        try:
            # Simula il caricamento delle metriche che verranno utilizzate
            latest_data = get_latest_data()
            comparative_data = get_comparative_analysis()
            
            if not latest_data.empty:
                # Pre-calcola metriche base
                latest_data['volume_netto_mc'].sum()
                latest_data['volume_netto_mc'].mean()
                latest_data['variazione_giorno_cm'].sum()
                
            if not comparative_data.empty:
                # Pre-calcola correlazioni
                vol_data = comparative_data['volume_attuale'].fillna(0)
                rain_data = comparative_data['pioggia_attuale'].fillna(0)
                if len(vol_data) > 1 and len(rain_data) > 1:
                    vol_data.corr(rain_data)
                    
        except Exception as e:
            logger.warning(f"Errore nel pre-calcolo metriche: {e}")

# Istanza globale del preloader
data_preloader = DataPreloader()

def start_preloading():
    """Funzione pubblica per avviare il pre-caricamento"""
    data_preloader.start_preloading()

def get_preload_status():
    """Funzione pubblica per ottenere lo status del pre-caricamento"""
    return data_preloader.get_preload_status()

def show_preload_progress():
    """Mostra una barra di progresso del pre-caricamento in Streamlit"""
    status = get_preload_status()
    
    if not status['started']:
        return
    
    if not status['completed']:
        # Mostra barra di progresso
        progress_bar = st.progress(status['progress'] / 100)
        status_text = st.empty()
        status_text.text(f"🔄 {status['current_task']} ({status['progress']}%)")
        
        # Aggiorna più frequentemente per UI più responsiva
        if status['progress'] < 100:
            time.sleep(0.5)  # Ridotto da 1 a 0.5 secondi per aggiornamenti più fluidi
            st.rerun()
    else:
        if status['errors']:
            st.warning(f"⚠️ Pre-caricamento completato con {len(status['errors'])} errori")
            with st.expander("Dettagli errori"):
                for error in status['errors']:
                    st.error(error)
        # Nota: il messaggio di successo finale viene gestito dal banner centralizzato

def ensure_preloading_started():
    """Assicura che il pre-caricamento sia avviato (da chiamare all'inizio dell'app)"""
    status = get_preload_status()
    if not status['started']:
        start_preloading()