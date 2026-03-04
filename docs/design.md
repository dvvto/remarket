# Разделение по доменам

| Домен                       | Сервис                 | Зона ответственности                                                                                                                                      |
| --------------------------- | ---------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **User Management Domain**  | User Service           | Регистрация, аутентификация, авторизация, профили пользователей, управление сессиями                                                                      |
| **Product Catalog Domain**  | Catalog Service        | CRUD товаров, управление категориями, атрибуты товаров, поиск и фильтрация, управление остатками (inventory), публикация/снятие с публикации              |
| **Personalization Domain**  | Recommendation Service | ML-модели рекомендаций, анализ поведения, генерация персонализированных лент, A/B тестирование алгоритмов, feature engineering                            |
| **Order Management Domain** | Order Service          | Жизненный цикл заказа (корзина -> оформление -> подтверждение -> доставка -> завершение), управление статусами, резервирование товаров, отмены и возвраты |
| **Payment Domain**          | Payment Service        | Обработка платежей, интеграция со шлюзами, расчёт комиссий, выплаты продавцам, финансовая отчётность                                                      |
| **Notification Domain**     | Notification Service   | Шаблонизация уведомлений, мультиканальная доставка (email, SMS, push), предпочтения пользователей по каналам, трекинг доставки                            |
| **Analytics Domain**        | Analytics Service      | Сбор событий, агрегация метрик, отчёты для продавцов и администраторов, data warehouse                                                                    |


# Аргументация

**User Service отдельно** - аутентификация критична для безопасности и требует особых политик (JWT, refresh tokens, MFA). Изолирование позволяет централизовать security.

**Catalog Service отдельно от Recommendations** - каталог требует ACID-транзакций для инвентаря, в то время как рекомендации работают с eventual consistency и требуют совершенно другой инфраструктуры (GPU для ML, feature stores).

**Order Service отдельно от Payment** - заказы имеют сложный state machine, в то время как платежи требуют идемпотентности и интеграции с внешними шлюзами. Разделение позволяет обрабатывать платежи асинхронно и повторно при ошибках.

**Notification Service отдельно** - отправка уведомлений не должна блокировать основной flow (если SMS-провайдер недоступен, заказ всё равно создаётся).


# Владение данными

## User Service

**Данные:**

    Таблицы: users, user_profiles, roles, permissions, sessions


## Catalog Service
**Данные:**

    Таблицы: products, categories, inventory, product_images
    Индексы: Elasticsearch для полнотекстового поиска
    Кэш: Redis для популярных товаров


## Recommendation Service
**Данные:**

    Feature Store: Redis (user embeddings, item embeddings)
    Model Artifacts: S3 (сериализованные модели)

## Order Service
**Данные:**

    Таблицы: orders, order_items


# Payment Service
**Данные:**

    Таблицы: transactions, invoices, seller_balances, commission_rules, payouts


## Notification Service
**Данные:**

    Таблицы: templates, notification_history


# Взаимодействия сервисов
## Синхронные
| От                     | До              | Назначение                          | Почему sync                                |
| ---------------------- | --------------- | ----------------------------------- | ------------------------------------------ |
| API Gateway            | Все сервисы     | Проксирование запросов              | Требуется immediate response для UI        |
| Order Service          | Catalog Service | Проверка наличия, резервирование    | Нельзя создать заказ без проверки stock    |
| Order Service          | Payment Service | Создание платежа                    | Нужен payment intent перед редиректом      |
| Recommendation Service | Catalog Service | Получение актуальных данных товаров | Нужны цены и availability для ранжирования |

## Асинхронные
| Producer        | Event                | Consumers                                       | Назначение                                 |
| --------------- | -------------------- | ----------------------------------------------- | ------------------------------------------ |
| Order Service   | `OrderCreated`       | Notification Service, Analytics, Recommendation | Уведомление продавца, обновление метрик    |
| Order Service   | `OrderStatusChanged` | Notification Service, Analytics                 | Информирование покупателя о доставке       |
| Payment Service | `PaymentProcessed`   | Order Service, Notification Service, Analytics  | Подтверждение оплаты, активация заказа     |
| Payment Service | `PaymentFailed`      | Order Service, Notification Service             | Отмена резерва, уведомление о проблеме     |
| Catalog Service | `ProductUpdated`     | Recommendation Service, Search Engine           | Переиндексация, обновление embeddings      |
| Catalog Service | `StockChanged`       | Recommendation Service                          | Корректировка рекомендаций по availability |
| User Service    | `UserRegistered`     | Notification Service, Recommendation            | Welcome email, инициализация профиля       |
| User Service    | `ProfileUpdated`     | Recommendation Service                          | Обновление предпочтений                    |
