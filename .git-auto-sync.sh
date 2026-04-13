#!/bin/bash
# Auto-sync Obsidian vault to GitHub
VAULT_DIR="$HOME/Library/Mobile Documents/iCloud~md~obsidian/Documents/Yoni' Vault/Yoni's Vault/Obsidian"
cd "$VAULT_DIR" || exit 1

# Check if there are changes
if [ -n "$(git status --porcelain)" ]; then
    git add -A
    git commit -m "auto-sync: $(date '+%Y-%m-%d %H:%M')" --no-edit
    git push origin main
fi
