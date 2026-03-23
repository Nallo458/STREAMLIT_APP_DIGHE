"""
Data Manager Module - Sistema di Monitoraggio Invasi
Sistema di Monitoraggio Invasi - Leukòs Studio

SCOPO: Modulo unificato per la gestione di tutti i dati dell'applicazione.
       Organizza database, cache e preloading in un'unica interfaccia coerente.

COMPONENTI:
- database.py: Connessioni MySQL e query ottimizzate
- cache_manager.py: Sistema di cache intelligente con TTL
- data_preloader.py: Precaricamento dati per performance
- unified_data_cache.py: Cache unificato per tutti i moduli
- performance_optimizer.py: Ottimizzazioni performance e monitoring

FUNZIONI PRINCIPALI ESPOSTE:
- Database: get_database_connection, get_invasi_data, get_latest_data
- Cache: cache_manager, cached_until_ETL_next_run
- Preloading: ensure_preloading_started, show_preload_progress

USO:
    from data_manager import get_database_connection, cache_manager
    from data_manager.database import get_invasi_data
    from data_manager.cache_manager import CacheManager
"""

# Import delle funzioni principali dai moduli interni
from .database import (
    get_database_connection,
    get_invasi_data,
    get_latest_data,
    get_comparative_analysis,
    get_historical_data,
    get_monthly_trend,
    get_historical_view_data,
    test_connection,
    get_sqlalchemy_engine
)
from .database import (
    get_data_range,
    get_data_min_date,
    get_data_max_date
)

from .cache_manager import (
    cache_manager,
    cached_until_ETL_next_run,
    CacheManager
)

from .data_preloader import (
    ensure_preloading_started,
    show_preload_progress,
    get_preload_status
)

# display_connection_status è definita in database.py ma non era importata a livello di package
from .database import display_connection_status

# Esporta tutto per facilità d'uso
__all__ = [
    # Database functions
    'get_database_connection',
    'get_invasi_data', 
    'get_latest_data',
    'get_comparative_analysis',
    'get_historical_data',
    'get_time_series',
    'get_historical_view_data',
    'test_connection',
    'display_connection_status',
    'get_data_range',
    'get_data_min_date',
    'get_data_max_date',
    'get_sqlalchemy_engine',
    
    # Cache functions
    'cache_manager',
    'cached_until_ETL_next_run',
    'CacheManager',
    
    # Preloader functions
    'ensure_preloading_started',
    'show_preload_progress',
    'get_preload_status'
]

# Versione del modulo
__version__ = "2.0.0"