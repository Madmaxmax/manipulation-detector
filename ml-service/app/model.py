import os
from dataclasses import dataclass

import torch
from transformers import AutoModelForSequenceClassification
from transformers import AutoModelForTokenClassification
from transformers import AutoTokenizer

from app.schemas import AnalyzeResponse, SpanResult


TYPE_MODEL_PATH = os.getenv(
    "TYPE_MODEL_PATH",
    "/app/model/ai_forever_rubert_large_3g/type",
)

SPAN_MODEL_PATH = os.getenv(
    "SPAN_MODEL_PATH",
    "/app/model/ai_forever_rubert_large_3g/span",
)

MAX_LENGTH = int(os.getenv("MAX_LENGTH", "512"))

TYPE_THRESHOLDS = {
    "informational_semantic": float(os.getenv("THRESHOLD_INFORMATIONAL_SEMANTIC", "0.5")),
    "emotional_psychological": float(os.getenv("THRESHOLD_EMOTIONAL_PSYCHOLOGICAL", "0.5")),
    "rhetorical_linguistic": float(os.getenv("THRESHOLD_RHETORICAL_LINGUISTIC", "0.5")),
}

DEFAULT_TYPE_LABELS = [
    "informational_semantic",
    "emotional_psychological",
    "rhetorical_linguistic",
]


@dataclass
class TokenSpan:
    start: int
    end: int
    label: str
    score: float


