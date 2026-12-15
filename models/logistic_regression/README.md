# Logistic Regression — Baseline Model

## Overview

Logistic Regression — одна из моделей, исследованных в рамках проекта **RuAI Detector** для классификации русскоязычных текстов по происхождению.

Модель использует векторизацию текста методом TF-IDF и алгоритм Logistic Regression для бинарной классификации.

Классы:
- `0` — Human (текст человека).
- `1` — AI (текст искусственного интеллекта).

## Architecture

Модель построена на комбинации двух компонентов:

1. **TF-IDF (Term Frequency–Inverse Document Frequency)** — преобразование текстовых данных в числовые векторы признаков.
2. **Logistic Regression** — алгоритм машинного обучения для бинарной классификации.

## Model Evaluation

В ходе сравнительных экспериментов Logistic Regression с TF-IDF показала лучшие результаты среди рассмотренных baseline-моделей.

### Validation Results

| Metric | Score |
|---|---:|
| Accuracy | 0.7169 |
| F1-score | 0.7044 |
| ROC-AUC | 0.7980 |

### Test Results

| Metric | Score |
|---|---:|
| Accuracy | 0.7111 |
| Precision | 0.7312 |
| Recall | 0.6677 |
| F1-score | 0.6980 |
| ROC-AUC | 0.7928 |

## Role in the Project

Logistic Regression использовалась как основная baseline-модель для сравнения качества различных подходов к классификации текстов.

Результаты экспериментов позволили оценить эффективность классического машинного обучения перед дальнейшей работой с трансформерной архитектурой RuBERT.

В проекте Logistic Regression представляет экспериментальное направление, а RuBERT используется в отдельном сервисе предсказаний через FastAPI.

## Implementation

Эксперименты с моделью проводились в Jupyter Notebook:

`notebooks/03_ml.ipynb`

Результаты и ход разработки представлены в исследовательских материалах проекта.

## Notes

Данная директория предназначена для документации baseline-модели. Файлы обученного классификатора и TF-IDF-векторизатора добавляются отдельно, если они сохранены как самостоятельные артефакты.

## Project

GitHub: [RuAI Detector](https://github.com/iradiada19-art/ruai-predictor)
