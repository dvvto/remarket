# Catalog Service

Сервис управления товарным каталогом маркетплейса.

## Описание

Catalog Service предоставляет REST API для управления товарами с полным CRUD функционалом:
- Создание товаров
- Получение товара по ID
- Список товаров с пагинацией и фильтрацией
- Обновление товаров
- Мягкое удаление (архивирование)

## Технологии

- **FastAPI** - веб-фреймворк
- **SQLAlchemy** - ORM для работы с БД
- **Pydantic** - валидация данных
- **OpenAPI 3.0** - спецификация API
- **datamodel-code-generator** - генерация моделей из OpenAPI

## Структура проекта

```
catalog-service/
├── src/main/resources/openapi/
│   └── products-api.yaml          # OpenAPI спецификация
├── app/
│   ├── generated/                 # Сгенерированные модели (в .gitignore)
│   │   └── models.py
│   ├── database.py                # Модели БД и конфигурация
│   └── main.py                    # FastAPI приложение
├── generate_models.sh             # Скрипт генерации моделей
├── requirements.txt               # Зависимости
├── requirements-dev.txt           # Dev зависимости
├── Dockerfile                     # Docker образ
└── docker-compose.yml             # Docker Compose конфигурация
```

## Установка и запуск

### Локальный запуск

1. Установите зависимости:
```bash
pip install -r requirements-dev.txt
```

2. Сгенерируйте модели из OpenAPI спецификации:
```bash
./generate_models.sh
```

3. Запустите сервис:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

### Запуск через Docker

```bash
docker-compose up --build
```

## API Endpoints

### Health Check
- `GET /health` - проверка состояния сервиса

### Products
- `POST /products` - создание товара
- `GET /products/{id}` - получение товара по ID
- `GET /products` - список товаров с пагинацией и фильтрацией
  - Query параметры:
    - `page` - номер страницы (default: 0)
    - `size` - размер страницы (default: 20)
    - `status` - фильтр по статусу (ACTIVE, INACTIVE, ARCHIVED)
    - `category` - фильтр по категории
- `PUT /products/{id}` - обновление товара
- `DELETE /products/{id}` - мягкое удаление (архивирование)

## Документация API

После запуска сервиса документация доступна по адресам:
- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc
- OpenAPI JSON: http://localhost:8001/openapi.json

## Генерация кода

Модели Pydantic генерируются автоматически из OpenAPI спецификации при сборке Docker образа.

Для ручной генерации:
```bash
./generate_models.sh
```

Сгенерированные файлы находятся в `app/generated/` и добавлены в `.gitignore`.

## Схема данных Product

| Поле          | Тип      | Обязательно | Описание                                    |
|---------------|----------|-------------|---------------------------------------------|
| id            | UUID     | Response    | Идентификатор товара                        |
| name          | string   | Да          | Название товара                             |
| description   | string   | Нет         | Описание товара                             |
| price         | decimal  | Да          | Цена товара (> 0)                           |
| stock         | integer  | Да          | Остаток на складе (>= 0)                    |
| category      | string   | Да          | Категория товара                            |
| status        | enum     | Да          | Состояние: ACTIVE, INACTIVE, ARCHIVED       |
| created_at    | datetime | Response    | Время создания                              |
| updated_at    | datetime | Response    | Время обновления                            |

## Примеры запросов

### Создание товара
```bash
curl -X POST http://localhost:8001/products \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Ноутбук",
    "description": "Мощный ноутбук для работы",
    "price": 75000.00,
    "stock": 10,
    "category": "Электроника",
    "status": "ACTIVE"
  }'
```

### Получение списка товаров
```bash
curl "http://localhost:8001/products?page=0&size=20&status=ACTIVE&category=Электроника"
```

### Обновление товара
```bash
curl -X PUT http://localhost:8001/products/{id} \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Ноутбук Pro",
    "description": "Обновленная модель",
    "price": 85000.00,
    "stock": 5,
    "category": "Электроника",
    "status": "ACTIVE"
  }'
```

### Удаление товара
```bash
curl -X DELETE http://localhost:8001/products/{id}