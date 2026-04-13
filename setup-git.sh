#!/bin/bash
# Setup script for Obsidian vault Git backup
# Run this from Terminal: bash ~/Library/Mobile\ Documents/iCloud~md~obsidian/Documents/Yoni\'\ Vault/Yoni\'s\ Vault/Obsidian/setup-git.sh

cd "$(dirname "$0")"
echo "Working in: $(pwd)"

# Clean up partial git init from sandbox
if [ -f ".git/index.lock" ]; then
    rm -f .git/index.lock
    echo "Cleaned up index.lock"
fi

# Re-initialize if needed
if [ ! -d ".git" ]; then
    git init
    git branch -m main
fi

# Ensure remote is set
if ! git remote | grep -q origin; then
    git remote add origin https://github.com/joniavni-hash/Obsidian.git
    echo "Added remote: origin"
else
    echo "Remote already set: $(git remote get-url origin)"
fi

# Ensure branch is main
git branch -m main 2>/dev/null

# Stage all files
git add .
echo "Files staged:"
git status --short

# Commit
git commit -m "Initial commit - Obsidian vault"

# Push
git push -u origin main

echo ""
echo "Done! Your vault is now backed up to GitHub."
echo ""
echo "You can delete this script now:"
echo "rm \"$(pwd)/setup-git.sh\""
