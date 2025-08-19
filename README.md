# Org Catalog API (FastAPI + Pydantic + SQLAlchemy + Alembic)

Полностью готовое решение тестового задания.

## Стек
- FastAPI (Swagger UI/Redoc из коробки)
- Pydantic v2
- SQLAlchemy 2.0
- Alembic
- PostgreSQL + PostGIS (геопоиск)
- pytest
- docker-compose

## Схема данных
- **activities**: дерево (adjacency list) c ограничением глубины `depth <= 3` (CHECK)
- **buildings**: адрес + `latitude/longitude` + `location geography(Point,4326)` c GIST-индексом
- **organizations**: организация, `building_id`
- **phone_numbers**: телефоны организации (1:N)
- **organization_activities**: M:N

Alembic-миграция создаёт расширение PostGIS, таблицы, индексы и заполняет тестовыми данными:
- Деятельности: `Еда → {Мясная, Молочная}`, `Автомобили → {Грузовые, Легковые → {Запчасти, Аксессуары}}`
- Несколько зданий в Москве
- `ООО "Рога и Копыта"`, `ООО "АвтоМир"`, `ИП "Ферма Иванова"`, `ООО "Грузовик-Сервис"`

## Аутентификация
Статический API‑ключ через заголовок `X-API-Key`. Дефолтное значение: `supersecretkey` (см. переменные окружения).

## Эндпоинты (все требуют `X-API-Key`)
- `GET /buildings` — список зданий
- `GET /buildings/{building_id}/organizations` — организации в здании
- `GET /organizations/{id}` — карточка организации (здание, телефоны, деятельности)
- `GET /organizations?building_id=&activity_id=&q=` — список организаций с фильтрами (здание, вид деятельности, поиск по названию, регистронезависимый)
- `GET /organizations/by-activity/{activity_id}` — все организации, относящиеся к виду деятельности
- `GET /organizations/near?lat=&lon=&radius_m=` — организации в радиусе (ST_DWithin)
- `GET /organizations/in-bbox?min_lat=&min_lon=&max_lat=&max_lon` — организации в прямоугольнике (ST_MakeEnvelope + ST_Within)

Swagger UI: `http://localhost:8000/docs`  
ReDoc: `http://localhost:8000/redoc`

## Запуск на «чистом» Linux-сервере через docker-compose
1. Установить Docker и docker-compose:
   ```bash
   # Пример для Debian/Ubuntu
   sudo apt-get update
   sudo apt-get install -y docker.io docker-compose
   sudo systemctl enable --now docker
   docker --version
   docker-compose --version
   ```
2. Скопировать проект на сервер (scp/rsync/git). В каталоге проекта можно (опционально) создать `.env`:
   ```bash
   cp .env.example .env
   # при необходимости поменяйте DATABASE_URL и API_KEY
   ```
3. Собрать и поднять:
   ```bash
   docker-compose build app
   docker-compose up -d app
   docker-compose logs -f app
   ```
   Alembic применится автоматически, сервис станет доступен на `http://<SERVER_IP>:8000`.

4. Протестировать API с ключом:
   ```bash
   curl -H "X-API-Key: supersecretkey" http://localhost:8000/buildings
   ```

## Запуск тестов
Запустить контейнер с тестами (он сам выполнит `alembic upgrade head`):
```bash
docker-compose run --rm tests
```

## Примечания по реализации
- Ограничение глубины дерева деятельностей: `CHECK depth BETWEEN 1 AND 3` (гарантия на уровне БД).
- Поиск по дереву: рекурсивная CTE (`WITH RECURSIVE`) через SQLAlchemy 2.0.
- Геопоиск:
  - радиус: `ST_DWithin(buildings.location, point::geography, radius_m)`
  - прямоугольник: `ST_MakeEnvelope(min_lon,min_lat,max_lon,max_lat,4326)` + `ST_Within(location::geometry, envelope)`
  - GIST-индекс по `location` для ускорения.
- Безопасность: глобальная схема `ApiKeyAuth` в OpenAPI и зависимость `X-API-Key` на всех роутерах.

## Лицензия
MIT
