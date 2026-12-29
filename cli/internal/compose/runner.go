package compose

import (
	"fmt"
	"os"
	"os/exec"

	"github.com/lenyadev/spendlog/internal/envfile"
)

func CheckAvailable() error {
	if _, err := exec.LookPath("docker"); err != nil {
		return fmt.Errorf("docker не найден в PATH — установите Docker")
	}
	cmd := exec.Command("docker", "compose", "version")
	if err := cmd.Run(); err != nil {
		return fmt.Errorf("docker compose недоступен — обновите Docker")
	}
	return nil
}

func BuildArgs(hasBot bool, args ...string) []string {
	fullArgs := []string{"compose"}
	if hasBot {
		fullArgs = append(fullArgs, "--profile", "bot")
	}
	return append(fullArgs, args...)
}

func Run(args ...string) error {
	fullArgs := BuildArgs(envfile.HasBotToken(), args...)

	cmd := exec.Command("docker", fullArgs...)
	cmd.Stdin = os.Stdin
	cmd.Stdout = os.Stdout
	cmd.Stderr = os.Stderr
	return cmd.Run()
}

func HasConfig() bool {
	for _, name := range []string{"docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml"} {
		if _, err := os.Stat(name); err == nil {
			return true
		}
	}
	return false
}

func EnsureConfig() error {
	if !HasConfig() {
		return fmt.Errorf("файл docker-compose.yml не найден в текущей папке — выполните `spendlog install`")
	}
	return nil
}
