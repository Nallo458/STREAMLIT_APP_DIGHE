# extractor.py

import os
import pdfplumber
import pandas as pd
import logging

logger = logging.getLogger("Extractor")

COLUMNS = [
    "Invaso",
    "Quota slm",
    "Var.ne giorno prec: +/- cm",
    "Lordo mc.",
    "Netto mc.",
    "Pioggia mm",
    "Neve cm"
]

def extract_data_from_pdf(pdf_path: str) -> pd.DataFrame:
    extracted_data = []

    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                tables = page.extract_tables()
                for table in tables:
                    for row in table[1:]:
                        if len(row) >= 7:
                            invaso = row[0]
                            last_6 = row[-6:]
                            extracted_data.append([invaso] + last_6)

        df = pd.DataFrame(extracted_data, columns=COLUMNS)

        filename = os.path.basename(pdf_path)
        try:
            date_str = filename.split('_')[-1].replace('.pdf', '')
            df["Data"] = pd.to_datetime(date_str).date()  # í ½í´§ FIX QUI
        except Exception as e:
            logger.warning(f"âš ï¸ Errore nel parsing della data da filename '{filename}': {e}")
            df["Data"] = None

        logger.info(f"âœ… Dati estratti da {filename}: {len(df)} righe")
        return df

    except Exception as e:
        logger.error(f"âŒ Errore durante l'estrazione dal PDF {pdf_path}: {e}")
        return pd.DataFrame(columns=COLUMNS + ["Data"])


def extract_all_pdfs(pdf_paths: list[str]) -> pd.DataFrame:
    dfs = [extract_data_from_pdf(path) for path in pdf_paths]
    combined = pd.concat(dfs, ignore_index=True)
    return combined
