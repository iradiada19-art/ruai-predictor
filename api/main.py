from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from .predictor import RuBERTPredictor
from .schemas import (
    PredictionRequest,
    PredictionResponse,
    HealthResponse
)

BASE_DIR = Path(__file__).resolve().parents[1]
MODEL_DIR = BASE_DIR / "models" / "rubert_final"
STATIC_DIR = BASE_DIR / "static"

predictor = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global predictor
    predictor = RuBERTPredictor(MODEL_DIR)
    yield
    predictor = None


app = FastAPI(
    title="RuAI Detector API",
    description="Классификация русскоязычных текстов с помощью RuBERT",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health", response_model=HealthResponse)
def health():
    return {
        "status": "ready" if predictor is not None else "loading",
        "model": "RuBERT"
    }


@app.post("/predict", response_model=PredictionResponse)
def predict(request: PredictionRequest):

    if predictor is None:
        raise HTTPException(
            status_code=503,
            detail="Модель еще не загружена"
        )

    try:
        result = predictor.predict(request.text)

        return {
            **result,
            "disclaimer": (
                "Результат является вероятностной оценкой "
                "и не доказывает авторство текста."
            )
        }

    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Ошибка при обработке текста"
        )