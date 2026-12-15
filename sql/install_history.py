from pathlib import Path
import getpass
import psycopg

ROOT = Path(__file__).resolve().parent
SQL_FILE = ROOT / "history.sql"

def main():
    if not SQL_FILE.exists():
        raise FileNotFoundError(f"Не найден файл: {SQL_FILE}")

    password = getpass.getpass("PostgreSQL password: ")

    with psycopg.connect(
        host="localhost",
        port=5432,
        dbname="ruai_detector",
        user="postgres",
        password=password,
    ) as conn:
        with conn.cursor() as cur:
            cur.execute(SQL_FILE.read_text(encoding="utf-8"))
            cur.execute(
                "SELECT * FROM features.backfill_sentence_count_history_v1()"
            )
            rows = cur.fetchall()

    print("\nИсторическое заполнение завершено:")
    for dataset, updated_rows in rows:
        print(f"{dataset}: обновлено {updated_rows} строк")
    print("Остальные столбцы не изменялись.")

if __name__ == "__main__":
    main()
