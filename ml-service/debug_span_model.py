import os

import torch
from transformers import AutoTokenizer, AutoModelForTokenClassification


SPAN_MODEL_PATH = os.getenv(
    "SPAN_MODEL_PATH",
    "/app/model/ai_forever_rubert_large_3g/span",
)

with open("/app/debug_texts.txt", "r", encoding="utf-8") as file:
    TEXTS = [line.strip() for line in file if line.strip()]


def main() -> None:
    print("=" * 100)
    print("SPAN MODEL DEBUG")
    print("=" * 100)
    print(f"SPAN_MODEL_PATH: {SPAN_MODEL_PATH}")
    print()

    tokenizer = AutoTokenizer.from_pretrained(SPAN_MODEL_PATH)
    model = AutoModelForTokenClassification.from_pretrained(SPAN_MODEL_PATH)
    model.eval()

    print("MODEL CONFIG")
    print("-" * 100)
    print(f"num_labels: {model.config.num_labels}")
    print(f"id2label: {model.config.id2label}")
    print(f"label2id: {model.config.label2id}")
    print()

    for text_index, text in enumerate(TEXTS, start=1):
        print("=" * 100)
        print(f"TEXT #{text_index}")
        print("=" * 100)
        print(text)
        print()

        encoded = tokenizer(
            text,
            truncation=True,
            max_length=512,
            return_offsets_mapping=True,
            return_tensors="pt",
        )

        offsets = encoded.pop("offset_mapping")[0].tolist()

        with torch.no_grad():
            outputs = model(**encoded)
            logits = outputs.logits[0]
            probabilities = torch.softmax(logits, dim=-1)
            predicted_ids = torch.argmax(probabilities, dim=-1).tolist()
            predicted_scores = torch.max(probabilities, dim=-1).values.tolist()

        tokens = tokenizer.convert_ids_to_tokens(encoded["input_ids"][0])

        print("ALL TOKENS")
        print("-" * 100)

        for i, token in enumerate(tokens):
            start, end = offsets[i]
            label_id = int(predicted_ids[i])
            label = model.config.id2label.get(label_id, str(label_id))
            score = float(predicted_scores[i])

            fragment = "" if start == end else text[start:end]

            print(
                f"{i:03d} | "
                f"token={token!r:22} | "
                f"fragment={fragment!r:24} | "
                f"offset=({start:03d},{end:03d}) | "
                f"label_id={label_id:<2} | "
                f"label={label!r:18} | "
                f"score={score:.4f}"
            )

        print()
        print("NON-O TOKENS")
        print("-" * 100)

        found = False

        for i, token in enumerate(tokens):
            start, end = offsets[i]
            label_id = int(predicted_ids[i])
            label = model.config.id2label.get(label_id, str(label_id))
            score = float(predicted_scores[i])

            if start == end:
                continue

            if str(label) in {"O", "LABEL_0", "0"}:
                continue

            found = True
            fragment = text[start:end]

            print(
                f"{i:03d} | "
                f"token={token!r:22} | "
                f"fragment={fragment!r:24} | "
                f"offset=({start},{end}) | "
                f"label_id={label_id} | "
                f"label={label!r} | "
                f"score={score:.4f}"
            )

        if not found:
            print("Span-РјРѕРґРµР»СЊ РЅРµ РІС‹РґРµР»РёР»Р° РЅРё РѕРґРЅРѕРіРѕ С‚РѕРєРµРЅР° РєСЂРѕРјРµ O / LABEL_0.")

        print()


if __name__ == "__main__":
    main()
