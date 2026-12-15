
import csv
import re
import getpass
from pathlib import Path

import psycopg


# ==================================================
# НАСТРОЙКИ
# ==================================================

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

DATASETS = {
    "train": "train.csv",
    "validation": "validation.csv",
    "test": "test.csv",
}

FEATURE_COLUMNS = [
    "text_length",
    "word_count",
    "digit_count",
    "punctuation_count",
    "sentence_count",
]


# ==================================================
# FEATURE ENGINEERING
# ==================================================

def calculate_features(text):
    # Формулы синхронизированы с ячейкой 26
    # ноутбука «Загрузка датасета в Postgre».
    text = text or ""

    return (
        len(text),
        len(text.split()),
        len(re.findall(r"\d", text)),
        sum(
            1 for char in str(text)
            if not (char.isalnum() or char.isspace())
        ),
        len(re.findall(r"[.!?]+", text)),
    )


# ==================================================
# ЧТЕНИЕ CSV
# ==================================================

def read_dataset(file_path):
    records = []

    with open(
        file_path,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        if reader.fieldnames != ["text", "label"]:
            raise ValueError(
                f"Неверные заголовки CSV: {reader.fieldnames}"
            )

        for row in reader:
            text = row["text"]
            label = row["label"]

            if text is None or label not in ("0", "1"):
                raise ValueError(
                    f"Некорректная запись: {row}"
                )

            features = calculate_features(text)

            records.append(
                (text, int(label), *features)
            )

    return records


# ==================================================
# СОЗДАНИЕ ВРЕМЕННЫХ ТАБЛИЦ
# ==================================================

def create_staging_tables(cur, dataset):

    cur.execute(f"""
        CREATE TEMP TABLE stg_raw_{dataset} (
            text TEXT,
            label BIGINT
        ) ON COMMIT DROP;
    """)

    cur.execute(f"""
        CREATE TEMP TABLE stg_clean_{dataset} (
            text TEXT,
            label BIGINT
        ) ON COMMIT DROP;
    """)

    cur.execute(f"""
        CREATE TEMP TABLE stg_features_{dataset} (
            text TEXT,
            label BIGINT,
            text_length BIGINT,
            word_count BIGINT,
            digit_count BIGINT,
            punctuation_count BIGINT,
            sentence_count INTEGER
        ) ON COMMIT DROP;
    """)


# ==================================================
# ЗАГРУЗКА ВО ВРЕМЕННЫЕ ТАБЛИЦЫ
# ==================================================

def fill_staging(cur, dataset, records):

    raw_rows = [
        (text, label)
        for text, label, *_ in records
    ]

    feature_rows = records

    with cur.copy(
        f"COPY stg_raw_{dataset} FROM STDIN"
    ) as copy:
        for row in raw_rows:
            copy.write_row(row)

    # На текущем этапе CLEAN сохраняет исходные
    # записи без изменения. Это подтверждено SQL-сверкой.

    with cur.copy(
        f"COPY stg_clean_{dataset} FROM STDIN"
    ) as copy:
        for row in raw_rows:
            copy.write_row(row)

    with cur.copy(
        f"COPY stg_features_{dataset} FROM STDIN"
    ) as copy:
        for row in feature_rows:
            copy.write_row(row)


# ==================================================
# СРАВНЕНИЕ ТАБЛИЦ
# ==================================================


def count_differences(cur, target, staging):
    """Сравнивает staging с целевой таблицей и показывает различия признаков."""
    if target.startswith(("raw.", "clean.")):
        columns = ["text", "label"]
    elif target.startswith("features."):
        columns = [
            "text", "label", "text_length", "word_count",
            "digit_count", "punctuation_count", "sentence_count"
        ]
    else:
        raise ValueError(f"Неизвестная таблица: {target}")

    column_list = ", ".join(columns)
    cur.execute(f"""
        SELECT COUNT(*) FROM (
            (SELECT {column_list} FROM {target}
             EXCEPT ALL
             SELECT {column_list} FROM {staging})
            UNION ALL
            (SELECT {column_list} FROM {staging}
             EXCEPT ALL
             SELECT {column_list} FROM {target})
        ) differences;
    """)
    differences = cur.fetchone()[0]

    if differences and target.startswith("features."):
        print(f"\nРасхождения в {target}: {differences}")
        for column in columns[2:]:
            cur.execute(f"""
                SELECT COUNT(*)
                FROM (
                    (SELECT text, label, {column} FROM {staging}
                     EXCEPT ALL
                     SELECT text, label, {column} FROM {target})
                    UNION ALL
                    (SELECT text, label, {column} FROM {target}
                     EXCEPT ALL
                     SELECT text, label, {column} FROM {staging})
                ) d;
            """)
            errors = cur.fetchone()[0]
            print(f"{column}: {errors} расхождений")

            if errors:
                cur.execute(f"""
                    SELECT s.label, s.{column}, t.{column}, LEFT(s.text, 180)
                    FROM {staging} s
                    JOIN {target} t
                      ON s.text = t.text AND s.label = t.label
                    WHERE s.{column} IS DISTINCT FROM t.{column}
                    LIMIT 2;
                """)
                for label, csv_value, db_value, sample in cur.fetchall():
                    print(f"  label={label}; ETL={csv_value}; БД={db_value}; текст={sample!r}")

    return differences


# ==================================================
# ОСНОВНОЙ ETL
# ==================================================

def run_etl():

    print("RUAI DETECTOR ETL")
    print("=" * 40)

    password = getpass.getpass(
        "PostgreSQL password: "
    )

    with psycopg.connect(
        host="localhost",
        port=5432,
        dbname="ruai_detector",
        user="postgres",
        password=password
    ) as conn:

        with conn.cursor() as cur:

            all_records = {}

            # EXTRACT + TRANSFORM

            for dataset, filename in DATASETS.items():

                file_path = DATA_DIR / filename

                print(f"\nЧитаем {filename}")

                records = read_dataset(file_path)

                all_records[dataset] = records

                print(
                    f"Прочитано записей: {len(records)}"
                )

            # STAGING

            for dataset, records in all_records.items():

                create_staging_tables(cur, dataset)

                fill_staging(
                    cur,
                    dataset,
                    records
                )

            # ПРОВЕРКА СОСТОЯНИЯ БД

            targets = []

            for dataset in DATASETS:

                targets.extend([
                    (
                        f"raw.{dataset}",
                        f"stg_raw_{dataset}"
                    ),
                    (
                        f"clean.{dataset}",
                        f"stg_clean_{dataset}"
                    ),
                    (
                        f"features.{dataset}",
                        f"stg_features_{dataset}"
                    ),
                ])

            empty_count = 0
            exact_count = 0
            mismatch_count = 0

            for target, staging in targets:
                cur.execute(f"SELECT COUNT(*) FROM {target}")
                existing = cur.fetchone()[0]

                if existing == 0:
                    empty_count += 1
                    continue

                differences = count_differences(cur, target, staging)
                if differences == 0:
                    exact_count += 1
                else:
                    mismatch_count += 1

            # LOAD: пишем только если ВСЕ целевые таблицы пусты.
            # Заполненную БД не перезаписываем; расхождения выводим как предупреждения.
            if empty_count == len(targets):
                print("\nВсе целевые таблицы пусты. Выполняем первоначальную загрузку.")
                for dataset in DATASETS:
                    cur.execute(f"""
                        INSERT INTO raw.{dataset} (text, label)
                        SELECT text, label FROM stg_raw_{dataset};
                    """)
                    cur.execute(f"""
                        INSERT INTO clean.{dataset} (text, label)
                        SELECT text, label FROM stg_clean_{dataset};
                    """)
                    cur.execute(f"""
                        INSERT INTO features.{dataset}
                            (text, label, text_length, word_count, digit_count,
                             punctuation_count, sentence_count)
                        SELECT text, label, text_length, word_count, digit_count,
                               punctuation_count, sentence_count
                        FROM stg_features_{dataset};
                    """)
                print("Первоначальная загрузка завершена.")

            elif empty_count == 0:
                print("\nПостоянные таблицы не изменялись.")
                if mismatch_count == 0:
                    print("Все девять таблиц полностью совпадают с CSV и расчётами ETL.")
                else:
                    print(f"Проверка завершена: {mismatch_count} таблиц имеют расхождения.")
                    print("Это предупреждение для согласования формул; данные БД сохранены без изменений.")
                print("Повторная загрузка пропущена — существующие данные защищены.")

            else:
                raise RuntimeError(
                    "Обнаружено частично заполненное хранилище. "
                    "Загрузка отменена; постоянные таблицы не изменялись."
                )

            print("\nETL CHECK завершён.")

            for dataset, records in all_records.items():
                print(
                    f"{dataset}: {len(records)} записей"
                )


if __name__ == "__main__":
    run_etl()
