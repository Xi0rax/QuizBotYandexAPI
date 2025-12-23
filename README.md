# 🧠 Python Quiz Bot (Telegram)

Телеграм-бот для проведения викторины по Python, реализованный с использованием **aiogram** и базы данных **Yandex Database (YDB)**.  
Бот работает через **webhook** и подходит для деплоя в serverless-средах (например, Yandex Cloud Functions).

---

## 📌 Возможности

- Викторина с вопросами по Python
- Хранение состояния пользователя (текущий вопрос, счёт)
- Кнопки с вариантами ответов (Inline Keyboard)
- Подсчёт результата и вывод итогов
- Хранение данных в YDB

---

## 🗂 Структура проекта

```
├── database.py # Подключение и работа с YDB
├── handlers.py # Telegram-хендлеры (команды и callback-кнопки)
├── service.py # Бизнес-логика квиза
├── tb_webhook.py # Точка входа для webhook
├── sql.txt # SQL-схема и тестовые данные
├── requirements.txt # Зависимости
└── README.md
```


---

## 🧩 Описание файлов

### `database.py`
- Инициализация подключения к **YDB**
- Создание пула сессий
- Универсальные функции:
  - `execute_select_query`
  - `execute_update_query`

Используются переменные окружения:
- `YDB_ENDPOINT`
- `YDB_DATABASE`

---

### `handlers.py`
Содержит Telegram-хендлеры:
- `/start` — приветствие и кнопка начала игры
- `/quiz` или кнопка **«Начать игру»** — старт квиза
- Callback-обработчики:
  - `right_answer`
  - `wrong_answer`

---

### `service.py`
Бизнес-логика квиза:
- Получение вопросов из БД
- Генерация inline-кнопок с вариантами ответов
- Хранение и обновление состояния пользователя
- Подсчёт очков

Основные функции:
- `new_quiz`
- `get_question`
- `update_quiz_state`
- `get_quiz_index`
- `get_score_count`

---

### `tb_webhook.py`
Webhook-обработчик для Telegram:
- Инициализация `Bot` и `Dispatcher`
- Приём обновлений от Telegram
- Подходит для serverless-развёртывания

Использует переменную окружения:
- `API_TOKEN` — токен Telegram-бота

---

### `sql.txt`
SQL-скрипт для YDB:
- Таблица `quiz_state` — состояние пользователя
- Таблица `quiz_question` — вопросы квиза
- Пример наполнения вопросами

---

### `requirements.txt`
```text
aiogram
ydb
```

# ⚙️ Установка и запуск
1. Установить зависимости

    ```bash
    pip install -r requirements.txt
    ```

2. Настроить переменные окружения
    ```
    export API_TOKEN="YOUR_TELEGRAM_BOT_TOKEN"
    export YDB_ENDPOINT="grpcs://..."
    export YDB_DATABASE="/ru-central1/..."
    ```

3. Создать таблицы в YDB
    
    Выполнить SQL из файла sql.txt в консоли YDB.