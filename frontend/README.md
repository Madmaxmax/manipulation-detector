# Frontend

React-интерфейс для системы обнаружения манипуляций.

## Локальный запуск

```bash
npm install
npm run dev
```

По умолчанию frontend обращается к API по относительному пути `/api`.
В Docker это проксируется через nginx на контейнер `backend`.

Для локальной разработки можно указать:

```bash
VITE_API_BASE_URL=http://localhost:8080 npm run dev
```
