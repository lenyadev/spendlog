package envfile

import (
	"testing"
)

func TestGenerateAndReadEnv(t *testing.T) {
	t.Chdir(t.TempDir())

	if Exists() {
		t.Fatal("expected .env not to exist initially")
	}
	if HasBotToken() {
		t.Fatal("expected HasBotToken to be false when .env is missing")
	}

	if err := Generate("  12345:ABC-token  "); err != nil {
		t.Fatalf("Generate failed: %v", err)
	}

	if !Exists() {
		t.Fatal("expected .env to exist after Generate")
	}
	if !HasBotToken() {
		t.Fatal("expected HasBotToken to be true")
	}

	m := ReadMap()
	if m["BOT_TOKEN"] != "12345:ABC-token" {
		t.Errorf("BOT_TOKEN = %q, want %q", m["BOT_TOKEN"], "12345:ABC-token")
	}
	if len(m["POSTGRES_PASSWORD"]) != 32 {
		t.Errorf("expected 32 hex chars for POSTGRES_PASSWORD, got %d", len(m["POSTGRES_PASSWORD"]))
	}
	if len(m["SECRET_KEY"]) != 64 {
		t.Errorf("expected 64 hex chars for SECRET_KEY, got %d", len(m["SECRET_KEY"]))
	}
	if len(m["BOT_API_SECRET"]) != 48 {
		t.Errorf("expected 48 hex chars for BOT_API_SECRET, got %d", len(m["BOT_API_SECRET"]))
	}
}

func TestGenerateWithoutBotToken(t *testing.T) {
	t.Chdir(t.TempDir())

	if err := Generate(""); err != nil {
		t.Fatalf("Generate failed: %v", err)
	}
	if HasBotToken() {
		t.Error("expected HasBotToken to be false when token is empty")
	}
}
