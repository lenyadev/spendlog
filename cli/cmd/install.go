package cmd

import (
	"errors"
	"fmt"
	"io"
	"net/http"
	"os"
	"time"

	"charm.land/huh/v2"
	"charm.land/huh/v2/spinner"
	"github.com/lenyadev/spendlog/internal/compose"
	"github.com/lenyadev/spendlog/internal/envfile"
	"github.com/spf13/cobra"
)

const repoRawURL = "https://raw.githubusercontent.com/lenyadev/spendlog/main"

var installCmd = &cobra.Command{
	Use:   "install",
	Short: "Первичная установка и настройка Spendlog",
	RunE: func(cmd *cobra.Command, args []string) error {
		return runInstall()
	},
}

func runInstall() error {
	if err := compose.CheckAvailable(); err != nil {
		return err
	}

	var downloadErr error
	_ = spinner.New().
		Title("Скачиваем docker-compose.yml...").
		Action(func() {
			downloadErr = downloadComposeFile()
		}).
		Run()

	if downloadErr != nil {
		return downloadErr
	}

	if !envfile.Exists() {
		var botToken string
		err := huh.NewInput().
			Title("Токен Telegram-бота (необязательно)").
			Description("Введите BOT_TOKEN от @BotFather или нажмите Enter, чтобы пропустить").
			Placeholder("123456:ABC-DEF...").
			Value(&botToken).
			Run()
		if err != nil {
			if errors.Is(err, huh.ErrUserAborted) {
				return nil
			}
			return err
		}

		if err := envfile.Generate(botToken); err != nil {
			return fmt.Errorf("не удалось создать .env: %w", err)
		}
		fmt.Println("✅ Файл .env сгенерирован.")
	} else {
		fmt.Println("ℹ️  Файл .env уже существует, оставляем текущие настройки.")
	}

	fmt.Println("🚀 Запускаем контейнеры Spendlog...")
	if err := compose.Run("up", "-d"); err != nil {
		return err
	}

	fmt.Println("✅ Установка завершена! Откройте http://localhost:8080")
	return nil
}

func downloadComposeFile() error {
	client := &http.Client{Timeout: 15 * time.Second}
	resp, err := client.Get(repoRawURL + "/docker-compose.prod.yml")
	if err != nil {
		return fmt.Errorf("ошибка сети при скачивании docker-compose.yml: %w", err)
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		return fmt.Errorf("сервер вернул статус %s при скачивании docker-compose.yml", resp.Status)
	}

	data, err := io.ReadAll(resp.Body)
	if err != nil {
		return err
	}
	return os.WriteFile("docker-compose.yml", data, 0o644)
}
