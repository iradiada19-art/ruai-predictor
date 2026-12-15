# Models — RuAI Detector

В данной директории размещаются модели машинного обучения, используемые в проекте RuAI Detector.

## Model Structure

```text
models/
├── README.md
└── rubert_final/
    ├── README.md
    ├── config.json
    ├── environment.json
    ├── label_mapping.json
    ├── metrics.json
    ├── tokenizer.json
    ├── tokenizer_config.json
    ├── training_config.json
    └── training_history.json
```

## Available Models

### RuBERT Final

Финальная обученная модель для бинарной классификации русскоязычных текстов:

- `Human` — текст, написанный человеком.
- `AI` — текст, сгенерированный искусственным интеллектом.

Конфигурация модели, токенизатор и информация об обучении хранятся в директории `rubert_final/`.

**Веса модели (`model.safetensors`) размещены отдельно на Яндекс Диске** из-за большого размера файла.

[Скачать веса RuBERT Final](https://disk.yandex.ru/d/A7y6M4sAE0szDg)

После скачивания файл необходимо поместить в `models/rubert_final/`.

## Model Loading

Для загрузки модели используется библиотека Hugging Face Transformers.

Подробная информация о файлах, конфигурации и загрузке представлена в [README модели RuBERT Final](rubert_final/README.md).

## Storage Notes

Конфигурационные файлы и документация хранятся непосредственно в GitHub. Большие файлы весов размещаются отдельно и доступны по ссылкам на облачное хранилище.
