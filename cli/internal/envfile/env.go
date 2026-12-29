package envfile

import (
	"bufio"
	"crypto/rand"
	"encoding/hex"
	"fmt"
	"os"
	"strings"
)

const FileName = ".env"

func Exists() bool {
	_, err := os.Stat(FileName)
	return err == nil
}

func ReadMap() map[string]string {
	values := make(map[string]string)
	f, err := os.Open(FileName)
	if err != nil {
		return values
	}
	defer f.Close()

	scanner := bufio.NewScanner(f)
	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" || strings.HasPrefix(line, "#") {
			continue
		}
		k, v, ok := strings.Cut(line, "=")
		if !ok {
			continue
		}
		values[strings.TrimSpace(k)] = strings.Trim(strings.TrimSpace(v), `"'`)

	}
	return values
}

func HasBotToken() bool {
	return ReadMap()["BOT_TOKEN"] != ""
}

func RandomHex(bytesLen int) (string, error) {
	buf := make([]byte, bytesLen)
	if _, err := rand.Read(buf); err != nil {
		return "", err
	}
	return hex.EncodeToString(buf), nil
}

func Generate(botToken string) error {
	pgPass, err := RandomHex(16)
	if err != nil {
		return err
	}
	secretKey, err := RandomHex(32)
	if err != nil {
		return err
	}
	botSecret, err := RandomHex(24)
	if err != nil {
		return err
	}

	content := fmt.Sprintf(`POSTGRES_USER=spendlog
POSTGRES_PASSWORD=%s
POSTGRES_DB=spendlog

SECRET_KEY=%s
BOT_API_SECRET=%s
BOT_TOKEN=%s

COOKIE_SECURE=false
CORS_ORIGINS=["http://localhost:8080"]
IMAGE_TAG=latest
`, pgPass, secretKey, botSecret, strings.TrimSpace(botToken))

	return os.WriteFile(FileName, []byte(content), 0o600)
}
