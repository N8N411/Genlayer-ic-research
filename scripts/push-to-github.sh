#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

if ! command -v gh >/dev/null 2>&1; then
  echo "Install GitHub CLI: https://cli.github.com/"
  exit 1
fi

if ! gh auth status >/dev/null 2>&1; then
  echo "Run: gh auth login -h github.com"
  exit 1
fi

REPO_NAME="${1:-genlayer-ic-research}"
echo "Creating public repo ${REPO_NAME} and pushing main..."
gh repo create "${REPO_NAME}" --public --source=. --remote=origin --push

echo "Done. Set PORTAL_SUBMISSION.md placeholders with:"
echo "  https://github.com/$(gh api user -q .login)/${REPO_NAME}"