class ManipulationModel:
    def __init__(self) -> None:
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        self.type_tokenizer = AutoTokenizer.from_pretrained(TYPE_MODEL_PATH)
        self.type_model = AutoModelForSequenceClassification.from_pretrained(TYPE_MODEL_PATH)
        self.type_model.to(self.device)
        self.type_model.eval()

        self.span_tokenizer = AutoTokenizer.from_pretrained(SPAN_MODEL_PATH)
        self.span_model = AutoModelForTokenClassification.from_pretrained(SPAN_MODEL_PATH)
        self.span_model.to(self.device)
        self.span_model.eval()

        self.type_labels = self._load_type_labels()
        self.span_id2label = self._load_span_labels()

        print("TYPE labels:", self.type_labels, flush=True)
        print("SPAN id2label:", self.span_id2label, flush=True)

    def predict(self, text: str) -> AnalyzeResponse:
        normalized_text = text.replace("\ufeff", "").strip()

        labels = self._predict_types(normalized_text)

        detected_types = [
            label
            for label, score in labels.items()
            if score >= TYPE_THRESHOLDS.get(label, 0.5)
        ]

        spans = self._predict_spans(normalized_text)

        return AnalyzeResponse(
            labels=labels,
            detected_types=detected_types,
            spans=spans,
        )

    def _load_type_labels(self) -> list[str]:
        config = self.type_model.config

        if hasattr(config, "id2label") and config.id2label:
            labels = [
                config.id2label[i]
                for i in range(len(config.id2label))
            ]

            normalized = [self._normalize_type_label(label) for label in labels]

            if len(normalized) == len(DEFAULT_TYPE_LABELS):
                return normalized

        return DEFAULT_TYPE_LABELS

    def _load_span_labels(self) -> dict[int, str]:
        config = self.span_model.config

        if hasattr(config, "id2label") and config.id2label:
            return {
                int(idx): str(label)
                for idx, label in config.id2label.items()
            }

        return {
            0: "O",
            1: "B-MANIP",
            2: "I-MANIP",
        }

    def _predict_types(self, text: str) -> dict[str, float]:
        encoded = self.type_tokenizer(
            text,
            truncation=True,
            max_length=MAX_LENGTH,
            padding=True,
            return_tensors="pt",
        )

        encoded = {
            key: value.to(self.device)
            for key, value in encoded.items()
        }

        with torch.no_grad():
            outputs = self.type_model(**encoded)
            logits = outputs.logits[0]

        probabilities = torch.sigmoid(logits).detach().cpu().tolist()

        result: dict[str, float] = {}

        for index, probability in enumerate(probabilities):
            if index < len(self.type_labels):
                label = self.type_labels[index]
            else:
                label = f"label_{index}"

            result[label] = round(float(probability), 4)

        for label in DEFAULT_TYPE_LABELS:
            result.setdefault(label, 0.0)

        return result

    def _predict_spans(self, text: str) -> list[SpanResult]:
        encoded = self.span_tokenizer(
            text,
            truncation=True,
            max_length=MAX_LENGTH,
            return_offsets_mapping=True,
            return_tensors="pt",
        )

        offset_mapping = encoded.pop("offset_mapping")[0].tolist()

        encoded = {
            key: value.to(self.device)
            for key, value in encoded.items()
        }

        with torch.no_grad():
            outputs = self.span_model(**encoded)
            logits = outputs.logits[0]
            probabilities = torch.softmax(logits, dim=-1)
            predicted_ids = torch.argmax(probabilities, dim=-1).detach().cpu().tolist()
            predicted_scores = torch.max(probabilities, dim=-1).values.detach().cpu().tolist()

        token_spans: list[TokenSpan] = []

        for token_index, label_id in enumerate(predicted_ids):
            start, end = offset_mapping[token_index]

            if start == end:
                continue

            raw_label = self.span_id2label.get(int(label_id), "O")
            normalized_label = self._normalize_span_label(raw_label)

            if normalized_label == "O":
                continue

            token_spans.append(
                TokenSpan(
                    start=start,
                    end=end,
                    label=normalized_label,
                    score=float(predicted_scores[token_index]),
                )
            )

        merged = self._merge_token_spans(text, token_spans)

        return [
            SpanResult(
                start=item.start,
                end=item.end,
                text=text[item.start:item.end],
                label=item.label,
                score=round(item.score, 4),
            )
            for item in merged
        ]

    def _merge_token_spans(self, text: str, token_spans: list[TokenSpan]) -> list[TokenSpan]:
        if not token_spans:
            return []

        result: list[TokenSpan] = []
        current = token_spans[0]

        for item in token_spans[1:]:
            same_label = item.label == current.label
            close_enough = item.start <= current.end + 2

            if same_label and close_enough:
                current = TokenSpan(
                    start=current.start,
                    end=item.end,
                    label=current.label,
                    score=max(current.score, item.score),
                )
            else:
                result.append(self._trim_span(text, current))
                current = item

        result.append(self._trim_span(text, current))

        return self._remove_invalid_spans(result)

    def _trim_span(self, text: str, span: TokenSpan) -> TokenSpan:
        start = span.start
        end = span.end

        while start < end and text[start].isspace():
            start += 1

        while end > start and text[end - 1].isspace():
            end -= 1

        return TokenSpan(
            start=start,
            end=end,
            label=span.label,
            score=span.score,
        )

    def _remove_invalid_spans(self, spans: list[TokenSpan]) -> list[TokenSpan]:
        result: list[TokenSpan] = []

        allowed_labels = set(DEFAULT_TYPE_LABELS)
        allowed_labels.add("manipulation")

        for span in spans:
            if span.start >= span.end:
                continue

            if span.label not in allowed_labels:
                continue

            result.append(span)

        return result

    def _normalize_type_label(self, label: str) -> str:
        value = str(label).strip()

        aliases = {
            "LABEL_0": "informational_semantic",
            "LABEL_1": "emotional_psychological",
            "LABEL_2": "rhetorical_linguistic",

            "0": "informational_semantic",
            "1": "emotional_psychological",
            "2": "rhetorical_linguistic",

            "informational-semantic": "informational_semantic",
            "emotional-psychological": "emotional_psychological",
            "rhetorical-linguistic": "rhetorical_linguistic",
        }

        return aliases.get(value, value)

    def _normalize_span_label(self, label: str) -> str:
        value = str(label).strip()

        if value in {"O", "LABEL_0", "0"}:
            return "O"

        if value.startswith("B-"):
            value = value[2:]

        if value.startswith("I-"):
            value = value[2:]

        if value.startswith("B_"):
            value = value[2:]

        if value.startswith("I_"):
            value = value[2:]

        value = value.strip()

        aliases = {
            "MANIP": "manipulation",
            "manip": "manipulation",
            "MANIPULATION": "manipulation",
            "manipulation": "manipulation",

            "informational-semantic": "informational_semantic",
            "informational_semantic": "informational_semantic",

            "emotional-psychological": "emotional_psychological",
            "emotional_psychological": "emotional_psychological",

            "rhetorical-linguistic": "rhetorical_linguistic",
            "rhetorical_linguistic": "rhetorical_linguistic",
        }

        return aliases.get(value, value)