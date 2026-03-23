import mysql.connector
from config import DB_CONFIG

def main():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        print("🔍 Controllo duplicati per (data, invaso_id)...")

        query = """
        SELECT data, invaso_id, COUNT(*) as num
        FROM FACT_HISTORY_Dighe
        GROUP BY data, invaso_id
        HAVING COUNT(*) > 1;
        """
        cursor.execute(query)
        results = cursor.fetchall()

        if not results:
            print("✅ Nessun duplicato trovato.")
        else:
            print(f"❌ Trovati {len(results)} duplicati:")
            for row in results:
                print(f" - Data: {row[0]}, Invaso ID: {row[1]}, Ripetizioni: {row[2]}")

        conn.close()

    except mysql.connector.Error as err:
        print(f"Errore durante il controllo: {err}")

if __name__ == "__main__":
    main()
