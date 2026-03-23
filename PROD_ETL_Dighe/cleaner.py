# cleaner.py

import pandas as pd
import logging
import mysql.connector
from config import DB_CONFIG

logger = logging.getLogger("Cleaner")

def normalize_numeric(series, remove_thousands=False):
    series = series.astype(str).str.replace(',', '.', regex=False)
    if remove_thousands:
        series = series.str.replace('.', '', regex=False)
    return pd.to_numeric(series, errors='coerce')

def load_dighe_map_from_db():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("SELECT LOWER(nome), id FROM DIM_Dighe")
        rows = cursor.fetchall()
        conn.close()
        return dict(rows)
    except mysql.connector.Error as err:
        logger.error(f"Errore nel caricamento della DIM_Dighe: {err}")
        return {}

def clean_and_format_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    logger.info("🧼 Avvio pulizia e normalizzazione dati...")

    dighe_map = load_dighe_map_from_db()

    df = df[df["Invaso"].notna()]
    df = df[~df["Invaso"].str.lower().isin(["none", "diga"])]

    df["Invaso"] = df["Invaso"].apply(
        lambda x: "Pertusillo" if isinstance(x, str) and "pertusillo" in x.lower() else x
    )

    df.rename(columns={
        "Data": "data",
        "Invaso": "invaso",
        "Quota slm": "quota_slm",
        "Var.ne giorno prec: +/- cm": "variazione_giorno_cm",
        "Lordo mc.": "volume_lordo_mc",
        "Netto mc.": "volume_netto_mc",
        "Pioggia mm": "pioggia_mm",
        "Neve cm": "neve_cm"
    }, inplace=True)

    df["quota_slm"] = (
        df["quota_slm"]
        .astype(str)
        .str.replace(",", ".", regex=False)
        .str.extract(r"(\\d+\\.\\d+)", expand=False)
        .astype(float)
    )
    df["variazione_giorno_cm"] = normalize_numeric(df["variazione_giorno_cm"])
    df["volume_lordo_mc"] = normalize_numeric(df["volume_lordo_mc"], remove_thousands=True)
    df["volume_netto_mc"] = normalize_numeric(df["volume_netto_mc"], remove_thousands=True)
    df["pioggia_mm"] = normalize_numeric(df["pioggia_mm"])
    df["neve_cm"] = normalize_numeric(df["neve_cm"])

    df["data"] = pd.to_datetime(df["data"]).dt.strftime("%Y-%m-%d")
    df["invaso_id"] = df["invaso"].str.lower().map(dighe_map)

    df = df[[
        "data", "invaso_id", "quota_slm", "variazione_giorno_cm",
        "volume_lordo_mc", "volume_netto_mc", "pioggia_mm", "neve_cm"
    ]]

    df.fillna(0, inplace=True)
    logger.info("✅ Pulizia completata.")
    return df
