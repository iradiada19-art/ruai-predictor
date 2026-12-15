# RuBERT Final — Model Files

Финальная обученная модель RuBERT для классификации русскоязычных текстов по происхождению:

- **Human** — текст, написанный человеком.
- **AI** — текст, сгенерированный искусственным интеллектом.

## Model Architecture

Модель основана на архитектуре RuBERT и использует библиотеку Hugging Face Transformers для загрузки и выполнения предсказаний.

## Repository Contents

В данной директории размещены конфигурационные файлы модели и токенизатор:

| Файл | Назначение |
|---|---|
| `config.json` | Конфигурация архитектуры модели |
| `environment.json` | Информация об окружении |
| `label_mapping.json` | Соответствие классов и меток |
| `metrics.json` | Метрики модели |
| `tokenizer.json` | Данные токенизатора |
| `tokenizer_config.json` | Конфигурация токенизатора |
| `training_config.json` | Параметры обучения |
| `training_history.json` | История обучения |

## Model Weights

Файл весов `model.safetensors` хранится отдельно на Яндекс Диске из-за большого размера.

**[Скачать веса модели RuBERT Final](https://disk.yandex.ru/d/A7y6M4sAE0szDg)**

После скачивания поместите файл `model.safetensors` в эту директорию.

Итоговая структура:

```text
rubert_final/
├── config.json
├── environment.json
├── label_mapping.json
├── metrics.json
├── model.safetensors
├── tokenizer.json
├── tokenizer_config.json
├── training_config.json
├── training_history.json
└── README.md
```

## Loading the Model

Для загрузки модели используется Hugging Face Transformers:

```python
from transformers import AutoTokenizer
from transformers import AutoModelForSequenceClassification

model_path = "models/rubert_final"

tokenizer = AutoTokenizer.from_pretrained(
    model_path,
    local_files_only=True
)

model = AutoModelForSequenceClassification.from_pretrained(
    model_path,
    local_files_only=True
)
```

**Важно:** для корректной загрузки необходимо предварительно скачать `model.safetensors` и поместить его в папку модели.
