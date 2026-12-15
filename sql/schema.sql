-- RuAI Detector
-- PostgreSQL schema definition for the existing Offline Feature Store.
--
-- IMPORTANT:
-- 1. Connect to the database `ruai_detector` before running this script.
-- 2. This script creates schemas and empty tables only.
-- 3. It does NOT import CSV data and does NOT overwrite existing records.
-- 4. Column names and data types are aligned with the ETL pipeline.

BEGIN;

-- =========================================================
-- 1. LOGICAL DATA LAYERS
-- =========================================================

CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS clean;
CREATE SCHEMA IF NOT EXISTS features;

COMMENT ON SCHEMA raw IS
'Исходные записи датасета без изменений на уровне слоя хранения.';

COMMENT ON SCHEMA clean IS
'Подготовленные записи. В текущей реализации text и label сохраняются без изменения.';

COMMENT ON SCHEMA features IS
'Текстовые записи с рассчитанными структурными признаками (Offline Feature Store).';


-- =========================================================
-- 2. RAW LAYER
-- Columns: text, label
-- =========================================================

CREATE TABLE IF NOT EXISTS raw.train (
    text  TEXT,
    label BIGINT
);

CREATE TABLE IF NOT EXISTS raw.validation (
    text  TEXT,
    label BIGINT
);

CREATE TABLE IF NOT EXISTS raw.test (
    text  TEXT,
    label BIGINT
);


-- =========================================================
-- 3. CLEAN LAYER
-- Columns: text, label
-- Current ETL keeps these values unchanged.
-- =========================================================

CREATE TABLE IF NOT EXISTS clean.train (
    text  TEXT,
    label BIGINT
);

CREATE TABLE IF NOT EXISTS clean.validation (
    text  TEXT,
    label BIGINT
);

CREATE TABLE IF NOT EXISTS clean.test (
    text  TEXT,
    label BIGINT
);


-- =========================================================
-- 4. FEATURES LAYER
-- Columns aligned with pipeline.py:
-- text, label, text_length, word_count, digit_count,
-- punctuation_count, sentence_count
-- =========================================================

CREATE TABLE IF NOT EXISTS features.train (
    text               TEXT,
    label              BIGINT,
    text_length        BIGINT,
    word_count         BIGINT,
    digit_count        BIGINT,
    punctuation_count  BIGINT,
    sentence_count     INTEGER
);

CREATE TABLE IF NOT EXISTS features.validation (
    text               TEXT,
    label              BIGINT,
    text_length        BIGINT,
    word_count         BIGINT,
    digit_count        BIGINT,
    punctuation_count  BIGINT,
    sentence_count     INTEGER
);

CREATE TABLE IF NOT EXISTS features.test (
    text               TEXT,
    label              BIGINT,
    text_length        BIGINT,
    word_count         BIGINT,
    digit_count        BIGINT,
    punctuation_count  BIGINT,
    sentence_count     INTEGER
);


-- =========================================================
-- 5. TABLE AND COLUMN DOCUMENTATION
-- =========================================================

COMMENT ON COLUMN raw.train.text IS 'Исходный текст.';
COMMENT ON COLUMN raw.train.label IS 'Метка класса: 0 — Human, 1 — AI.';

COMMENT ON COLUMN clean.train.text IS 'Подготовленный текст; в текущем ETL сохраняется без изменения.';
COMMENT ON COLUMN clean.train.label IS 'Метка класса: 0 — Human, 1 — AI.';

COMMENT ON COLUMN features.train.text IS 'Текст, для которого рассчитаны признаки.';
COMMENT ON COLUMN features.train.label IS 'Метка класса: 0 — Human, 1 — AI.';
COMMENT ON COLUMN features.train.text_length IS 'Количество символов в тексте.';
COMMENT ON COLUMN features.train.word_count IS 'Количество слов, определяемое разбиением text.split().';
COMMENT ON COLUMN features.train.digit_count IS 'Количество десятичных цифр.';
COMMENT ON COLUMN features.train.punctuation_count IS 'Количество символов, не являющихся буквенно-цифровыми или пробельными.';
COMMENT ON COLUMN features.train.sentence_count IS 'Количество групп знаков завершения предложения . ! ?';


COMMIT;

-- Expected logical structure:
--
-- raw
--   ├── train       (text TEXT, label BIGINT)
--   ├── validation  (text TEXT, label BIGINT)
--   └── test        (text TEXT, label BIGINT)
--
-- clean
--   ├── train       (text TEXT, label BIGINT)
--   ├── validation  (text TEXT, label BIGINT)
--   └── test        (text TEXT, label BIGINT)
--
-- features
--   ├── train       (text, label, text_length, word_count,
--   │                digit_count, punctuation_count, sentence_count)
--   ├── validation  (same columns)
--   └── test        (same columns)
