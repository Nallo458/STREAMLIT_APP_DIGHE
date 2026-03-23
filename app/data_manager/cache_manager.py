"""
Sistema di caching avanzato per l'applicazione Dighe.
Mantiene i dati in memoria fino alla mezzanotte, poi li rinnova automaticamente.
"""

from datetime import datetime, timedelta, time, timezone
from typing import Dict, Optional, Callable, Any
import threading
import time as time_module
import logging

# Configurazione logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CacheManager:
    """
    Gestore della cache che rinnova automaticamente i dati a mezzanotte.
    Mantiene la nomenclatura originale per compatibilità con il sistema esistente.
    """
    
    def __init__(self):
        self._cached_data: Dict[str, Dict[str, Any]] = {}
        self._lock = threading.RLock()
        self._last_midnight = self._get_last_midnight()
        self._cleanup_thread = None
        self._start_cleanup_thread()
    
    def _get_last_midnight(self) -> datetime:
        """Calcola l'ultima ora di rinnovo (19:00 UTC) passata."""
        now_utc = datetime.now(timezone.utc)
        today_19utc = datetime.combine(now_utc.date(), time(hour=19, minute=0, second=0, tzinfo=timezone.utc))
        if now_utc >= today_19utc:
            return today_19utc
        else:
            return today_19utc - timedelta(days=1)
    
    def _get_next_midnight(self) -> datetime:
        """Calcola la prossima ora di rinnovo (19:00 UTC)."""
        now_utc = datetime.now(timezone.utc)
        today_19utc = datetime.combine(now_utc.date(), time(hour=19, minute=0, second=0, tzinfo=timezone.utc))
        if now_utc >= today_19utc:
            return today_19utc + timedelta(days=1)
        else:
            return today_19utc
    
    def _is_cache_expired(self, cached_time: datetime) -> bool:
        """Verifica se la cache è scaduta rispetto all'ultima ora di rinnovo (19:00 UTC)."""
        current_rotation = self._get_last_midnight()
        # Assicura che cached_time sia timezone-aware in UTC
        if cached_time.tzinfo is None:
            # assume local naive timestamps were stored previously: convert to UTC naive -> treat as UTC
            cached_time = cached_time.replace(tzinfo=timezone.utc)
        return cached_time < current_rotation
    
    def _start_cleanup_thread(self):
        """Avvia il thread per la pulizia automatica della cache a mezzanotte."""
        def cleanup_worker():
            while True:
                try:
                    # Calcola i secondi fino alla prossima ora di rinnovo (19:00 UTC)
                    next_rotation = self._get_next_midnight()
                    seconds_until_rotation = (next_rotation - datetime.now(timezone.utc)).total_seconds()

                    # Aggiungi 1 secondo per sicurezza
                    seconds_until_rotation = max(0, seconds_until_rotation) + 1

                    logger.info(f"Cache cleanup programmata tra {seconds_until_rotation:.0f} secondi (prossima esecuzione: {next_rotation.isoformat()})")

                    # Attendi fino alla prossima esecuzione
                    time_module.sleep(seconds_until_rotation)

                    # Pulisci la cache
                    self.clear_all_cache()
                    logger.info("Cache automaticamente pulita all'ora di rinnovo (19:00 UTC)")
                    
                except Exception as e:
                    logger.error(f"Errore nel cleanup thread: {e}")
                    # Attendi 1 ora prima di riprovare in caso di errore
                    time_module.sleep(3600)
        
        self._cleanup_thread = threading.Thread(target=cleanup_worker, daemon=True)
        self._cleanup_thread.start()
    
    def get_or_execute(self, cache_key: str, data_function: Callable, *args, **kwargs) -> Any:
        """
        Ottiene i dati dalla cache o esegue la funzione se non presenti o scaduti.
        
        Args:
            cache_key: Chiave univoca per identificare i dati nella cache
            data_function: Funzione da eseguire per ottenere i dati
            *args, **kwargs: Argomenti da passare alla funzione
        
        Returns:
            I dati dalla cache o appena calcolati
        """
        with self._lock:
            # Controlla se i dati sono in cache e ancora validi
            if cache_key in self._cached_data:
                cache_entry = self._cached_data[cache_key]
                cached_time = cache_entry['timestamp']
                
                if not self._is_cache_expired(cached_time):
                    logger.info(f"Cache hit per '{cache_key}' (creata il {cached_time.strftime('%Y-%m-%d %H:%M:%S')})")
                    return cache_entry['data']
                else:
                    logger.info(f"Cache scaduta per '{cache_key}' (creata il {cached_time.strftime('%Y-%m-%d %H:%M:%S')})")
            
            # Esegui la funzione per ottenere nuovi dati
            logger.info(f"Esecuzione funzione per '{cache_key}'...")
            try:
                data = data_function(*args, **kwargs)

                # Salva nella cache con timestamp UTC
                self._cached_data[cache_key] = {
                    'data': data,
                    'timestamp': datetime.now(timezone.utc)
                }
                
                logger.info(f"Dati salvati in cache per '{cache_key}'")
                return data
                
            except Exception as e:
                logger.error(f"Errore nell'esecuzione della funzione per '{cache_key}': {e}")
                # Se c'è un errore, prova a restituire dati dalla cache anche se scaduti
                if cache_key in self._cached_data:
                    logger.warning(f"Restituisco dati scaduti per '{cache_key}' a causa di errore")
                    return self._cached_data[cache_key]['data']
                raise
    
    def invalidate_cache(self, cache_key: str):
        """Invalida una specifica entry della cache."""
        with self._lock:
            if cache_key in self._cached_data:
                del self._cached_data[cache_key]
                logger.info(f"Cache invalidata per '{cache_key}'")
    
    def clear_all_cache(self):
        """Pulisce tutta la cache."""
        with self._lock:
            cache_keys = list(self._cached_data.keys())
            self._cached_data.clear()
            logger.info(f"Cache completamente pulita. Rimosse {len(cache_keys)} entries: {cache_keys}")
    
    def get_cache_info(self) -> Dict[str, Any]:
        """Restituisce informazioni sullo stato della cache."""
        with self._lock:
            info = {
                'total_entries': len(self._cached_data),
                'entries': {},
                'last_midnight': self._last_midnight.strftime('%Y-%m-%d %H:%M:%S'),
                'next_cleanup': self._get_next_midnight().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            for key, entry in self._cached_data.items():
                info['entries'][key] = {
                    'timestamp': entry['timestamp'].strftime('%Y-%m-%d %H:%M:%S'),
                    'expired': self._is_cache_expired(entry['timestamp']),
                    'data_type': type(entry['data']).__name__,
                    'data_size': len(entry['data']) if hasattr(entry['data'], '__len__') else 'N/A'
                }
            
            return info

# Istanza globale del cache manager - mantiene la nomenclatura originale
cache_manager = CacheManager()

def cached_until_ETL_next_run(cache_key: str):
    """
    Decorator per cachare il risultato di una funzione fino alla mezzanotte.
    Mantiene la nomenclatura originale per compatibilità.
    
    Args:
        cache_key: Chiave univoca per identificare i dati nella cache
    """
    def decorator(func: Callable):
        def wrapper(*args, **kwargs):
            return cache_manager.get_or_execute(cache_key, func, *args, **kwargs)
        return wrapper
    return decorator

# Funzioni di utilità per la gestione della cache
def get_cache_info() -> Dict[str, Any]:
    """Restituisce informazioni sullo stato della cache."""
    return cache_manager.get_cache_info()

def clear_cache(cache_key: Optional[str] = None):
    """
    Pulisce la cache.
    
    Args:
        cache_key: Se specificato, pulisce solo quella entry. 
                  Se None, pulisce tutta la cache.
    """
    if cache_key:
        cache_manager.invalidate_cache(cache_key)
    else:
        cache_manager.clear_all_cache()

def get_cached_data(cache_key: str, data_function: Callable, *args, **kwargs) -> Any:
    """
    Funzione di compatibilità per mantenere la nomenclatura originale.
    Ottiene i dati dalla cache o esegue la funzione se non presenti o scaduti.
    
    Args:
        cache_key: Chiave univoca per identificare i dati nella cache
        data_function: Funzione da eseguire per ottenere i dati
        *args, **kwargs: Argomenti da passare alla funzione
    
    Returns:
        I dati dalla cache o appena calcolati
    """
def get_cached_data(cache_key: str, data_function: Callable, *args, **kwargs) -> Any:
    """
    Funzione di compatibilità per mantenere la nomenclatura originale.
    Ottiene i dati dalla cache o esegue la funzione se non presenti o scaduti.
    
    Args:
        cache_key: Chiave univoca per identificare i dati nella cache
        data_function: Funzione da eseguire per ottenere i dati
        *args, **kwargs: Argomenti da passare alla funzione
    
    Returns:
        I dati dalla cache o appena calcolati
    """
    return cache_manager.get_or_execute(cache_key, data_function, *args, **kwargs)

def force_refresh_cache(cache_key: str, data_function: Callable, *args, **kwargs) -> Any:
    """
    Forza il refresh di una specifica entry della cache.
    
    Args:
        cache_key: Chiave della cache da aggiornare
        data_function: Funzione per ottenere i nuovi dati
        *args, **kwargs: Argomenti per la funzione
    """
    cache_manager.invalidate_cache(cache_key)
    return cache_manager.get_or_execute(cache_key, data_function, *args, **kwargs)