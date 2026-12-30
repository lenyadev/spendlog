package cmd

import (
	"fmt"
	"net/http"
	"time"

	"github.com/lenyadev/spendlog/internal/compose"
	"github.com/spf13/cobra"
)

var startCmd = &cobra.Command{
	Use:   "start",
	Short: "Запустить Spendlog",
	RunE: func(cmd *cobra.Command, args []string) error {
		return runStart()
	},
}

var stopCmd = &cobra.Command{
	Use:   "stop",
	Short: "Остановить Spendlog (данные базы сохраняются)",
	RunE: func(cmd *cobra.Command, args []string) error {
		return runStop()
	},
}

var updateCmd = &cobra.Command{
	Use:   "update",
	Short: "Обновить Spendlog до последней версии",
	RunE: func(cmd *cobra.Command, args []string) error {
		return runUpdate()
	},
}

var logsCmd = &cobra.Command{
	Use:   "logs [service]",
	Short: "Показать логи контейнеров",
	RunE: func(cmd *cobra.Command, args []string) error {
		return runLogs(args...)
	},
}

var statusCmd = &cobra.Command{
	Use:   "status",
	Short: "Проверить состояние контейнеров и healthcheck",
	RunE: func(cmd *cobra.Command, args []string) error {
		return runStatus()
	},
}

func runStart() error {
	if err := compose.EnsureConfig(); err != nil {
		return err
	}
	if err := compose.CheckAvailable(); err != nil {
		return err
	}
	fmt.Println("▶️  Запускаем Spendlog...")
	if err := compose.Run("up", "-d"); err != nil {
		return err
	}
	fmt.Println("✅ Готово! http://localhost:8080")
	return nil
}

func runStop() error {
	if err := compose.EnsureConfig(); err != nil {
		return err
	}
	fmt.Println("⏸️  Останавливаем Spendlog...")
	if err := compose.Run("down"); err != nil {
		return err
	}
	fmt.Println("✅ Остановлено.")
	return nil
}

func runUpdate() error {
	if err := compose.CheckAvailable(); err != nil {
		return err
	}
	fmt.Println("🔄 Обновляем docker-compose.yml и образы...")
	if err := downloadComposeFile(); err != nil {
		return err
	}
	if err := compose.Run("pull"); err != nil {
		return err
	}
	if err := compose.Run("up", "-d", "--remove-orphans"); err != nil {
		return err
	}
	fmt.Println("✅ Spendlog обновлён до последней версии!")
	return nil
}

func runLogs(services ...string) error {
	if err := compose.EnsureConfig(); err != nil {
		return err
	}
	args := append([]string{"logs", "-f"}, services...)
	return compose.Run(args...)
}

func runStatus() error {
	if err := compose.EnsureConfig(); err != nil {
		return err
	}
	if err := compose.Run("ps"); err != nil {
		return err
	}
	client := &http.Client{Timeout: 3 * time.Second}
	resp, err := client.Get("http://localhost:8080/api/health")
	if err != nil {
		fmt.Println("⚠️  Веб-интерфейс недоступен на http://localhost:8080")
		return nil
	}
	defer resp.Body.Close()
	fmt.Printf("🌐 Healthcheck: %s\n", resp.Status)
	return nil
}
