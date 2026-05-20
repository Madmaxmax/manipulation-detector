# Manipulation Detector

Проект пользовательского интерфейса системы обнаружения манипуляций в русскоязычных текстах СМИ.

## Состав проекта

```text
manipulation-detector-full/
├── frontend/       # React + nginx
├── backend/        # Go API-сервер
├── ml-service/     # Python FastAPI ML-сервис
├── migrations/     # SQL-инициализация PostgreSQL
└── docker-compose.yml
```

## Архитектура

```text
React frontend
   ↓
Go backend
   ↓
Python ML service
   ↓
PostgreSQL
```

Frontend обращается к backend через относительный путь `/api`.
В Docker запросы проксируются nginx из контейнера `frontend` в контейнер `backend`.

## Запуск

Из корня проекта:

```bash
docker compose up --build
```

После запуска:

```text
Frontend:  http://localhost:3000
Backend:   http://localhost:8080/health
ML service: http://localhost:8000/health
PostgreSQL: localhost:5432
```

## Проверка API

```bash
curl -X POST http://localhost:8080/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"text":"Они скрывают правду, а опасность уже очевидна."}'
```