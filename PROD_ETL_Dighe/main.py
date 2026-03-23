
import logging
from datetime import datetime
from db_writer import insert_new_data
from downloader import download_pdfs_for_dates
from extractor import extract_all_pdfs
from cleaner import clean_and_format_dataframe
from config import DB_CONFIG
from logger_streamlit import log_run
import mysql.connector
import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("ETL_FACT_Dighe")

def get_missing_dates_list():
    start_date = datetime(2024, 3, 1).date()
    today = datetime.today().date()
    expected_dates = set(pd.date_range(start=start_date, end=today).date)

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT data FROM FACT_Dighe")
        db_dates = set(
            row[0].date() if hasattr(row[0], "date") else row[0]
            for row in cursor.fetchall()
        )
        conn.close()

        missing = sorted(expected_dates - db_dates)
        if missing:
            logger.warning(f"Date mancanti nel DB dal 01/03/2024 a oggi: {[d.strftime('%Y-%m-%d') for d in missing]}")
        else:
            logger.info("Nessuna data mancante nel DB dal 01/03/2024 a oggi.")
        return missing

    except Exception as e:
        logger.error(f"Errore nel controllo delle date mancanti: {e}")
        return []

def main():
    logger.info("Avvio aggiornamento FACT_Dighe - modalità batch")

    try:
        dates = get_missing_dates_list()
        if not dates:
            logger.info("Nessuna nuova data da elaborare.")
            log_run(0, 0, 0, 0, note="Nessuna nuova data")
            return

        logger.info(f"Date da elaborare: {[d.strftime('%Y-%m-%d') for d in dates]}")
        pdf_paths = download_pdfs_for_dates(dates)
        if not pdf_paths:
            logger.warning("Nessun PDF scaricato.")
            log_run(0, 0, 0, len(dates), note="Nessun PDF disponibile")
            return

        combined_df = extract_all_pdfs(pdf_paths)
        righe_estratte = len(combined_df)
        if combined_df.empty:
            logger.warning("Nessun dato estratto.")
            log_run(0, 0, 0, len(dates), note="Nessun dato estratto")
            return

        logger.info(f"Totale righe estratte: {righe_estratte}")
        cleaned_df = clean_and_format_dataframe(combined_df)
        righe_pulite = len(cleaned_df)
        logger.info(f"Totale righe dopo pulizia: {righe_pulite}")

        post_insert_count = insert_new_data(cleaned_df) or 0
        log_run(righe_estratte, righe_pulite, post_insert_count, len(dates))

    except Exception as e:
        logger.error(f"Errore inatteso nell'esecuzione: {e}")
        log_run(0, 0, 0, -1, note=f"Errore: {e}")

if __name__ == "__main__":
    main()
