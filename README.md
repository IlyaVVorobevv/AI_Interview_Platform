# Платформа подготовки к ОГЭ и ЕГЭ

Backend на FastAPI, SQLAlchemy и PostgreSQL. Реализованы Auth Service
(регистрация, JWT и профиль) и Course Service (каталог курсов).
API Gateway и остальные сервисы пока являются заготовками и не запускаются.

## Структура импортов

Все внутренние импорты идут от корня репозитория:

```python
from services.auth_service.app.models import User
from services.course_service.app.models import Course
from shared.repositories.base import BaseRepository
```

Сервисы имеют разные полные имена пакетов. Для новых файлов сохраняйте
этот формат. Импорты `from app...` и ручное изменение `sys.path` не требуются.

## Установка на Windows / PowerShell

Нужны Python 3.10+ и PostgreSQL 16 (локально либо через Docker).
Откройте терминал в корне репозитория:

```powershell
Set-Location C:\Users\vorob\PycharmProjects\AI_Interview_Platform
```

Если виртуальное окружение ещё не создано:

```powershell
py -3.10 -m venv .venv
```

Установите проект вместе с зависимостями для разработки:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

`-e` устанавливает проект в режиме разработки: изменения исходников доступны
сразу. Основной список зависимостей находится в `pyproject.toml`.
Файлы `requirements.txt` внутри сервисов описывают их отдельные зависимости;
для работы со всем репозиторием используйте команду выше.

Во всех командах ниже используется Python из `.venv`, поэтому активировать
окружение через `Activate.ps1` не обязательно.

## Настройки и PostgreSQL

Создайте `.env` из примеров, сохранив уже существующие настройки:

```powershell
if (-not (Test-Path services/auth_service/.env)) {
    Copy-Item services/auth_service/.env.example services/auth_service/.env
}
if (-not (Test-Path services/course_service/.env)) {
    Copy-Item services/course_service/.env.example services/course_service/.env
}
```

Проверьте параметры подключения. В Auth Service замените пример `SECRET_KEY`
случайным секретом. Его можно сгенерировать командой:

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
```

Настройки читаются из `.env` конкретного сервиса независимо от рабочего
каталога. Существующие `.env` не хранятся в Git.

Если используете Docker, запустите Docker Desktop, затем:

```powershell
docker compose up -d postgres
```

Compose создаёт `auth_db` при первой инициализации PostgreSQL. Если остальные
БД ещё не созданы, выполните по одному разу:

```powershell
docker compose exec postgres createdb -U postgres course_db
docker compose exec postgres createdb -U postgres test_auth_db
```

Сообщение `database already exists` означает, что повторное создание не нужно.
Для локального PostgreSQL создайте такие же БД любым привычным инструментом.
Имена выше соответствуют `.env.example`. При других настройках используйте
собственные имена: тесты Auth Service обращаются к `test_` + `DB_NAME`.
Compose запускает только PostgreSQL; приложения запускаются отдельно.

Примените миграции из корня репозитория:

```powershell
.\.venv\Scripts\python.exe -m alembic -c services/auth_service/alembic.ini upgrade head
.\.venv\Scripts\python.exe -m alembic -c services/course_service/alembic.ini upgrade head
```

Alembic использует `.env` своего сервиса. Для проверки миграций без изменения
БД доступна генерация SQL:

```powershell
.\.venv\Scripts\python.exe -m alembic -c services/auth_service/alembic.ini upgrade head --sql
.\.venv\Scripts\python.exe -m alembic -c services/course_service/alembic.ini upgrade head --sql
```

## Запуск сервисов

В первом терминале, из корня репозитория:

```powershell
.\.venv\Scripts\python.exe -m uvicorn services.auth_service.app.main:app --reload --host 127.0.0.1 --port 8000
```

Во втором терминале, также из корня:

```powershell
.\.venv\Scripts\python.exe -m uvicorn services.course_service.app.main:app --reload --host 127.0.0.1 --port 8001
```

| Сервис | Swagger | Проверка HTTP |
|---|---|---|
| Auth | [localhost:8000/docs](http://127.0.0.1:8000/docs) | [localhost:8000/](http://127.0.0.1:8000/) |
| Course | [localhost:8001/docs](http://127.0.0.1:8001/docs) | [localhost:8001/health](http://127.0.0.1:8001/health) |

У Course Service есть `/db-check` для проверки подключения к БД.
Остановка каждого сервиса — `Ctrl+C` в его терминале.

## Тесты

Команды выполняются из корня репозитория.

Все тесты:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Только Auth Service:

```powershell
.\.venv\Scripts\python.exe -m pytest services/auth_service/tests -q
```

Только Course Service:

```powershell
.\.venv\Scripts\python.exe -m pytest services/course_service/tests -q
```

Auth-тестам нужна отдельная `test_auth_db`. Фикстуры создают и удаляют таблицы
в этой тестовой БД; миграции для неё заранее применять не требуется.
Текущие тесты Course Service проверяют загрузку обоих приложений, HTTP-маршруты,
OpenAPI и изоляцию ORM-метаданных. Они не подключаются к PostgreSQL, но требуют
валидных `.env` обоих сервисов. CRUD курсов пока не покрыт тестами.

Только сбор тестов без выполнения:

```powershell
.\.venv\Scripts\python.exe -m pytest --collect-only -q
```

## PyCharm

1. Откройте корень репозитория как проект.
2. Выберите интерпретатор `.venv\Scripts\python.exe` в настройках Python Interpreter.
3. Единственный Sources Root — корень репозитория. Каталоги сервисов и их `app`
   отдельно отмечать не нужно. Конфигурация `.idea/AI_Interview_Platform.iml`
   уже использует этот путь.
4. В списке Run Configurations доступны `Auth Service`, `Course Service`,
   `All Tests`, `Auth Tests` и `Course Tests` из каталога `.run`.
5. Если после обновления файлов осталась старая подсветка, переоткройте проект,
   чтобы IDE перечитала настройки и переиндексировала пакеты.

Сервисы запускаются конфигурациями Python с модулем `uvicorn`, тесты — с модулем
`pytest`. Рабочий каталог во всех готовых конфигурациях — корень проекта.
