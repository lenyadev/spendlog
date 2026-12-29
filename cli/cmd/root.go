package cmd

import (
	"bufio"
	"errors"
	"fmt"
	"os"

	"charm.land/huh/v2"
	"github.com/lenyadev/spendlog/internal/compose"
	"github.com/spf13/cobra"
)

var rootCmd = &cobra.Command{
	Use:           "spendlog",
	Short:         "CLI для управления self-hosted инстансом Spendlog",
	SilenceErrors: true,
	SilenceUsage:  true,
	RunE: func(cmd *cobra.Command, args []string) error {
		return showInteractiveMenu()
	},
}

func Execute() error {
	return rootCmd.Execute()
}

func init() {
	rootCmd.AddCommand(
		installCmd,
		startCmd,
		stopCmd,
		updateCmd,
		statusCmd,
		logsCmd,
		uninstallCmd,
	)
}

func waitForEnter() {
	fmt.Print("\nНажмите Enter, чтобы вернуться в меню...")
	_, _ = bufio.NewReader(os.Stdin).ReadString('\n')
	fmt.Println()
}

func buildMenuOptions() []huh.Option[string] {
	if !compose.HasConfig() {
		return []huh.Option[string]{
			huh.NewOption("🚀 Установить и настроить Spendlog", "install"),
			huh.NewOption("Выход", "exit"),
		}
	}

	return []huh.Option[string]{
		huh.NewOption("▶️  Запустить", "start"),
		huh.NewOption("🌐 Статус и healthcheck", "status"),
		huh.NewOption("🔄 Обновить до последней версии", "update"),
		huh.NewOption("📜 Посмотреть логи", "logs"),
		huh.NewOption("⏸️  Остановить", "stop"),
		huh.NewOption("🗑️  Удалить", "uninstall"),
		huh.NewOption("Выход", "exit"),
	}
}

func showInteractiveMenu() error {
	for {
		var action string
		err := huh.NewSelect[string]().
			Title("Spendlog").
			Description("Выберите действие (↑/↓, Enter)").
			Options(buildMenuOptions()...).
			Value(&action).
			Run()

		if err != nil {
			if errors.Is(err, huh.ErrUserAborted) {
				return nil
			}
			return err
		}

		if action == "exit" {
			return nil
		}

		var actionErr error
		switch action {
		case "install":
			actionErr = runInstall()
		case "start":
			actionErr = runStart()
		case "stop":
			actionErr = runStop()
		case "update":
			actionErr = runUpdate()
		case "status":
			actionErr = runStatus()
		case "logs":
			actionErr = runLogs()
		case "uninstall":
			actionErr = runUninstall()
		}

		if actionErr != nil {
			fmt.Printf("\n❌ %v\n", actionErr)
		}
		waitForEnter()
	}
}
