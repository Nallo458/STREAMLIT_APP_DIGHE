# downloader.py

import os
import requests
import logging
from datetime import date

logger = logging.getLogger("Downloader")
TMP_DIR = "/tmp"  # oppure qualsiasi cartella temporanea tu voglia usare

def generate_pdf_url(giorno: date) -> str:
    """
    Genera l'URL del PDF corrispondente alla data specificata.
    """
    return f"https://acquedelsudspa.it/wp-content/uploads/{giorno.year}/{giorno.month:02d}/Bollettino_{giorno.year}-{giorno.month:02d}-{giorno.day:02d}.pdf"

def download_pdf(url: str, save_dir: str = TMP_DIR) -> str | None:
    """
    Scarica il PDF dal link fornito e lo salva nella directory indicata.
    Restituisce il percorso del file scaricato o None se fallisce.
    """
    filename = url.split("/")[-1]
    save_path = os.path.join(save_dir, filename)
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        with open(save_path, 'wb') as f:
            f.write(response.content)
        logger.info(f"📥 Scaricato PDF: {filename}")
        return save_path
    except Exception as e:
        logger.warning(f"⚠️ Errore durante il download di {url}: {e}")
        return None

def download_pdfs_for_dates(dates: list[date]) -> list[str]:
    """
    Per ogni data, genera il link e scarica il PDF.
    Restituisce la lista dei percorsi dei PDF validi.
    """
    logger.info(f"🔎 Cerco PDF per le date: {[d.strftime('%Y-%m-%d') for d in dates]}")
    pdf_paths = []
    for giorno in dates:
        url = generate_pdf_url(giorno)
        path = download_pdf(url)
        if path:
            pdf_paths.append(path)
    return pdf_paths
