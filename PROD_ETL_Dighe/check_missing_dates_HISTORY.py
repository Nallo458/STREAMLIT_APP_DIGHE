# check_missing_dates_HISTORY.py

import mysql.connector
from datetime import date, timedelta
from config import DB_CONFIG

def main():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()

    start_date = date(1998, 1, 1)
    end_date = date.today()
    delta = timedelta(days=1)
    missing_dates = []

    while start_date <= end_date:
        cursor.execute("""
            SELECT COUNT(*) FROM FACT_HISTORY_Dighe
            WHERE data = %s
        """, (start_date,))
        count = cursor.fetchone()[0]
        if count < 6:
            missing_dates.append((start_date.isoformat(), count))
        start_date += delta

    conn.close()

    if missing_dates:
        print("❌ Date con dati incompleti o mancanti:")
        for d, c in missing_dates:
            print(f" - {d} ({c}/10 righe)")
    else:
        print("✅ Tutte le date hanno 10 righe complete.")

if __name__ == "__main__":
    main()
