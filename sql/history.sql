-- RuAI Detector: безопасное историческое заполнение sentence_count
-- Отдельное имя функции: не конфликтует с ранее созданной функцией.
-- Обновляет только NULL в features.train / validation / test.
-- Не изменяет text, label и остальные признаки.

CREATE OR REPLACE FUNCTION features.backfill_sentence_count_history_v1(
    p_dataset TEXT DEFAULT NULL
)
RETURNS TABLE(dataset TEXT, updated_rows BIGINT)
LANGUAGE plpgsql
AS $$
DECLARE
    v_dataset TEXT;
    v_updated BIGINT;
    v_datasets TEXT[] := ARRAY['train', 'validation', 'test'];
BEGIN
    IF p_dataset IS NOT NULL
       AND p_dataset NOT IN ('train', 'validation', 'test') THEN
        RAISE EXCEPTION
            'Unknown dataset: %. Use train, validation, test or NULL.',
            p_dataset;
    END IF;

    FOREACH v_dataset IN ARRAY v_datasets LOOP
        IF p_dataset IS NULL OR p_dataset = v_dataset THEN
            EXECUTE format(
                'UPDATE features.%I AS f
                 SET sentence_count = (
                     SELECT COUNT(*)::INTEGER
                     FROM regexp_matches(
                         COALESCE(f.text, ''''),
                         ''[.!?]+'',
                         ''g''
                     )
                 )
                 WHERE f.sentence_count IS NULL',
                v_dataset
            );

            GET DIAGNOSTICS v_updated = ROW_COUNT;
            dataset := v_dataset;
            updated_rows := v_updated;
            RETURN NEXT;
        END IF;
    END LOOP;
END;
$$;

-- Функция создана. Запуск заполнения выполняется Python-скриптом.
