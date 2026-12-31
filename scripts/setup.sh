#!/usr/bin/env sh
set -eu

REPO_RAW="https://raw.githubusercontent.com/lenyadev/spendlog/main"

if [ -f .env ]; then
  echo "Файл .env уже существует. Удалите его, если хотите сгенерировать заново."
  exit 1
fi

if [ ! -f docker-compose.yml ]; then
  curl -fsSL "$REPO_RAW/docker-compose.prod.yml" -o docker-compose.yml
fi

if [ -f .env.example ]; then
  cp .env.example .env
else
  curl -fsSL "$REPO_RAW/.env.example" -o .env
fi

gen_hex() {
  od -An -N "$1" -tx1 /dev/urandom | tr -d ' \n'
}

DB_PASS=$(gen_hex 24)
SECRET_KEY=$(gen_hex 32)
BOT_API_SECRET=$(gen_hex 24)

BOT_TOKEN=""
if [ -r /dev/tty ]; then
  printf "Введите токен Telegram-бота (или нажмите Enter, чтобы пропустить): " > /dev/tty
  IFS= read -r BOT_TOKEN < /dev/tty || true
fi

sed -i.bak \
  -e "s|^POSTGRES_PASSWORD=.*|POSTGRES_PASSWORD=${DB_PASS}|" \
  -e "s|^SECRET_KEY=.*|SECRET_KEY=${SECRET_KEY}|" \
  -e "s|^BOT_API_SECRET=.*|BOT_API_SECRET=${BOT_API_SECRET}|" \
  .env

if [ -n "$BOT_TOKEN" ]; then
  sed -i.bak \
    -e "s|^BOT_TOKEN=.*|BOT_TOKEN=${BOT_TOKEN}|" \
    -e "s|^# *COMPOSE_PROFILES=bot|COMPOSE_PROFILES=bot|" \
    .env
fi

rm -f .env.bak

echo "Готово: созданы docker-compose.yml и .env."
echo "Запуск: docker compose up -d"
