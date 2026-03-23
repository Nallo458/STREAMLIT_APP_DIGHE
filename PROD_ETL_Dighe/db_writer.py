# db_writer_FACT_Dighe.py

import mysql.connector
from config import DB_CONFIG
import logging

logger = logging.getLogger("ETL_FACT_Dighe")

def get_max_data():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("SELECT MAX(data) FROM FACT_Dighe;")
        result = cursor.fetchone()
        conn.close()
        return result[0]
    except mysql.connector.Error as err:
        logger.error(f"Errore nel recupero della data massima: {err}")
        return None

def get_existing_keys(cursor):
    cursor.execute("SELECT data, invaso_id FROM FACT_Dighe")
    return set(cursor.fetchall())

def insert_new_data(df):
    if df.empty:
        logger.info("Nessun dato da inserire nel database.")
        return 0

    insert_query = '''
        INSERT INTO FACT_Dighe
        (data, invaso_id, quota_slm, variazione_giorno_cm,
         volume_lordo_mc, volume_netto_mc, pioggia_mm, neve_cm)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    '''

    data_to_insert = [
        (
            row["data"],
            row["invaso_id"],
            row["quota_slm"],
            row["variazione_giorno_cm"],
            row["volume_lordo_mc"],
            row["volume_netto_mc"],
            row["pioggia_mm"],
            row["neve_cm"]
        )
        for _, row in df.iterrows()
    ]

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        existing_keys = get_existing_keys(cursor)
        data_to_insert = [
            row for row in data_to_insert
            if (row[0], row[1]) not in existing_keys
        ]

        if not data_to_insert:
            logger.info("Tutti i dati erano già presenti. Nessun inserimento necessario.")
            return 0

        cursor.executemany(insert_query, data_to_insert)
        conn.commit()
        logger.info(f"{cursor.rowcount} righe inserite nel database.")
        conn.close()
        return cursor.rowcount

    except mysql.connector.Error as err:
        logger.error(f"Errore durante l'inserimento nel database: {err}")
        return 0
