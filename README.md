# Educational CRM Backend

Тестовое задание — CRM для учебного центра на FastAPI.

Стек: Python, FastAPI, SQLAlchemy (SQLite), Google Gemini.

## Запуск

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Создай `.env` в корне:

```
DATABASE_URL=sqlite:///./crm.db
GEMINI_API_KEY=твой_ключ
```

Дальше:

```bash
python seed.py
uvicorn app.main:app --reload
```

Документация: http://127.0.0.1:8000/docs

## Основные ручки

- `/students`, `/teachers`, `/groups`, `/attendance` — обычный CRUD
- `/groups/{id}/students` — добавить/убрать студента из группы
- `/ai/chat` — вопрос к ассистенту по данным из БД
- `/stats` — сводка по системе

Пример:

```bash
curl -X POST http://127.0.0.1:8000/ai/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Who has most absences?"}'
```

## Структура

```
app/
  main.py
  models.py
  schemas.py
  database.py
  config.py
  routers/
  services/ai_service.py
seed.py
```
