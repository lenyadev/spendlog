# Spendlog

Персональный трекер расходов, бюджетов 50/30/20, накопительных целей и месячных лимитов для развёртывания на своём сервере.

<p align="center">
  <img src="web/static/screenshots/dashboard-dark.png" alt="Spendlog — тёмная тема" width="49%" />
  <img src="web/static/screenshots/dashboard-light.png" alt="Spendlog — светлая тема" width="49%" />
</p>

## Возможности

- **Операции, теги и шаблоны** — учёт доходов и расходов с автоподбором категории, повторяющимися платежами и быстрыми шаблонами.
- **Бюджет 50/30/20 и лимиты** — распределение расходов по группам («Нужды / Желания / Будущее»), месячные лимиты с прогресс-барами и финансовые цели.
- **Аналитика и экспорт отчётов** — сравнение периодов, структура трат, инсайты и выгрузка отчётов в CSV, XLSX и PDF.
- **Telegram-бот** — запись операций текстом (`Кофе 250`, `+50000 Зарплата #работа`), отмена последней записи, сводки `/digest`, графики `/stats`, лимиты `/budget` и цели `/goals`.
- **Темы и PWA** — светлая и тёмная темы, адаптивный интерфейс для компьютера и телефона.
- **Приватность** — работает в Docker на вашем сервере или ПК, все данные хранятся в вашей базе PostgreSQL.

## Быстрый старт

Понадобится только установленный **Docker** (с Docker Compose v2). Исходный код скачивать не нужно — используются готовые образы из GHCR.

### Через CLI-утилиту (рекомендуется)

Скачайте бинарник `spendlog` для вашей ОС со страницы [Releases](https://github.com "Релизы Spendlog на GitHub") и запустите мастер установки:

```bash
chmod +x spendlog
./spendlog install
```

# Для macOS: снять карантин Gatekeeper перед первым запуском
```bash
xattr -d com.apple.quarantine spendlog
./spendlog install
```

Мастер создаст рабочую директорию, скачает `docker-compose.prod.yml`, сгенерирует `.env` со случайными ключами и запустит контейнеры. После запуска интерфейс откроется по адресу `http://localhost:8080`.

Управление установкой:

```bash
./spendlog          # интерактивное меню
./spendlog start    # запустить контейнеры
./spendlog stop     # остановить без потери данных
./spendlog update   # обновить образы и применить миграции
./spendlog status   # проверить статус сервисов
./spendlog logs     # посмотреть логи
./spendlog uninstall # удалить контейнеры и файлы
```

### Вручную через Docker Compose

1. Создайте папку и скачайте конфиги:
   ```bash
   mkdir spendlog && cd spendlog
   curl -fsSL https://raw.githubusercontent.com/lenyadev/spendlog/main/docker-compose.prod.yml -o docker-compose.yml
   curl -fsSL https://raw.githubusercontent.com/lenyadev/spendlog/main/.env.example -o .env
   ```
2. Замените `POSTGRES_PASSWORD` и `SECRET_KEY` в `.env` на случайные строки (`openssl rand -hex 32`).
3. Запустите приложение:
   ```bash
   docker compose up -d
   ```

## Обновление

Данные лежат в Docker-томе PostgreSQL, миграции выполняются автоматически при старте.

- Через CLI: `./spendlog update`
- Вручную: поменяйте `IMAGE_TAG` в `.env` на нужную версию и выполните `docker compose pull && docker compose up -d`.

## Устройство фронтенда

- **Авторизация:** `access_token` хранится в памяти модуля, `refresh_token` — в `HttpOnly` cookie с защитой от параллельного обновления сессии.
- **Тема:** переключение светлой и тёмной темы через класс `.dark` на корневом элементе с сохранением выбора в `localStorage`.
- **API-клиент:** типизированная обёртка над `fetch` на базе сгенерированной OpenAPI-схемы (`schema.d.ts`) с автоповтором запроса после `refresh`.

## Документация для разработчиков

Архитектура модулей, стек, схема базы данных и команды разработки описаны в [PROJECT.md](PROJECT.md).
