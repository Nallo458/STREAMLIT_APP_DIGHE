# logger_streamlit.py

import mysql.connector
from datetime import datetime
from config import DB_CONFIG

import logging
logger = logging.getLogger("ETL_FACT_Dighe")

def log_run(righe_estratte, righe_pulite, righe_inserite, date_mancanti, note=""):
    """
    Log ETL execution details to MySQL database instead of CSV file.
    
    Args:
        righe_estratte (int): Number of rows extracted
        righe_pulite (int): Number of rows cleaned
        righe_inserite (int): Number of rows inserted
        date_mancanti (int): Number of missing dates
        note (str): Additional notes about the execution
    """
    insert_query = """
        INSERT INTO ETL_Logs 
        (timestamp, righe_estratte, righe_pulite, righe_inserite, date_mancanti, note)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        cursor.execute(insert_query, (
            datetime.now(),
            righe_estratte,
            righe_pulite,
            righe_inserite,
            date_mancanti,
            note
        ))
        
        conn.commit()
        logger.info(f"✅ Log ETL salvato nel database: {righe_estratte} estratte, {righe_pulite} pulite, {righe_inserite} inserite")
        
    except mysql.connector.Error as err:
        logger.error(f"❌ Errore nel salvataggio del log ETL: {err}")
    
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()
