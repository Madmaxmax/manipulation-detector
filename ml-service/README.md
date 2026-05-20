# Manipulation Detection ML Service

Начальный ML-микросервис для системы обнаружения манипулятивных фрагментов в русскоязычных текстах СМИ.

Сервис написан на FastAPI и предназначен для подключения к Go backend через HTTP.

## Структура

```text
ml-service/
├── app/
│   ├── main.py
│   ├── model.py
│   └── schemas.py
├── model/
├── requirements.txt
├── Dockerfile
└── README.md
```

## Запуск локально

```bash
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## Запуск через Docker

```bash
docker build -t manipulation-ml-service .
docker run -p 8000:8000 manipulation-ml-service
```

## Проверка работоспособности

```bash
curl http://localhost:8000/health
```

Ожидаемый ответ:

```json
{
  "status": "ok"
}
```

## Анализ текста

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text":"Они скрывают правду, а опасность уже очевидна."}'
```

Пример ответа:

```json
{
  "labels": {
    "informational_semantic": 0.78,
    "emotional_psychological": 0.81,
    "rhetorical_linguistic": 0.74
  },
  "detected_types": [
    "informational_semantic",
    "emotional_psychological",
    "rhetorical_linguistic"
  ],
  "spans": [
    {
      "start": 4,
      "end": 12,
      "text": "скрывают",
      "label": "informational_semantic",
      "score": 0.7
    }
  ]
}
```