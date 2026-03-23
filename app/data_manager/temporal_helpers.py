"""
Utilities helper per analisi temporali (ospitato in data_manager).

Fornisce funzioni semplici e testabili per:
- determinare la stagione da un mese
- calcolare l'efficienza (volume vs pioggia)
- calcolare la percentuale di livello rispetto alla capacità
- calcolare il fill-ratio (volume/capacità) su valori in milioni di m³

Queste funzioni accettano sia scalari che oggetti pandas Series/NumPy arrays
quando applicabile.
"""

from typing import Union
import numpy as np


def get_season(month: int) -> str:
    """Restituisce la stagione (Italiano) dato il numero del mese (1-12)."""
    if month in [12, 1, 2]:
        return "Inverno"
    elif month in [3, 4, 5]:
        return "Primavera"
    elif month in [6, 7, 8]:
        return "Estate"
    else:
        return "Autunno"


def calculate_efficiency_from_m3(volume_m3: Union[float, int, np.ndarray], rain_mm: Union[float, int, np.ndarray]) -> Union[float, np.ndarray]:
    """Calcola efficienza come (volume in M m³) / pioggia (mm).

    - volume_m3: volume in metri cubi (m³). Verrà convertito in milioni m³ internamente.
    - rain_mm: pioggia in millimetri.

    Restituisce 0 quando rain_mm <= 0.
    Supporta scalari e array/Series grazie a NumPy.
    """
    vol_millions = np.array(volume_m3) / 1_000_000
    rain = np.array(rain_mm)
    safe = np.where(rain > 0, vol_millions / rain, 0)
    # se input scalar, restituisci scalar
    if np.isscalar(volume_m3) and np.isscalar(rain_mm):
        return float(safe)
    return safe


def calculate_efficiency_from_millions(volume_m_m3: Union[float, int, np.ndarray], rain_mm: Union[float, int, np.ndarray]) -> Union[float, np.ndarray]:
    """Versione helper che assume che il volume sia già espresso in milioni di m³."""
    vol = np.array(volume_m_m3)
    rain = np.array(rain_mm)
    safe = np.where(rain > 0, vol / rain, 0)
    if np.isscalar(volume_m_m3) and np.isscalar(rain_mm):
        return float(safe)
    return safe


def calculate_level_percentage_from_m3(volume_m3: Union[float, int, np.ndarray], capacita_max_m3: Union[float, int, np.ndarray]) -> Union[float, np.ndarray]:
    """Calcola il livello percentuale dato volume (m³) e capacità (m³).

    Restituisce un valore tra 0 e 100.
    Supporta scalari e array/Series.
    """
    vol = np.array(volume_m3)
    cap = np.array(capacita_max_m3)
    with np.errstate(divide='ignore', invalid='ignore'):
        perc = np.where(cap > 0, (vol / cap) * 100, 0)
    perc = np.clip(perc, 0, 100)
    if np.isscalar(volume_m3) and np.isscalar(capacita_max_m3):
        return float(perc)
    return perc


def calculate_fill_ratio(volume_m_m3: Union[float, int, np.ndarray], capacity_m_m3: Union[float, int, np.ndarray]) -> Union[float, np.ndarray]:
    """Calcola il rapporto volume/capacità quando i valori sono espressi in milioni di m³.

    Restituisce 0 se capacity_m_m3 <= 0.
    """
    vol = np.array(volume_m_m3)
    cap = np.array(capacity_m_m3)
    with np.errstate(divide='ignore', invalid='ignore'):
        ratio = np.where(cap > 0, vol / cap, 0)
    if np.isscalar(volume_m_m3) and np.isscalar(capacity_m_m3):
        return float(ratio)
    return ratio
