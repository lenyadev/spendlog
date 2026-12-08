#!/usr/bin/env bash
set -euo pipefail

# Переходим в папку, где лежит сам скрипт
cd "$(dirname "${BASH_SOURCE[0]}")"

REPO_RAW="https://raw.githubusercontent.com/lenyadev/spendlog/main"

cmd_start() {
    echo "▶️  Запускаем Spendlog..."
    docker compose up -d
    echo "✅ Готово! http://localhost:8080"
}

cmd_stop() {
    echo "⏸️  Останавливаем Spendlog (данные базы будут сохранены)..."
    docker compose down
    echo "✅ Остановлено."
}

cmd_update() {
    echo "🔄 Обновляем Spendlog..."
    curl -fsSL "$REPO_RAW/docker-compose.yml" -o docker-compose.yml
    docker compose pull
    docker compose up -d
    docker image prune -f >/dev/null 2>&1 || true
    echo "✅ Spendlog обновлён до последней версии!"
}

cmd_uninstall() {
    echo "⚠️  ВНИМАНИЕ: Это удалит контейнеры Spendlog."
    read -rp "Удалить также все данные базы данных (транзакции, категории, аккаунты)? [y/N]: " wipe_db
    case "$wipe_db" in
        [yY]|[yY][eE][sS])
            docker compose down -v
            echo "🗑️  Контейнеры и база данных удалены."
            ;;
        *)
            docker compose down
            echo "🗑️  Контейнеры удалены, том с базой данных сохранён."
            ;;
    esac

    read -rp "Удалить папку $(pwd) с конфигами (.env, docker-compose.yml)? [y/N]: " wipe_dir
    case "$wipe_dir" in
        [yY]|[yY][eE][sS])
            TARGET_DIR="$(pwd)"
            cd ..
            rm -rf "$TARGET_DIR"
            echo "🗑️  Папка $TARGET_DIR удалена."
            ;;
    esac
}

show_menu() {
    echo "==============================="
    echo "      Управление Spendlog      "
    echo "==============================="
    echo "1) Запустить"
    echo "2) Остановить"
    echo "3) Обновить"
    echo "4) Посмотреть логи"
    echo "5) Удалить"
    echo "0) Выход"
    echo "-------------------------------"
    read -rp "Выберите действие [0-5]: " choice
    case "$choice" in
        1) cmd_start ;;
        2) cmd_stop ;;
        3) cmd_update ;;
        4) docker compose logs -f ;;
        5) cmd_uninstall ;;
        0) exit 0 ;;
        *) echo "❌ Неверный выбор." && exit 1 ;;
    esac
}

case "${1:-}" in
    start)     cmd_start ;;
    stop)      cmd_stop ;;
    update)    cmd_update ;;
    logs)      docker compose logs -f ;;
    uninstall) cmd_uninstall ;;
    "")        show_menu ;;
    *)
        echo "Использование: ./spendlog.sh [start|stop|update|logs|uninstall]"
        exit 1
        ;;
esac
