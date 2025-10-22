# API регистрации и аутентификации пользователей

Простое асинхронное API на FastAPI с JWT-аутентификацией.
(Уровень №2)

---
## Стек

- **FastAPI**, **SQLAlchemy**, **Pydantic**, **PostgreSQL + asyncpg**, **Alembic**, **JWT (PyJWT)**,
**bcrypt**

---
## Установка и запуск

### 1. Установка зависимостей

```powershell
pip install -r requirements.txt
```

### 2. Настройка .env файла

Создайте `.env` в корне проекта, на основе `.env.example`


### 3. Применить миграции

```powershell
alembic revision --autogenerate
alembic upgrade head
```

### 4. Запустик сервера

```powershell
python src/main.py
```

либо 

```powershell
uvicorn src.main:app
```

API будет доступен по адресу: http://127.0.0.1:8000/

Документация: http://127.0.0.1:8000/docs


---
## Эндпоинты

### POST `/register`
Регистрация нового пользователя

### POST `/login`
Вход в систему

### GET `/me`
Получение информации о текущем пользователе (требуется авторизация)

### POST `/logout`
Выход из системы

---


## Модели и схемы
### Поля:
- id - UUID, первичный ключ
- email - почта
- hashed_password - хеш пароля (bcrypt)
- created_at - дата создания в UTC


### Pydantic схемы:
- UserCreate - для регистрации 
- UserLogin - для входа 
- UserOut - для ответов API