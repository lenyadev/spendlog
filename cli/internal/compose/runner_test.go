package compose

import (
	"slices"
	"testing"
)

func TestBuildArgs(t *testing.T) {
	withoutBot := BuildArgs(false, "up", "-d")
	wantWithout := []string{"compose", "up", "-d"}
	if !slices.Equal(withoutBot, wantWithout) {
		t.Errorf("got %v, want %v", withoutBot, wantWithout)
	}

	withBot := BuildArgs(true, "up", "-d")
	wantWith := []string{"compose", "--profile", "bot", "up", "-d"}
	if !slices.Equal(withBot, wantWith) {
		t.Errorf("got %v, want %v", withBot, wantWith)
	}
}
