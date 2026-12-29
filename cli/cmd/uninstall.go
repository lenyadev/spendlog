package cmd

import (
	"errors"
	"fmt"
	"os"

	"charm.land/huh/v2"
	"github.com/lenyadev/spendlog/internal/compose"
	"github.com/spf13/cobra"
)

var uninstallCmd = &cobra.Command{
	Use:   "uninstall",
	Short: "Удалить контейнеры и (опционально) данные Spendlog",
	RunE: func(cmd *cobra.Command, args []string) error {
		return runUninstall()
	},
}

func runUninstall() error {
	if err := compose.EnsureConfig(); err != nil {
		return err
	}
	var wipeDB bool
	var wipeConfigs bool

	form := huh.NewForm(
		huh.NewGroup(
			huh.NewConfirm().
				Title("Удалить данные базы данных (транзакции, категории, аккаунты)?").
				Affirmative("Да, удалить всё").
				Negative("Нет, сохранить БД").
				Value(&wipeDB),
			huh.NewConfirm().
				Title("Удалить файлы конфигурации (.env, docker-compose.yml)?").
				Affirmative("Да, удалить").
				Negative("Нет, оставить").
				Value(&wipeConfigs),
		),
	)

	if err := form.Run(); err != nil {
		if errors.Is(err, huh.ErrUserAborted) {
			return nil
		}
		return err
	}

	if wipeDB {
		if err := compose.Run("down", "-v"); err != nil {
			return err
		}
		fmt.Println("🗑️  Контейнеры и база данных удалены.")
	} else {
		if err := compose.Run("down"); err != nil {
			return err
		}
		fmt.Println("🗑️  Контейнеры удалены, том с базой данных сохранён.")
	}

	if wipeConfigs {
		_ = os.Remove(".env")
		_ = os.Remove("docker-compose.yml")
		fmt.Println("🗑️  Файлы конфигурации удалены.")
	}
	return nil
}
