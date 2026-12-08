#!/usr/bin/env bash
set -euo pipefail

REPO_RAW="https://raw.githubusercontent.com/lenyadev/spendlog/main"
INSTALL_DIR="${SPENDLOG_DIR:-spendlog}"

echo "🚀 Установка Spendlog..."

# 1. Проверяем Docker и Docker Compose
if ! command -v docker >/dev/null 2>&1; then
    echo "❌ Docker не установлен. Установите Docker Desktop или Docker Engine и повторите попытку."
    exit 1
fi

if ! docker compose version >/dev/null 2>&1; then
    echo "❌ Docker Compose (v2) не найден. Обновите Docker и повторите попытку."
    exit 1
fi

# 2. Создаём директорию
mkdir -p "$INSTALL_DIR"
cd "$INSTALL_DIR"

# 3. Скачиваем конфиги и скрипт управления
echo "📥 Скачиваем конфигурацию..."
curl -fsSL "$REPO_RAW/docker-compose.yml" -o docker-compose.yml
curl -fsSL "$REPO_RAW/scripts/spendlog.sh" -o spendlog.sh
chmod +x spendlog.sh

# 4. Создаём .env, если его ещё нет
if [ ! -f .env ]; then
    echo "🔐 Генерируем .env с уникальными ключами..."
    curl -fsSL "$REPO_RAW/.env.example" -o .env

    # Генерация случайных секретов без привязки к ОС
    if command -v openssl >/dev/null 2>&1; then
        SECRET_KEY=$(openssl rand -hex 32)
        POSTGRES_PASSWORD=$(openssl rand -hex 16)
    else
        SECRET_KEY=$(LC_ALL=C tr -dc 'a-f0-9' < /dev/urandom | head -c 64)
        POSTGRES_PASSWORD=$(LC_ALL=C tr -dc 'a-f0-9' < /dev/urandom | head -c 32)
    fi

    awk -v sk="$SECRET_KEY" -v pw="$POSTGRES_PASSWORD" '
        /^SECRET_KEY=/ { print "SECRET_KEY=" sk; next }
        /^POSTGRES_PASSWORD=/ { print "POSTGRES_PASSWORD=" pw; next }
        { print }
    ' .env > .env.tmp && mv .env.tmp .env
else
    echo "ℹ️  Файл .env уже существует, оставляем текущие настройки."
fi

# 5. Запускаем контейнеры
echo "🐳 Запускаем Spendlog..."
docker compose pull
docker compose up -d

echo ""
echo "✅ Spendlog успешно установлен и запущен!"
echo "🌐 Откройте в браузере: http://localhost:8080"
echo "📁 Папка установки: $(pwd)"
echo "🛠  Управление: ./spendlog.sh (или ./spendlog.sh help)"
