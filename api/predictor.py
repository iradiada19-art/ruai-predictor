import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from pathlib import Path


class RuBERTPredictor:

    def __init__(self, model_path):
        self.model_path = Path(model_path)
        self.device = torch.device("cpu")

        print("Загрузка токенизатора...")

        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_path,
            local_files_only=True
        )

        print("Загрузка RuBERT...")

        self.model = AutoModelForSequenceClassification.from_pretrained(
            self.model_path,
            local_files_only=True
        )

        self.model.to(self.device)
        self.model.eval()

        self.labels = {
            0: "Human",
            1: "AI"
        }

        self.max_length = 256

        print("RuBERT успешно загружена!")

    def predict(self, text):

        if not isinstance(text, str) or not text.strip():
            raise ValueError("Текст не должен быть пустым")

        inputs = self.tokenizer(
            text,
            return_tensors="pt",
            truncation=True,
            padding="max_length",
            max_length=self.max_length
        )

        inputs = {
            key: value.to(self.device)
            for key, value in inputs.items()
        }

        with torch.inference_mode():
            outputs = self.model(**inputs)
            probabilities = torch.softmax(
                outputs.logits, dim=1
            )[0]

        predicted_class = int(torch.argmax(probabilities).item())

        return {
            "prediction": self.labels[predicted_class],
            "class_id": predicted_class,
            "probabilities": {
                "Human": round(probabilities[0].item(), 6),
                "AI": round(probabilities[1].item(), 6)
            }
        }