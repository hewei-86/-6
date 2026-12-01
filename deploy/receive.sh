#!/usr/bin/env bash
set -euo pipefail
umask 077

if [[ -n "${SSH_ORIGINAL_COMMAND:-}" ]]; then
  [[ "$SSH_ORIGINAL_COMMAND" =~ ^deploy\ ([a-f0-9]{40})$ ]] || exit 1
  RELEASE_TAG=${BASH_REMATCH[1]}
fi
[[ "${RELEASE_TAG:-}" =~ ^[a-f0-9]{40}$ ]]
deploy_root="$HOME/nailtale-deploy"
mkdir -p "$deploy_root/releases"
[[ -r "$deploy_root/.env" ]] || { echo 'Missing server ~/nailtale-deploy/.env' >&2; exit 1; }

incoming=$(mktemp -d "$deploy_root/releases/$RELEASE_TAG.XXXXXX")
tar -xzf - -C "$incoming"
bash "$incoming/deploy/release.sh" "$deploy_root" "$incoming" "$RELEASE_TAG"
